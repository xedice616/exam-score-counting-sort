import unittest

from src.score_counter import ScoreCounter


class TestScoreCounter(unittest.TestCase):

    def test_assignment_example(self):
        counter = ScoreCounter([90, 75, 90, 100, 60])
        self.assertEqual(counter.sorted_scores(), [60, 75, 90, 90, 100])

    def test_empty_counter(self):
        counter = ScoreCounter()
        self.assertEqual(counter.sorted_scores(), [])
        self.assertEqual(len(counter), 0)
        self.assertEqual(counter.frequencies(), [0] * 101)

    def test_single_score(self):
        counter = ScoreCounter([42])
        self.assertEqual(counter.sorted_scores(), [42])
        self.assertEqual(counter.count(42), 1)

    def test_frequencies_length_is_101(self):
        self.assertEqual(len(ScoreCounter([0, 100]).frequencies()), 101)

    def test_count_duplicates(self):
        counter = ScoreCounter([90, 75, 90, 100, 60])
        self.assertEqual(counter.count(90), 2)
        self.assertEqual(counter.count(75), 1)
        self.assertEqual(counter.count(50), 0)
        self.assertEqual(len(counter), 5)

    def test_add_one_by_one(self):
        counter = ScoreCounter()
        counter.add(100)
        counter.add(0)
        counter.add(100)
        self.assertEqual(counter.sorted_scores(), [0, 100, 100])

    def test_frequencies_returns_copy(self):
        counter = ScoreCounter([50])
        frequencies = counter.frequencies()
        frequencies[50] = 99
        self.assertEqual(counter.count(50), 1)

    def test_histogram(self):
        counter = ScoreCounter([90, 75, 90, 100, 60])
        self.assertEqual(
            counter.histogram(),
            [" 60 | *", " 75 | *", " 90 | **", "100 | *"]
        )

    def test_histogram_empty(self):
        self.assertEqual(ScoreCounter().histogram(), [])

    def test_invalid_scores(self):
        for bad in [-1, 101, 75.5, True, "90"]:
            with self.subTest(score=bad):
                with self.assertRaises(ValueError):
                    ScoreCounter().add(bad)


if __name__ == "__main__":
    unittest.main()
