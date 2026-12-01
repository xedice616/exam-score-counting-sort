import unittest

from src.merge_sort import merge, merge_sort


class TestMergeSort(unittest.TestCase):

    def test_assignment_example(self):
        self.assertEqual(
            merge_sort([90, 75, 90, 100, 60]),
            [60, 75, 90, 90, 100]
        )

    def test_empty_list(self):
        self.assertEqual(merge_sort([]), [])

    def test_single_element(self):
        self.assertEqual(merge_sort([7]), [7])

    def test_reverse_sorted(self):
        self.assertEqual(merge_sort([5, 4, 3, 2, 1]), [1, 2, 3, 4, 5])

    def test_input_not_modified(self):
        scores = [3, 1, 2]
        merge_sort(scores)
        self.assertEqual(scores, [3, 1, 2])

    def test_merge(self):
        self.assertEqual(merge([1, 4, 9], [2, 3, 10]), [1, 2, 3, 4, 9, 10])
        self.assertEqual(merge([], [1, 2]), [1, 2])


if __name__ == "__main__":
    unittest.main()
