import pytest
from are_anagrams import are_anagrams


@pytest.mark.parametrize(
    "a, b, expected",
    [
        ("listen", "silent", True),
        ("Listen", "Silent", True),
        ("кот", "ток", True),
        ("cat", "cat", False),
        ("Cat", "cat", False),
        ("hello", "world", False),
        ("ab", "abb", False),
        ("", "", False),
        ("a", "a", False),
    ],
)
def test_are_anagrams(a, b, expected):
    assert are_anagrams(a, b) == expected
