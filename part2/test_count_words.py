import pytest
from count_words import count_words


@pytest.mark.parametrize(
    "sentence, expected",
    [
        ("Привет мир", 2),
        ("Один", 1),
        ("", 0),
        ("     ", 0),
        ("  много   пробелов   между словами  ", 4),
        ("Python pytest lab 4", 4),
    ],
)
def test_count_words(sentence, expected):
    assert count_words(sentence) == expected
