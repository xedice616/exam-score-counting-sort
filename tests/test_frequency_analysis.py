import unittest

from src.frequency_analysis import build_frequency_array


class TestBuildFrequencyArray(unittest.TestCase):

    def test_empty_list(self):
        self.assertEqual(build_frequency_array([]), [0] * 101)

    def test_single_score(self):
        frequency = build_frequency_array([50])
        self.assertEqual(frequency[50], 1)
        self.assertEqual(sum(frequency), 1)

    def test_duplicates(self):
        frequency = build_frequency_array([40, 40, 40, 20, 20])
        self.assertEqual(frequency[40], 3)
        self.assertEqual(frequency[20], 2)
        self.assertEqual(sum(frequency), 5)

    def test_all_identical_scores(self):
        frequency = build_frequency_array([75] * 10)
        self.assertEqual(frequency[75], 10)
        self.assertEqual(sum(frequency), 10)

    def test_boundary_values(self):
        frequency = build_frequency_array([0, 100, 0, 100, 100])
        self.assertEqual(frequency[0], 2)
        self.assertEqual(frequency[100], 3)
        self.assertEqual(sum(frequency), 5)

    def test_array_length_is_always_101(self):
        test_inputs = [[], [0], [100], [50, 50, 50], list(range(101))]

        for scores in test_inputs:
            with self.subTest(scores=scores):
                self.assertEqual(len(build_frequency_array(scores)), 101)

    def test_correct_frequency_counts(self):
        scores = [85, 72, 90, 65, 100, 72, 85, 85]
        expected = [0] * 101
        expected[65] = 1
        expected[72] = 2
        expected[85] = 3
        expected[90] = 1
        expected[100] = 1

        self.assertEqual(build_frequency_array(scores), expected)

    def test_negative_score(self):
        with self.assertRaises(ValueError):
            build_frequency_array([-1, 50, 60])

    def test_score_above_100(self):
        with self.assertRaises(ValueError):
            build_frequency_array([50, 101])

    def test_float_score(self):
        with self.assertRaises(ValueError):
            build_frequency_array([50, 75.5])

    def test_boolean_score(self):
        with self.assertRaises(ValueError):
            build_frequency_array([True, 50])


if __name__ == "__main__":
    unittest.main()
