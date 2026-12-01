
def counting_sort(scores):
    """
    Sort exam scores using the Counting Sort algorithm.
    Valid scores are integers between 0 and 100.
    """

    if not scores:
        return []

    frequency = [0] * 101

    for score in scores:
        if not isinstance(score, int) or isinstance(score, bool):
            raise ValueError("Scores must be integers.")

        if score < 0 or score > 100:
            raise ValueError("Scores must be between 0 and 100.")

        frequency[score] += 1

    sorted_scores = []

    for score in range(101):
        sorted_scores.extend([score] * frequency[score])

    return sorted_scores
