
def build_frequency_array(scores):
    """
    Build a frequency array for exam scores (0-100).
    Each index represents a score.
    Each value represents its frequency.
    """

    frequency = [0] * 101

    for score in scores:
        if not isinstance(score, int) or isinstance(score, bool):
            raise ValueError("Scores must be integers.")

        if score < 0 or score > 100:
            raise ValueError("Scores must be between 0 and 100.")

        frequency[score] += 1

    return frequency


def print_histogram(frequency):
    """
    Display a histogram of exam score frequencies.
    """

    print("\nEXAM SCORE HISTOGRAM")
    print("-" * 35)

    for score in range(101):
        if frequency[score] > 0:
            stars = "*" * frequency[score]
            print(f"{score:3} | {stars}")
