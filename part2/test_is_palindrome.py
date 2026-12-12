import pytest
from is_palindrome import is_palindrome


@pytest.mark.parametrize(
    "value, expected",
    [
        ("radar", True),
        ("Level", True),
        ("Шалаш", True),
        ("python", False),
        ("", True),
        ("a", True),
        (121, True),
        (12321, True),
        (1234, False),
        (0, True),
        (-121, False),
    ],
)
def test_is_palindrome(value, expected):
    assert is_palindrome(value) == expected
