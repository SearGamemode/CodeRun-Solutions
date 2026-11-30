import math
import sys

MAX_STEPS = 40000
TOL = 1e-11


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

    # Начальные оценки
    x = [1.0 if wins[i] > 0 else 0.0 for i in range(N)]

    if not any(x):
        print(*range(1, N + 1), sep='\n')
        return

    for _ in range(MAX_STEPS):
        denom = [0.0] * N

        for i, j, c in edges:
            s = x[i] + x[j]
            if s > 0:
                v = c / s
                denom[i] += v
                denom[j] += v

        new_x = [0.0] * N

        for i in range(N):
            if wins[i] > 0 and denom[i] > 0:
                new_x[i] = wins[i] / denom[i]

        # Нормализация: общий масштаб не влияет на порядок
        mx = max(new_x)

        if mx == 0:
            break

        new_x = [v / mx for v in new_x]

        # Проверка сходимости по изменению f = ln(x)
        diff = max(
            (
                abs(math.log(new) - math.log(old))
                for new, old in zip(new_x, x)
                if new > 0 and old > 0
            ),
            default=0.0
        )

        x = new_x

        if diff < TOL:
            break

    answer = sorted(
        range(N),
        key=lambda i: x[i],
        reverse=True
    )

    print(*(i + 1 for i in answer), sep='\n')


if __name__ == "__main__":
    solve()