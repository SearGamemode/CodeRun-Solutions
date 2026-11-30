import math
import sys

MAX_STEPS = 40000
TOL = 1e-11

def sigmoid(z):
    # Форма без переполнения при больших |z|
    if z >= 0:
        return 1.0 / (1.0 + math.exp(-z))
    e = math.exp(z)
    return e / (1.0 + e)


def solve():
    read = sys.stdin.buffer.readline
    N, M = map(int, read().split())

    wins = [0] * N
    counts = {}

    for _ in range(M):
        i, j = map(int, read().split())
        i -= 1
        j -= 1

        # Сравнение объекта с самим собой не влияет на оптимум
        if i == j:
            continue

        wins[i] += 1

        a, b = min(i, j), max(i, j)
        counts[(a, b)] = counts.get((a, b), 0) + 1

    # Уникальные пары с учётом кратности
    edges = [(i, j, c) for (i, j), c in counts.items()]

    # Начальные оценки: f = -inf для объектов без побед (защитный случай)
    f = [0.0 if wins[i] > 0 else -math.inf for i in range(N)]

    if not any(wins):
        print(*range(1, N + 1), sep='\n')
        return

    # d_i - число сравнений объекта i; beta = max(d_i) / 2, eta = 1 / beta
    degree = [0] * N
    for i, j, c in edges:
        degree[i] += c
        degree[j] += c

    eta = 2.0 / max(degree)

    for _ in range(MAX_STEPS):
        expected = [0.0] * N

        for i, j, c in edges:
            if f[i] == -math.inf and f[j] == -math.inf:
                continue

            p = sigmoid(f[i] - f[j])
            expected[i] += c * p
            expected[j] += c * (1.0 - p)

        # Шаг градиентного подъёма по L: grad_i = W_i - E_i
        new_f = [
            f[i] + eta * (wins[i] - expected[i]) if wins[i] > 0 else -math.inf
            for i in range(N)
        ]

        # Нормализация: общий сдвиг не влияет на порядок
        mx = max(new_f)
        new_f = [v - mx for v in new_f]

        # Проверка сходимости по изменению f
        diff = max(
            (
                abs(new - old)
                for new, old, w in zip(new_f, f, wins)
                if w > 0
            ),
            default=0.0
        )

        f = new_f

        if diff < TOL:
            break

    answer = sorted(
        range(N),
        key=lambda i: f[i],
        reverse=True
    )

    print(*(i + 1 for i in answer), sep='\n')


if __name__ == "__main__":
    solve()