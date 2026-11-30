# Problem 214 — Pairwise Ranking

This directory contains three implementations of the Pairwise Ranking problem based on the Bradley–Terry model.

The goal is to estimate object scores from pairwise comparisons and rank the objects in descending order of their estimated scores.

## Implementations

Three optimization algorithms are implemented:

| File | Algorithm | Description |
|---|---|---|
| `newton.py` | Newton's method | Second-order optimization using gradient and Hessian information |
| `mm.py` | Majorization-Minimization (MM) | Iterative optimization using a majorizing function |
| `gd.py` | Gradient Descent (GD) | First-order optimization using the likelihood gradient |

All three implementations optimize the same Bradley–Terry model but use different optimization strategies.

## Benchmark

`benchmark.py` is a test and performance evaluation script.

It accepts a Python solution file, runs it against the test cases, compares its output with the expected results, and measures execution time.

### Directory structure

```text
problem_214/
├── newton.py
├── mm.py
├── gd.py
├── benchmark.py
├── inputs/
│   └── ... 
└── outputs/
    └── ...
```

- `inputs/` — test input files.
- `outputs/` — expected output files.
- `benchmark.py` — benchmark runner.
- `newton.py`, `mm.py`, `gd.py` — alternative solver implementations.

### Usage

Run the benchmark by passing the solution file as an argument:

```bash
python benchmark.py mm.py
```

To evaluate another optimizer, change the script argument:

```bash
python benchmark.py newton.py
python benchmark.py gd.py
```

The benchmark checks test correctness and reports execution time.

## Purpose

This implementation allows comparing different optimization methods for the same statistical model in terms of:

- Correctness on the test suite.
- Execution time.
- Practical behavior of different optimization approaches.