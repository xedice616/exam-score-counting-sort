import csv
import random
import time
from datetime import datetime
from pathlib import Path

try:
    from counting_sort import counting_sort
    from merge_sort import merge_sort
except ImportError:
    from src.counting_sort import counting_sort
    from src.merge_sort import merge_sort


SEED = 42
DATASET_SIZES = [10_000, 100_000]
REPETITIONS = 5
RESULTS_DIR = Path(__file__).resolve().parent.parent / "results"
RESULTS_FILE = RESULTS_DIR / "benchmark_results.csv"


def generate_scores(size, seed):
    """
    Generate a reproducible list of valid exam scores (0-100).
    """

    rng = random.Random(seed)
    return [rng.randint(0, 100) for _ in range(size)]


ALGORITHMS = {
    "Counting Sort": counting_sort,
    "Merge Sort": merge_sort,
    "Built-in sorted()": sorted,
}


def time_algorithm(algorithm, scores, repetitions):
    """
    Run an algorithm several times on a fresh copy of the data.
    Returns the list of measured times (seconds) and the last result.
    """

    timings = []
    result = None

    for _ in range(repetitions):
        data = list(scores)

        start = time.perf_counter()
        result = algorithm(data)
        end = time.perf_counter()

        timings.append(end - start)

    return timings, result


def verify_results(results):
    """
    Raise an error if the algorithms did not produce identical output.
    """

    names = list(results)
    reference = results[names[0]]

    for name in names[1:]:
        if results[name] != reference:
            raise AssertionError(f"{name} output differs from {names[0]}.")


def run_benchmarks(sizes, repetitions, seed):
    """
    Benchmark every algorithm on every dataset size.
    Returns a list of result rows.
    """

    rows = []

    for size in sizes:
        scores = generate_scores(size, seed)
        outputs = {}

        for name, algorithm in ALGORITHMS.items():
            timings, outputs[name] = time_algorithm(algorithm, scores, repetitions)

            rows.append({
                "algorithm": name,
                "dataset_size": size,
                "repetitions": repetitions,
                "average_seconds": sum(timings) / len(timings),
                "min_seconds": min(timings),
                "max_seconds": max(timings),
            })

        verify_results(outputs)

    return rows


def save_results(rows, path):
    """
    Write benchmark rows to a CSV file.
    """

    path.parent.mkdir(parents=True, exist_ok=True)

    with open(path, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]))
        writer.writeheader()

        for row in rows:
            writer.writerow({
                key: f"{value:.6f}" if isinstance(value, float) else value
                for key, value in row.items()
            })


def print_results(rows):
    """
    Display benchmark results as a table.
    """

    print(f"\n{'Algorithm':<20}{'Size':>10}{'Avg (ms)':>12}"
          f"{'Min (ms)':>12}{'Max (ms)':>12}")
    print("-" * 66)

    for row in rows:
        print(f"{row['algorithm']:<20}{row['dataset_size']:>10,}"
              f"{row['average_seconds'] * 1000:>12.3f}"
              f"{row['min_seconds'] * 1000:>12.3f}"
              f"{row['max_seconds'] * 1000:>12.3f}")


def main():
    print("EXAM SCORE SORTING BENCHMARK")
    print(f"Run at: {datetime.now():%Y-%m-%d %H:%M:%S}")
    print(f"Seed: {SEED} | Repetitions: {REPETITIONS}")

    rows = run_benchmarks(DATASET_SIZES, REPETITIONS, SEED)

    print_results(rows)
    print("\nAll algorithms produced identical sorted results.")

    save_results(rows, RESULTS_FILE)
    print(f"Results saved to: {RESULTS_FILE}")


if __name__ == "__main__":
    main()
