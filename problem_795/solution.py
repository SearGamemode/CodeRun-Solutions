import sys


def main():
    N, K = map(int, sys.stdin.readline().split())
    array = list(map(int, sys.stdin.readline().split()))

    best_value = 0
    value = 0

    # префиксная сумма
    mins = [(0, 0)]

    for x in array:
        value += x
        remainder = value % K

        # Ищем минимальный префикс с другим остатком
        left_prefix = None

        for prefix, rem in mins:
            if rem != remainder:
                if left_prefix is None or prefix < left_prefix:
                    left_prefix = prefix

        # Проверяем отрезок
        if left_prefix is not None:
            score = value - left_prefix

            if score > best_value:
                best_value = score

        # Обновляем минимумы текущим префиксом
        for i, (prefix, rem) in enumerate(mins):
            if rem == remainder:
                if value < prefix:
                    mins[i] = (value, remainder)
                break
        else:
            mins.append((value, remainder))

        mins.sort()
        mins = mins[:2]

    print(best_value)


if __name__ == '__main__':
    main()