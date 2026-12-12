
import pytest
from find_unique import find_unique


@pytest.mark.parametrize(
    "items, expected",
    [
        ([1, 2, 2, 3, 4, 1, 5], [3, 4, 5]),
        ([], []),
        ([7, 7, 7], []),
        ([10, 20, 30], [10, 20, 30]),
        (["a", "b", "a", "c", "d", "c"], ["b", "d"]),
        ([42], [42]),
    ],
)
def test_find_unique(items, expected):
    assert find_unique(items) == expected

