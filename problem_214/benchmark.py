"""
Прогон решения по тестам.

    python3 benchmark.py solution.py
    python3 benchmark.py solution_gd.py --timeout 20

Ожидается: inputs/inputX.txt и outputs/outputX.txt рядом с benchmark.py.
"""
import argparse
import re
import subprocess
import sys
import time
from pathlib import Path
import os 

ROOT = Path(__file__).resolve().parent


def find_tests():
    tests = []
    for path in (ROOT / "inputs").glob("input*.txt"):
        match = re.fullmatch(r"input(\d+)\.txt", path.name)
        if match:
            number = match.group(1)
            tests.append((number, path, ROOT / "outputs" / f"output{number}.txt"))
    return sorted(tests, key=lambda test: int(test[0]))


def run_test(solution, input_path, output_path, timeout):
    """Возвращает (статус, время в секундах, пояснение)."""
    if not output_path.is_file():
        return "NO ANS", None, f"нет файла {output_path.name}"

    expected = output_path.read_bytes().split()

    with open(input_path, "rb") as stdin:
        start = time.perf_counter()
        try:
            result = subprocess.run(
                [sys.executable, str(solution)],
                stdin=stdin,
                capture_output=True,
                timeout=timeout,
                env={**os.environ, "PYTHONIOENCODING": "utf-8"},
            )
        except subprocess.TimeoutExpired:
            return "TL", time.perf_counter() - start, f"дольше {timeout} с"
        elapsed = time.perf_counter() - start

    if result.returncode != 0:
        lines = result.stderr.decode(errors="replace").strip().splitlines()
        return "RE", elapsed, lines[-1] if lines else f"код {result.returncode}"

    # Сравнение по словам: пробелы и переносы строк не важны
    actual = result.stdout.split()

    if actual == expected:
        return "OK", elapsed, ""

    if len(actual) != len(expected):
        note = f"выведено чисел: {len(actual)}, ожидалось: {len(expected)}"
    else:
        wrong = [k for k, (a, e) in enumerate(zip(actual, expected)) if a != e]
        note = f"отличается позиций: {len(wrong)}, первая: {wrong[0] + 1}"

    return "WA", elapsed, note


def main():
    parser = argparse.ArgumentParser(description="Прогон решения по тестам")
    parser.add_argument("solution", type=Path, help=".py файл с решением")
    parser.add_argument("--timeout", type=float, default=60.0,
                        help="лимит на один тест, секунды (по умолчанию 60)")
    args = parser.parse_args()

    solution = args.solution.resolve()
    if not solution.is_file():
        sys.exit(f"Файл не найден: {args.solution}")

    tests = find_tests()
    if not tests:
        sys.exit(f"Не найдены тесты: {ROOT / 'inputs'}/inputX.txt")

    print(f"Решение: {solution.name}\n")
    print(f"| {'Тест':>6} | {'Статус':<6} | {'Время, с':>9} | Комментарий")
    print(f"|{'-' * 8}|{'-' * 8}|{'-' * 11}|{'-' * 13}")

    statuses = []
    times = []

    for number, input_path, output_path in tests:
        status, elapsed, note = run_test(solution, input_path, output_path, args.timeout)
        statuses.append(status)

        if elapsed is None:
            shown = "-"
        else:
            times.append(elapsed)
            shown = f"{elapsed:.3f}"

        print(f"| {number:>6} | {status:<6} | {shown:>9} | {note}", flush=True)

    summary = [
        ("Всего тестов", len(tests)),
        ("Выполнено запусков", len(times)),
        ("Пройдено (OK)", statuses.count("OK")),
        ("Неверный ответ (WA)", statuses.count("WA")),
        ("Ошибка выполнения (RE)", statuses.count("RE")),
        ("Превышен лимит (TL)", statuses.count("TL")),
        ("Нет эталона (NO ANS)", statuses.count("NO ANS")),
    ]
    if times:
        summary += [
            ("Общее время, с", f"{sum(times):.3f}"),
            ("Среднее время, с", f"{sum(times) / len(times):.3f}"),
            ("Максимальное время, с", f"{max(times):.3f}"),
        ]

    print(f"\n| {'Итог':<24} | {'Значение':>8} |")
    print(f"|{'-' * 26}|{'-' * 10}|")
    for name, value in summary:
        print(f"| {name:<24} | {value:>8} |")

    sys.exit(0 if statuses.count("OK") == len(tests) else 1)


if __name__ == "__main__":
    main()