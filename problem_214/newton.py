import itertools
import math
import sys

TIE = 1e-9        # более близкие оценки считаются численно неразличимыми
STEP_TOL = 1e-11  # порог на шаг Ньютона
MAX_NEWTON = 500
ARMIJO_C = 1e-4   # 0 < c < 1/2
MIN_ALPHA = 1e-12
MAX_FIRST_MOVE = 2.0  # начальное alpha ограничивает изменение f за шаг
SMALL_STEP = 1e-5     # малый шаг: Армихо заведомо выполнен


def sigmoid(z):
    if z >= 0:
        return 1.0 / (1.0 + math.exp(-z))
    e = math.exp(z)
    return e / (1.0 + e)


def log1pexp(z):
    """ln(1 + e^z) без переполнения."""
    if z > 0:
        return z + math.log1p(math.exp(-z))
    return math.log1p(math.exp(z))


def loss_change(z, dz):
    """ln(1 + e^(z + dz)) - ln(1 + e^z)."""
    if abs(dz) <= 1:
        # Разность без вычитания двух близких значений
        return math.log1p(sigmoid(z) * math.expm1(dz))
    return log1pexp(z + dz) - log1pexp(z)


def reachability(n, wins):
    """reach[i] - все объекты, достижимые из i по рёбрам победитель -> проигравший."""
    graph = [[] for _ in range(n)]
    for i, j in wins:
        graph[i].append(j)

    reach = []
    for start in range(n):
        seen = {start}
        stack = [start]
        while stack:
            for v in graph[stack.pop()]:
                if v not in seen:
                    seen.add(v)
                    stack.append(v)
        reach.append(seen)
    return reach


def ordered_components(n, wins):
    """Сильно связные компоненты в топологическом порядке и признак его единственности."""
    reach = reachability(n, wins)
    components = []
    done = set()
    for i in range(n):
        if i not in done:
            comp = [j for j in range(n) if j in reach[i] and i in reach[j]]
            done.update(comp)
            components.append(comp)

    left = list(range(len(components)))
    order = []
    unique = True
    while left:
        # компоненты, выше которых среди оставшихся никого нет
        top = [
            a for a in left
            if not any(b != a and components[a][0] in reach[components[b][0]] for b in left)
        ]
        if len(top) > 1:
            unique = False
        a = min(top, key=lambda c: components[c][0])
        order.append(components[a])
        left.remove(a)

    return order, unique


def linear_solve(A, b):
    """Метод Гаусса с выбором главного элемента."""
    size = len(b)
    M = [row[:] + [value] for row, value in zip(A, b)]

    for col in range(size):
        pivot = max(range(col, size), key=lambda r: abs(M[r][col]))
        if M[pivot][col] == 0:
            raise ArithmeticError("вырожденная матрица Гессе")
        M[col], M[pivot] = M[pivot], M[col]
        for r in range(col + 1, size):
            factor = M[r][col] / M[col][col]
            if factor:
                for c in range(col, size + 1):
                    M[r][c] -= factor * M[col][c]

    x = [0.0] * size
    for r in range(size - 1, -1, -1):
        tail = sum(M[r][c] * x[c] for c in range(r + 1, size))
        x[r] = (M[r][size] - tail) / M[r][r]
    return x


