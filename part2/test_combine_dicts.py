import pytest
from combine_dicts import combine_dicts


@pytest.mark.parametrize(
    "d1, d2, expected",
    [
        ({"a": 1, "b": 2}, {"c": 3, "d": 4}, {"a": 1, "b": 2, "c": 3, "d": 4}),
        ({"a": 1, "b": 2}, {"b": 20, "c": 3}, {"a": 1, "b": 20, "c": 3}),
        ({}, {"x": 10}, {"x": 10}),
        ({"x": 10}, {}, {"x": 10}),
        ({}, {}, {}),
    ],
)
def test_combine_dicts_values(d1, d2, expected):
    result = combine_dicts(d1, d2)
    assert result == expected
    assert list(result.keys()) == list(expected.keys())


def test_combine_dicts_does_not_mutate_inputs():
    first = {"a": 1, "b": 2}
    second = {"b": 99, "c": 3}

    result = combine_dicts(first, second)

    assert first == {"a": 1, "b": 2}
    assert second == {"b": 99, "c": 3}
    assert result is not first
    assert result is not second
