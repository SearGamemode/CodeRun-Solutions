
import subprocess
import sys
from pathlib import Path

import pytest


ROOT = Path(__file__).resolve().parent.parent
MAIN = ROOT / "main.py"
INPUT_DIR = ROOT / "inputs"
OUTPUT_DIR = ROOT / "outputs"


def load_graph(input_path: Path):
    """Parse adjacency matrix from input file."""
    values = list(map(int, input_path.read_text().split()))

    n = values[0]
    matrix_values = values[1:]

    assert len(matrix_values) == n * n, (
        f"Invalid adjacency matrix in {input_path.name}"
    )

    matrix = [
        matrix_values[i * n:(i + 1) * n]
        for i in range(n)
    ]

    return n, matrix


def is_valid_cycle(cycle, n, matrix):
    """Check whether the returned vertices form a valid cycle."""
    if len(cycle) < 3:
        return False

    if len(cycle) != len(set(cycle)):
        return False

    if any(v < 1 or v > n for v in cycle):
        return False

    for u, v in zip(cycle, cycle[1:] + cycle[:1]):
        if not matrix[u - 1][v - 1]:
            return False

    return True


def test_cli():
    """Run main.py against all input/output test pairs."""

    input_files = sorted(INPUT_DIR.glob("*.txt"))

    assert input_files, f"No input files found in {INPUT_DIR}"

    assert MAIN.exists(), f"main.py not found: {MAIN}"

    for input_path in input_files:
        output_name = input_path.name.replace("input", "output", 1)
        output_path = OUTPUT_DIR / output_name  

        assert output_path.exists(), (
            f"Expected output not found: {output_path}"
        )

        n, matrix = load_graph(input_path)

        expected = output_path.read_text().split()
        assert expected, f"Empty expected output: {output_path}"

        expected_result = expected[0].upper()

        assert expected_result in {"YES", "NO"}

        result = subprocess.run(
            [sys.executable, str(MAIN)],
            input=input_path.read_text(),
            text=True,
            capture_output=True,
            cwd=ROOT,
            timeout=10
        )

        assert result.returncode == 0, (
            f"{input_path.name}: process exited with "
            f"code {result.returncode}\n"
            f"stderr:\n{result.stderr}"
        )

        actual = result.stdout.split()

        assert actual, f"{input_path.name}: empty stdout"

        actual_result = actual[0].upper()

        assert actual_result == expected_result, (
            f"{input_path.name}: expected {expected_result}, "
            f"got {actual_result}\n"
            f"stdout:\n{result.stdout}\n"
            f"stderr:\n{result.stderr}"
        )

        if actual_result == "NO":
            assert len(actual) == 1, (
                f"{input_path.name}: unexpected data after NO"
            )

        else:
            assert len(actual) >= 2, (
                f"{input_path.name}: missing cycle length"
            )

            try:
                cycle_length = int(actual[1])
                cycle = list(map(int, actual[2:]))
            except ValueError:
                pytest.fail(
                    f"{input_path.name}: invalid output format"
                )

            assert cycle_length == len(cycle), (
                f"{input_path.name}: declared cycle length "
                f"{cycle_length}, actual {len(cycle)}"
            )

            assert is_valid_cycle(cycle, n, matrix), (
                f"{input_path.name}: returned invalid cycle: {cycle}"
            )