def newton(size, pairs):
    """pairs: (i, j, победы i над j, победы j над i), граф побед сильно связен."""
    f = [0.0] * size
    if size == 1:
        return f, 0.0, 0.0

    previous = math.inf

    def change(v, delta):
        """F(v + delta) - F(v)."""
        terms = []
        for i, j, a, b in pairs:
            z = v[j] - v[i]
            dz = delta[j] - delta[i]
            terms.append(a * loss_change(z, dz))
            terms.append(b * loss_change(-z, -dz))
        return math.fsum(terms)

    for _ in range(MAX_NEWTON):
        grad = [0.0] * size  # градиент L: W - E
        H = [[0.0] * size for _ in range(size)]  # гессиан -L

        for i, j, a, b in pairs:
            p = sigmoid(f[i] - f[j])
            q = sigmoid(f[j] - f[i])
            g = a * q - b * p  # так меньше потеря точности, чем в W - E
            grad[i] += g
            grad[j] -= g
            h = (a + b) * p * q
            H[i][i] += h
            H[j][j] += h
            H[i][j] -= h
            H[j][i] -= h

        # f[0] зафиксирован: общий сдвиг не влияет на ответ
        step = [0.0] + linear_solve([row[1:] for row in H[1:]], grad[1:])
        longest = max(map(abs, step))

        if longest < STEP_TOL:
            f = [v + s for v, s in zip(f, step)]
            return f, max(map(abs, grad)), 0.0

        # Вблизи решения шаг Ньютона должен убывать очень быстро. Если он мал,
        # но почти не убывает, достигнут предел точности float
        if longest < SMALL_STEP and longest >= 0.25 * previous:
            return f, max(map(abs, grad)), max(longest, previous)
        previous = longest

        # Веса p*(1-p) меняются не более чем в e^|dz| раз, |dz| <= 2*longest.
        # Поэтому при e^(2*longest) <= 2*(1-c) (то есть longest до ~0.3) полный
        # шаг заведомо удовлетворяет Армихо в точной арифметике. Для таких малых
        # шагов численная проверка не нужна и может теряться в погрешности float
        if longest < SMALL_STEP:
            f = [v + s for v, s in zip(f, step)]
            continue

        # Производная F по направлению step; grad здесь - градиент L = -grad F
        slope = -math.fsum(g * d for g, d in zip(grad, step))
        if slope >= 0:
            raise ArithmeticError("шаг Ньютона не является направлением спуска")

        # Условие Армихо: F(f + alpha*step) - F(f) <= c * alpha * slope
        alpha = min(1.0, MAX_FIRST_MOVE / longest)
        while True:
            delta = [alpha * d for d in step]
            if change(f, delta) <= ARMIJO_C * alpha * slope:
                break
            alpha /= 2
            if alpha < MIN_ALPHA:
                raise ArithmeticError("не удалось подобрать шаг по Армихо")

        f = [v + d for v, d in zip(f, delta)]

    raise ArithmeticError("метод Ньютона не сошёлся")


def solve():
    data = sys.stdin.buffer.read().split()
    n, m = int(data[0]), int(data[1])

    wins = {}
    for k in range(m):
        i = int(data[2 + 2 * k]) - 1
        j = int(data[3 + 2 * k]) - 1
        if i != j:
            wins[i, j] = wins.get((i, j), 0) + 1

    components, unique = ordered_components(n, wins)

    answer = []
    ties = []
    min_gap = math.inf
    residual = 0.0
    noise = 0.0

    for comp in components:
        index = {v: k for k, v in enumerate(comp)}
        unordered = {
            (min(i, j), max(i, j))
            for i, j in wins
            if i in index and j in index
        }
        pairs = [
            (index[i], index[j], wins.get((i, j), 0), wins.get((j, i), 0))
            for i, j in sorted(unordered)
        ]
        f, comp_residual, comp_noise = newton(len(comp), pairs)
        residual = max(residual, comp_residual)
        noise = max(noise, comp_noise)
        tie = max(TIE, 10 * comp_noise)

        ranked = sorted(range(len(comp)), key=lambda k: (-f[k], comp[k]))
        for a, b in itertools.pairwise(ranked):
            gap = f[a] - f[b]
            min_gap = min(min_gap, gap)
            if gap < tie:
                ties.append((comp[a] + 1, comp[b] + 1))
        answer += [comp[k] + 1 for k in ranked]

    def info(text):
        print(text, file=sys.stderr)

    level = {v: k for k, comp in enumerate(components) for v in comp}
    linked = any(level[i] != level[j] for i, j in wins)

    if len(components) == 1:
        info("Конечный максимум есть (граф побед сильно связен).")
    else:
        if linked:
            info(f"Конечного максимума нет: компонент {len(components)}.")
        else:
            info(f"Конечный максимум есть, но не единствен: "
                 f"компонент {len(components)}, сравнений между ними нет.")
        if unique:
            info("Порядок компонент однозначно задан направлением побед.")
        else:
            info("ВНИМАНИЕ: порядок части компонент данными НЕ определён, "
                 "выбран по номерам объектов.")
    if noise:
        info(f"ВНИМАНИЕ: остановка на пределе точности float, "
             f"шаг Ньютона около {noise:.1e}")
    if ties:
        info(f"ВНИМАНИЕ: численно неразличимые оценки, пары: {ties[:10]}")
    if min_gap < math.inf:
        info(f"Мин. разрыв внутри компонент: {min_gap:.2e}")
    info(f"Макс. |W - E| внутри компонент: {residual:.2e}")

    print(*answer, sep="\n")


if __name__ == "__main__":
    solve()