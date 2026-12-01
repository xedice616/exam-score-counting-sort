import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt


RESULTS_DIR = Path(__file__).resolve().parent.parent / "results"
RESULTS_FILE = RESULTS_DIR / "benchmark_results.csv"
BAR_CHART_FILE = RESULTS_DIR / "algorithm_comparison.png"
SCALING_CHART_FILE = RESULTS_DIR / "scaling_comparison.png"

COLORS = {
    "Counting Sort": "#2a6fdb",
    "Merge Sort": "#e07b39",
    "Built-in sorted()": "#3a9d5d",
}
MARKERS = {
    "Counting Sort": "o",
    "Merge Sort": "s",
    "Built-in sorted()": "^",
}


def load_results(path):
    """
    Read benchmark rows from the CSV file.
    Returns {algorithm: {dataset_size: average_ms}} and the repetition count.
    """

    if not path.exists():
        raise FileNotFoundError(
            f"{path} not found. Run 'python src/performance_test.py' first."
        )

    data = {}
    repetitions = None

    with open(path, newline="", encoding="utf-8") as file:
        for row in csv.DictReader(file):
            algorithm = row["algorithm"]
            size = int(row["dataset_size"])
            average_ms = float(row["average_seconds"]) * 1000

            data.setdefault(algorithm, {})[size] = average_ms
            repetitions = int(row["repetitions"])

    return data, repetitions


def apply_report_style():
    """
    Use a clean, print-friendly style.
    """

    plt.rcParams.update({
        "font.family": "serif",
        "font.size": 11,
        "axes.titlesize": 13,
        "axes.titleweight": "bold",
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.grid": True,
        "axes.axisbelow": True,
        "grid.alpha": 0.3,
        "savefig.dpi": 300,
        "savefig.bbox": "tight",
    })


def plot_bar_chart(data, repetitions, path):
    """
    Grouped bar chart: average time per algorithm for each dataset size.
    """

    algorithms = list(data)
    sizes = sorted({size for times in data.values() for size in times})
    bar_width = 0.8 / len(algorithms)

    fig, ax = plt.subplots(figsize=(8, 5))

    for i, algorithm in enumerate(algorithms):
        positions = [x + (i - (len(algorithms) - 1) / 2) * bar_width
                     for x in range(len(sizes))]
        values = [data[algorithm][size] for size in sizes]

        bars = ax.bar(positions, values, bar_width, label=algorithm,
                      color=COLORS.get(algorithm), edgecolor="black",
                      linewidth=0.5)
        ax.bar_label(bars, fmt="%.2f", padding=2, fontsize=8)

    ax.set_yscale("log")
    ax.set_xticks(range(len(sizes)))
    ax.set_xticklabels([f"{size:,} elements" for size in sizes])
    ax.set_xlabel("Dataset Size")
    ax.set_ylabel("Average Execution Time (ms, log scale)")
    ax.set_title("Sorting Algorithm Performance Comparison")
    ax.legend(title="Algorithm")
    ax.margins(y=0.15)

    fig.text(0.99, -0.02, f"Average of {repetitions} runs per measurement",
             ha="right", fontsize=8, style="italic")

    fig.savefig(path)
    plt.close(fig)


def plot_scaling_chart(data, repetitions, path):
    """
    Line chart: how execution time grows from the smaller to the larger dataset.
    """

    fig, ax = plt.subplots(figsize=(8, 5))

    for algorithm, times in data.items():
        sizes = sorted(times)
        values = [times[size] for size in sizes]

        ax.plot(sizes, values, label=algorithm, color=COLORS.get(algorithm),
                marker=MARKERS.get(algorithm, "o"), linewidth=2, markersize=7)

        growth = values[-1] / values[0]
        ax.annotate(f"{growth:.1f}x", (sizes[-1], values[-1]),
                    textcoords="offset points", xytext=(8, 0),
                    va="center", fontsize=9, color=COLORS.get(algorithm))

    all_sizes = sorted({size for times in data.values() for size in times})

    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xticks(all_sizes)
    ax.set_xticklabels([f"{size:,}" for size in all_sizes])
    ax.minorticks_off()
    ax.set_xlim(all_sizes[0] / 1.6, all_sizes[-1] * 2)
    ax.set_xlabel("Number of Elements (log scale)")
    ax.set_ylabel("Average Execution Time (ms, log scale)")
    ax.set_title("Execution Time Scaling with Dataset Size")
    ax.legend(title="Algorithm", loc="upper left")

    fig.text(0.99, -0.02,
             f"Average of {repetitions} runs per point; "
             "labels show growth factor between sizes",
             ha="right", fontsize=8, style="italic")

    fig.savefig(path)
    plt.close(fig)


def main():
    data, repetitions = load_results(RESULTS_FILE)

    apply_report_style()
    plot_bar_chart(data, repetitions, BAR_CHART_FILE)
    plot_scaling_chart(data, repetitions, SCALING_CHART_FILE)

    print(f"Read benchmark data from: {RESULTS_FILE}")
    print(f"Saved: {BAR_CHART_FILE}")
    print(f"Saved: {SCALING_CHART_FILE}")


if __name__ == "__main__":
    main()
