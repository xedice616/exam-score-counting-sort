# Exam Score Counting Sort

A Python project for sorting and analysing integer exam scores in the range **0–100** using **Counting Sort**. The project builds a frequency array and a text histogram of the score distribution. It also benchmarks Counting Sort against a hand-written **Merge Sort** and Python's built-in **`sorted()`**.

The project includes input validation, `unittest` test suites, a reproducible benchmark that writes its results to CSV, and Matplotlib charts generated from those results.

---

## Table of Contents

1. [Objectives](#objectives)
2. [Technologies Used](#technologies-used)
3. [Project Structure](#project-structure)
4. [Core Concepts](#core-concepts)
   - [Counting Sort](#counting-sort)
   - [Frequency Array](#frequency-array)
   - [Histogram](#histogram)
5. [Installation](#installation)
6. [Running the Application](#running-the-application)
7. [Running the Unit Tests](#running-the-unit-tests)
8. [Running the Performance Benchmarks](#running-the-performance-benchmarks)
9. [Performance Results](#performance-results)
10. [Performance Charts](#performance-charts)
11. [Algorithmic Complexity Analysis](#algorithmic-complexity-analysis)
12. [Conclusion](#conclusion)

---

## Objectives

- Implement **Counting Sort** for exam scores in the fixed range 0–100.
- Build a **frequency array** that records how many students received each score.
- Display the score distribution as a **text histogram**.
- **Validate input**, rejecting non-integers, booleans and out-of-range values.
- Verify correctness with automated **unit tests**, including edge cases.
- **Benchmark** Counting Sort against Merge Sort and Python's `sorted()` on reproducible datasets.
- **Visualise** the measured results and relate them to **theoretical time and space complexity**.

---

## Technologies Used

| Technology | Purpose |
|---|---|
| **Python 3** (developed and tested with 3.14) | Implementation language |
| `unittest` (standard library) | Unit testing |
| `time.perf_counter()` (standard library) | High-resolution benchmark timing |
| `random` (standard library) | Reproducible dataset generation (seeded) |
| `csv`, `pathlib` (standard library) | Saving and loading benchmark results |
| **Matplotlib** | Performance charts (PNG) |

Matplotlib is the only third-party dependency, and it is needed only for the charts. It is listed in [`requirements.txt`](requirements.txt).

---

## Project Structure

```text
exam-score-counting-sort/
├── src/
│   ├── score_counter.py          # ScoreCounter class (main data structure)
│   ├── counting_sort.py          # Counting Sort function with input validation
│   ├── frequency_analysis.py     # Frequency array and text histogram
│   ├── merge_sort.py             # Hand-written Merge Sort (for comparison)
│   ├── main.py                   # Interactive program (accepts new input)
│   ├── performance_test.py       # Benchmark: Counting Sort vs Merge Sort vs sorted()
│   └── visualize_results.py      # Generates PNG charts from the benchmark CSV
├── tests/
│   ├── __init__.py
│   ├── test_score_counter.py     # 10 tests for ScoreCounter
│   ├── test_counting_sort.py     # 12 tests for counting_sort()
│   ├── test_frequency_analysis.py# 11 tests for build_frequency_array()
│   └── test_merge_sort.py        # 6 tests for merge_sort() / merge()
├── results/
│   ├── benchmark_results.csv     # Measured benchmark data
│   ├── algorithm_comparison.png  # Bar chart
│   └── scaling_comparison.png    # Scaling line chart
├── docs/
│   ├── report.pdf                # Written explanation (Azerbaijani)
│   └── build_report.py           # Script that generates report.pdf
├── exam_score_counting_sort.ipynb# Jupyter notebook (submission)
├── requirements.txt
├── .gitignore
└── README.md
```

---

## Core Concepts

### The `ScoreCounter` class

The project's main data structure is the `ScoreCounter` class in [`src/score_counter.py`](src/score_counter.py). It stores a private 101-element list `_counts`, where index *s* holds how many times score *s* has been added.

| Method | Purpose | Time |
|---|---|---|
| `add(score)` | Validate and count one score | O(1) |
| `add_many(scores)` | Add several scores | O(n) |
| `count(score)` | How many times a score occurs | O(1) |
| `frequencies()` | Copy of the 101-element list | O(k) |
| `sorted_scores()` | Build the sorted list from the counts | O(n + k) |
| `histogram()` / `print_histogram()` | `*` histogram of non-zero scores | O(n + k) |
| `len(counter)` | Number of scores added | O(1) |

```python
>>> from src.score_counter import ScoreCounter
>>> counter = ScoreCounter([90, 75, 90, 100, 60])
>>> counter.sorted_scores()
[60, 75, 90, 90, 100]
>>> counter.count(90)
2
```

The stand-alone functions described below implement the same ideas without a class.

### Counting Sort

Counting Sort is a **non-comparison** sorting algorithm. It never compares two scores with each other. Instead, it counts how many times each possible value occurs and then writes the values back out in ascending order.

The implementation is in [`src/counting_sort.py`](src/counting_sort.py):

1. If the input is empty, return `[]`.
2. Create a frequency array `[0] * 101`, with one counter for each score from 0 to 100.
3. For each score:
   - reject it with `ValueError` if it is not an `int`, or if it is a `bool`;
   - reject it with `ValueError` if it is outside 0–100;
   - otherwise increment `frequency[score]`.
4. For `score` from 0 to 100, append `score` to the output `frequency[score]` times.

```python
>>> from src.counting_sort import counting_sort
>>> counting_sort([85, 72, 90, 65, 100, 72])
[65, 72, 72, 85, 90, 100]
```

The function returns a **new list** and leaves the input unchanged.

> **Why are booleans rejected?** In Python, `bool` is a subclass of `int`, so `True` would otherwise be counted as the score `1`. The validation explicitly excludes it.

### Frequency Array

`build_frequency_array(scores)` in [`src/frequency_analysis.py`](src/frequency_analysis.py) returns a list of **exactly 101 integers**, where:

- the **index** is a score (0–100), and
- the **value** is the number of students who received that score.

It applies the same validation rules as `counting_sort()`. Scores that nobody received have a count of `0`, so the array length is always 101, even for empty input.

```python
>>> from src.frequency_analysis import build_frequency_array
>>> freq = build_frequency_array([85, 72, 85, 100])
>>> len(freq), freq[72], freq[85], freq[100], freq[50]
(101, 1, 2, 1, 0)
```

The frequency array is the same structure that Counting Sort builds internally. This module exposes it so it can be used for statistical analysis.

### Histogram

`print_histogram(frequency)` prints a horizontal text histogram from a frequency array. It shows **only scores that occur at least once**, with one `*` per student:

```text
EXAM SCORE HISTOGRAM
-----------------------------------
 60 | *
 75 | *
 90 | **
100 | *
```

This is the actual output of `src/main.py` for the assignment example `[90, 75, 90, 100, 60]`. `ScoreCounter.print_histogram()` produces the same format.

---

## Installation

**Prerequisite:** Python 3 must be installed and available as `python` in PowerShell. Check with:

```powershell
python --version
```

**1. Open the project folder**

```powershell
cd C:\path\to\exam-score-counting-sort
```

**2. (Recommended) Create and activate a virtual environment**

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

> If PowerShell blocks the activation script, allow local scripts for the current user:
> `Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned`

**3. Install dependencies**

```powershell
python -m pip install -r requirements.txt
```

The application, the unit tests and the benchmark use only the standard library. Matplotlib is required only by `visualize_results.py`.

---

## Running the Application

```powershell
python src\main.py
```

The program asks for scores separated by spaces or commas, for example `85, 72 0 100 72`. Press **Enter** without typing anything to use the assignment example `[90, 75, 90, 100, 60]`:

```text
Original scores: [90, 75, 90, 100, 60]
Sorted scores:   [60, 75, 90, 90, 100]

Frequency Array (non-zero entries):
Score 60: 1
Score 75: 1
Score 90: 2
Score 100: 1
```

This output is followed by the histogram shown [above](#histogram). Invalid input, such as `abc` or `150`, prints an error message instead of crashing.

---

## Running the Unit Tests

Run all tests from the project root:

```powershell
python -m unittest discover -s tests -v
```

Run a single test module:

```powershell
python -m unittest tests.test_score_counter -v
python -m unittest tests.test_counting_sort -v
python -m unittest tests.test_frequency_analysis -v
python -m unittest tests.test_merge_sort -v
```

**Test coverage (39 tests in total):**

| Area | `ScoreCounter` | `counting_sort` | `build_frequency_array` | `merge_sort` |
|---|---|---|---|---|
| Assignment example `[90, 75, 90, 100, 60]` | ✔ | ✔ | – | ✔ |
| Empty input | ✔ | ✔ | ✔ | ✔ |
| Single element | ✔ | ✔ | ✔ | ✔ |
| Duplicates / counts | ✔ | ✔ | ✔ | – |
| Boundary values (0 and 100) | ✔ | ✔ | ✔ | – |
| Frequency list length is 101 | ✔ | – | ✔ | – |
| Histogram output | ✔ | – | – | – |
| Invalid input → `ValueError` | ✔ | ✔ | ✔ | – |

The notebook `exam_score_counting_sort.ipynb` also contains plain `assert` tests for every main function, as the assignment requires.

Expected result:

```text
Ran 39 tests in ...s

OK
```

---

## Running the Performance Benchmarks

**1. Run the benchmark**

```powershell
python src\performance_test.py
```

`src/performance_test.py`:

- generates datasets of **10,000** and **100,000** valid scores (0–100) using `random.Random(42)`, so every run uses identical data;
- times **Counting Sort**, a hand-written **Merge Sort**, and **`sorted()`** with `time.perf_counter()`;
- runs each algorithm **5 times** on a fresh copy of the data and records the **average, minimum and maximum** time;
- **checks that all three algorithms produce identical output**, and stops with an error if they do not;
- prints a summary table and writes [`results/benchmark_results.csv`](results/benchmark_results.csv).

The seed, dataset sizes and number of repetitions are constants at the top of the file (`SEED`, `DATASET_SIZES`, `REPETITIONS`).

**2. Generate the charts**

```powershell
python src\visualize_results.py
```

This reads the CSV and writes two 300 DPI PNG charts to `results/`.

**3. View the results**

```powershell
Get-Content results\benchmark_results.csv
Start-Process results\algorithm_comparison.png
Start-Process results\scaling_comparison.png
```

> Each benchmark run overwrites the CSV. Re-run `visualize_results.py` afterwards so the charts match the new data.

---

## Performance Results

The figures below are taken from [`results/benchmark_results.csv`](results/benchmark_results.csv). They come from one run on the development machine with Python 3.14, seed 42 and 5 repetitions per measurement. Absolute times depend on hardware and Python version, so your results will differ.

### Execution time (milliseconds)

| Algorithm | Dataset size | Average (ms) | Min (ms) | Max (ms) |
|---|---:|---:|---:|---:|
| Counting Sort | 10,000 | 1.425 | 1.392 | 1.462 |
| Merge Sort | 10,000 | 23.807 | 22.881 | 26.402 |
| Built-in `sorted()` | 10,000 | 1.212 | 1.166 | 1.276 |
| Counting Sort | 100,000 | 15.943 | 14.829 | 17.003 |
| Merge Sort | 100,000 | 285.536 | 280.653 | 288.290 |
| Built-in `sorted()` | 100,000 | 13.372 | 12.884 | 14.114 |

### Relative performance (derived from the averages above)

| Algorithm | Time vs. Counting Sort (10,000) | Time vs. Counting Sort (100,000) | Growth from 10,000 → 100,000 |
|---|---:|---:|---:|
| Counting Sort | 1.00× | 1.00× | 11.2× |
| Merge Sort | 16.71× | 17.91× | 12.0× |
| Built-in `sorted()` | 0.85× | 0.84× | 11.0× |

Key observations:

- **Counting Sort was about 17–18× faster than Merge Sort.** Both are written in pure Python, so this difference reflects their different complexity, not implementation language.
- **`sorted()` was slightly faster than Counting Sort.** It is implemented in C, whereas Counting Sort runs a Python-level loop that also validates every element. Big-O notation describes how running time grows, not absolute speed.
- **Growth rates match the theory.** For 10× more data, a Θ(n) algorithm should take about 10× longer. A Θ(n log n) algorithm should take about 10 × log(100,000) / log(10,000) = **12.5×** longer. Merge Sort measured 12.0×. Counting Sort and `sorted()` measured about 11×, close to the linear prediction of 10×. Timing noise at the millisecond scale accounts for the small difference.

---

## Performance Charts

Both charts are generated from the CSV by `src/visualize_results.py`. They use a **logarithmic time axis**, because Merge Sort is more than an order of magnitude slower than the other two algorithms.

### Algorithm comparison

![Bar chart comparing the average execution time of Counting Sort, Merge Sort and sorted() at 10,000 and 100,000 elements](results/algorithm_comparison.png)

### Scaling with dataset size

![Line chart showing how execution time grows from 10,000 to 100,000 elements for each algorithm](results/scaling_comparison.png)

The label at the end of each line is the measured growth factor between the two dataset sizes.

---

## Algorithmic Complexity Analysis

**Notation:**

- **n** is the number of scores.
- **k** is the number of possible key values. For this project, scores are 0–100, so **k = 101**.
- *Auxiliary space* is the memory used beyond the input list. It includes the returned list, because all three functions return a new list.

### 1. Counting Sort

| Phase | Code | Cost |
|---|---|---|
| Allocate counts | `frequency = [0] * 101` | O(k) |
| Validate and count | one pass over `scores` | O(n) |
| Rebuild output | loop over all 101 values, `extend([score] * frequency[score])` | O(n + k) |

| Case | Time | Notes |
|---|---|---|
| Best | Θ(n + k) | Input order is irrelevant (empty input returns early in O(1)) |
| Average | Θ(n + k) | |
| Worst | Θ(n + k) | No input ordering is worse than any other |
| Auxiliary space | Θ(n + k) | Θ(k) for the frequency array plus Θ(n) for the output |

**Why the cost depends on both n and k.** Counting visits each of the n elements once. Rebuilding the output visits every one of the k possible values, including values with a count of zero, and writes n elements. If k is much larger than n (for example, 10 numbers from a range of one million), the k term dominates. If n is much larger than k, the n term dominates.

**Implications of the fixed range 0–100.** Because k = 101 is a **constant**:

- time simplifies to **Θ(n + 101) = Θ(n)**, which is linear in the number of students;
- the frequency array is always exactly 101 integers, so memory for the counts is O(1) and auxiliary space is Θ(n) overall;
- the k term matters only for very small inputs, because sorting 5 scores still scans all 101 counters;
- large inputs contain many duplicates (about 1,000 per value at n = 100,000), which Counting Sort handles at no extra cost;
- input validation is **required for correctness**, because a value outside the range would index outside the frequency array.

**Advantages**

- Linear time. As a non-comparison sort, it is not subject to the Ω(n log n) lower bound for comparison-based sorting.
- Performance is predictable and independent of input order.
- It produces the frequency array as a by-product, which is reused for statistics and the histogram.

**Limitations**

- It only works for integer keys within a known, bounded range.
- It is impractical when k is large relative to n.
- This implementation rebuilds values from their counts rather than moving the original objects. It is therefore suitable for plain integers, but cannot sort records such as `(student, score)` pairs by score. That would require the stable, prefix-sum variant of Counting Sort.
- The per-element validation loop runs in Python, which adds a constant-factor cost.

### 2. Merge Sort (manual implementation)

`merge_sort()` in [`src/merge_sort.py`](src/merge_sort.py) is a recursive, top-down Merge Sort. It splits the list with slicing and merges the halves using `<=`.

| Case | Time | Notes |
|---|---|---|
| Best | Θ(n log n) | Always splits fully. Already-sorted input is not detected |
| Average | Θ(n log n) | |
| Worst | Θ(n log n) | |
| Auxiliary space | Θ(n) | Slices and merged lists, plus O(log n) recursion depth |

The recursion has about log₂ n levels, and the merges at each level process n elements in total. At any moment, only the lists on the current recursion path are alive (n + n/2 + n/4 + … ≤ 2n), so peak extra memory is Θ(n). Recursion depth is about 17 for n = 100,000.

**Advantages:** guaranteed Θ(n log n) on every input; stable; works for any comparable data; well suited to parallel and external sorting.

**Limitations:** needs Θ(n) extra memory; not adaptive; slow in pure Python because every comparison, append and slice runs in the interpreter.

### 3. Python built-in `sorted()`

`sorted()` copies its input into a new list and sorts it with the same algorithm as `list.sort()`. In CPython, this is **Timsort**, an adaptive, stable hybrid merge sort described in [`Objects/listsort.txt`](https://github.com/python/cpython/blob/main/Objects/listsort.txt). The claims below are limited to documented properties:

- **Stability** is guaranteed by the language ([Sorting HOW TO](https://docs.python.org/3/howto/sorting.html)).
- **Adaptive:** it detects existing ascending runs and strictly descending runs, then merges those runs. Already-sorted input needs only about n − 1 comparisons.
- Short runs are extended with binary insertion sort before merging.
- Merging uses temporary memory proportional to the smaller run, which is at most about n/2 references.

| Case | Time | Notes |
|---|---|---|
| Best | Θ(n) | Already sorted or strictly descending input |
| Average | O(n log n) | |
| Worst | O(n log n) | |
| Auxiliary space | Θ(n) | The new list, plus up to about n/2 references during merging |

Merge-scheduling policies and internal thresholds are CPython implementation details that have changed between versions, so they are not analysed here.

**Advantages:** implemented in C with very low per-element overhead; stable and adaptive; supports `key=` and `reverse=`; well tested.

**Limitations:** as a comparison sort, it cannot beat Ω(n log n) on arbitrary input and does not exploit the 0–100 range; it requires mutually comparable elements; it does not validate the score domain.

### Complexity Comparison Table

| Property | Counting Sort | Merge Sort (manual) | Built-in `sorted()` |
|---|---|---|---|
| Strategy | Non-comparison (counting) | Comparison, divide and conquer | Comparison, adaptive hybrid merge sort (Timsort) |
| Best-case time | Θ(n + k) | Θ(n log n) | Θ(n) |
| Average-case time | Θ(n + k) | Θ(n log n) | O(n log n) |
| Worst-case time | Θ(n + k) | Θ(n log n) | O(n log n) |
| **Time with k = 101 (this project)** | **Θ(n)** | Θ(n log n) | O(n log n); Θ(n) if already sorted |
| Auxiliary space | Θ(n + k) | Θ(n) | Θ(n) |
| Auxiliary space with k = 101 | Θ(n), with a fixed 101-entry count array | Θ(n) | Θ(n) |
| Stable | N/A as implemented (rebuilds values) | Yes | Yes (guaranteed) |
| Adaptive to existing order | No | No | Yes |
| Input requirements | Integers in a known, bounded range | Any comparable values | Any mutually comparable values |
| Validates the 0–100 domain | Yes (`ValueError`) | No | No |
| Implementation language | Python | Python | C (CPython) |

---

## Conclusion

For integer exam scores in a fixed range of 0–100, **Counting Sort is the asymptotically optimal choice**. Because k = 101 is constant, it sorts in **Θ(n)** time with a constant-size frequency array. It also produces the frequency data needed for the histogram and enforces the score domain through validation. Its correctness is checked by 39 unit tests.

The benchmark confirms the theoretical analysis:

- Counting Sort was about **17–18× faster** than an equivalent pure-Python Merge Sort at both 10,000 and 100,000 elements.
- Merge Sort's measured growth of **12.0×** for 10× more data closely matches the **12.5×** predicted by Θ(n log n).
- Python's `sorted()` was slightly faster in absolute terms because it runs in C. This shows that implementation constants matter in practice, even when the asymptotic bound is higher.

In summary, Counting Sort is the best fit for this bounded domain. `sorted()` remains the best general-purpose choice when keys are unbounded or not integers.
