
import sys


def main():
    input = sys.stdin.readline

    n = int(input())
    a = sorted(int(input()) for _ in range(n))

    # MSE: arithmetic mean
    mse = sum(a) / n

    # MAE: median
    mae = (a[(n - 1) // 2] + a[n // 2]) / 2

    # MAPE: weighted median, weights = 1 / y_i
    total_weight = sum(1.0 / y for y in a)
    half_weight = total_weight / 2

    cumulative = 0.0
    mape = a[-1]

    for y in a:
        cumulative += 1.0 / y
        if cumulative >= half_weight:
            mape = y
            break

    print(f"{mse:.10f}")
    print(f"{mae:.10f}")
    print(f"{mape:.10f}")


if __name__ == "__main__":
    main()
