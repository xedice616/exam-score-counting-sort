class ScoreCounter:
    """
    Frequency-based structure for exam scores (0-100).
    Stores how many times each score occurs in a 101-element list
    and builds a sorted result using Counting Sort (no comparisons).
    """

    MIN_SCORE = 0
    MAX_SCORE = 100

    def __init__(self, scores=None):
        self._counts = [0] * (self.MAX_SCORE + 1)
        self._size = 0

        if scores is not None:
            self.add_many(scores)

    @staticmethod
    def _validate(score):
        if not isinstance(score, int) or isinstance(score, bool):
            raise ValueError("Scores must be integers.")

        if score < ScoreCounter.MIN_SCORE or score > ScoreCounter.MAX_SCORE:
            raise ValueError("Scores must be between 0 and 100.")

    def add(self, score):
        """Add one score. O(1)."""
        self._validate(score)
        self._counts[score] += 1
        self._size += 1

    def add_many(self, scores):
        """Add several scores. O(n)."""
        for score in scores:
            self.add(score)

    def count(self, score):
        """Return how many times a score occurs. O(1)."""
        self._validate(score)
        return self._counts[score]

    def frequencies(self):
        """Return a copy of the 101-element frequency list. O(k)."""
        return list(self._counts)

    def sorted_scores(self):
        """Build the sorted list from the counts. O(n + k)."""
        result = []

        for score in range(self.MAX_SCORE + 1):
            result.extend([score] * self._counts[score])

        return result

    def histogram(self):
        """Return histogram lines, one '*' per occurrence. O(n + k)."""
        lines = []

        for score in range(self.MAX_SCORE + 1):
            if self._counts[score] > 0:
                lines.append(f"{score:3} | {'*' * self._counts[score]}")

        return lines

    def print_histogram(self):
        """Print the histogram of scores."""
        print("\nEXAM SCORE HISTOGRAM")
        print("-" * 35)

        for line in self.histogram():
            print(line)

    def __len__(self):
        return self._size
