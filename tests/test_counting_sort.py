
import unittest

from src.counting_sort import counting_sort


class TestCountingSort(unittest.TestCase):

    def test_normal_sorting(self):
        self.assertEqual(
            counting_sort([85, 72, 90, 65, 100, 72]),
            [65, 72, 72, 85, 90, 100]
        )

    def test_assignment_example(self):
        self.assertEqual(
            counting_sort([90, 75, 90, 100, 60]),
            [60, 75, 90, 90, 100]
        )

    def test_empty_list(self):
        self.assertEqual(counting_sort([]), [])

    def test_single_element(self):
        self.assertEqual(counting_sort([50]), [50])

    def test_duplicates(self):
        self.assertEqual(
            counting_sort([40, 40, 40, 20, 20]),
            [20, 20, 40, 40, 40]
        )

    def test_boundary_values(self):
        self.assertEqual(
            counting_sort([100, 0, 50, 1, 99]),
            [0, 1, 50, 99, 100]
        )

    def test_already_sorted(self):
        scores = [10, 20, 30, 40, 50]
        self.assertEqual(counting_sort(scores), scores)

    def test_reverse_sorted(self):
        self.assertEqual(
            counting_sort([100, 80, 60, 40, 20]),
            [20, 40, 60, 80, 100]
        )

    def test_negative_score(self):
        with self.assertRaises(ValueError):
            counting_sort([-1, 50, 60])

    def test_score_above_100(self):
        with self.assertRaises(ValueError):
            counting_sort([50, 101])

    def test_float_score(self):
        with self.assertRaises(ValueError):
            counting_sort([50, 75.5])

    def test_boolean_score(self):
        with self.assertRaises(ValueError):
            counting_sort([True, 50])


if __name__ == "__main__":
    unittest.main()
