from score_counter import ScoreCounter


DEFAULT_SCORES = [90, 75, 90, 100, 60]
BOM = chr(0xFEFF)  # invisible byte-order mark PowerShell may add to piped input


def parse_scores(text):
    """
    Convert text such as "90, 75 90" into a list of integers.
    Commas and spaces are both accepted as separators.
    """

    parts = text.replace(BOM, "").replace(",", " ").split()
    scores = []

    for part in parts:
        try:
            scores.append(int(part))
        except ValueError:
            raise ValueError(f"'{part}' is not an integer score.")

    return scores


def show_results(scores):
    counter = ScoreCounter(scores)

    print("\nOriginal scores:", scores)
    print("Sorted scores:  ", counter.sorted_scores())

    print("\nFrequency Array (non-zero entries):")
    frequencies = counter.frequencies()
    for score in range(101):
        if frequencies[score] > 0:
            print(f"Score {score}: {frequencies[score]}")

    counter.print_histogram()


def main():
    print("Enter exam scores (0-100) separated by spaces or commas.")
    text = input(f"Press Enter for the example {DEFAULT_SCORES}: ")
    text = text.replace(BOM, "").strip()

    try:
        scores = parse_scores(text) if text else DEFAULT_SCORES
        show_results(scores)
    except ValueError as error:
        print(f"Error: {error}")


if __name__ == "__main__":
    main()
