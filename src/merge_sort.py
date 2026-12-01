def merge_sort(scores):
    """
    Sort scores using a top-down Merge Sort.
    Returns a new list and leaves the input unchanged.
    """

    if len(scores) <= 1:
        return list(scores)

    middle = len(scores) // 2
    left = merge_sort(scores[:middle])
    right = merge_sort(scores[middle:])

    return merge(left, right)


def merge(left, right):
    """
    Merge two sorted lists into one sorted list.
    """

    merged = []
    i = 0
    j = 0

    while i < len(left) and j < len(right):
        if left[i] <= right[j]:
            merged.append(left[i])
            i += 1
        else:
            merged.append(right[j])
            j += 1

    merged.extend(left[i:])
    merged.extend(right[j:])

    return merged
