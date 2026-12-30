"""Tests for TINY-121: Base62 encoder."""

import string

import pytest
from app.services.base62 import Base62Encoder


def test_zero_is_not_an_empty_string():
    """AC1"""
    encoder = Base62Encoder()

    assert encoder.encode(0) == "0"


@pytest.mark.parametrize(
    ("number", "expected"),
    [(9, "9"), (10, "A"), (35, "Z"), (36, "a"), (61, "z")],
)
def test_symbols_are_digits_then_uppercase_then_lowercase(number, expected):
    """AC2"""
    encoder = Base62Encoder()

    assert encoder.encode(number) == expected


@pytest.mark.parametrize(
    ("number", "expected"),
    [(62, "10"), (125, "21"), (1000, "G8")],
)
def test_larger_numbers_use_several_symbols(number, expected):
    """AC3"""
    encoder = Base62Encoder()

    assert encoder.encode(number) == expected


@pytest.mark.parametrize("number", [-1, -62, -1000])
def test_negative_numbers_are_refused(number):
    """AC4"""
    encoder = Base62Encoder()

    with pytest.raises(ValueError):
        encoder.encode(number)


def test_different_numbers_give_different_codes():
    """AC5"""
    encoder = Base62Encoder()
    numbers = range(10_001)

    codes = {encoder.encode(number) for number in numbers}

    # A set keeps each value only once.
    assert len(codes) == len(numbers)


def test_codes_use_only_letters_and_digits():
    """AC5"""
    encoder = Base62Encoder()
    allowed = set(string.ascii_letters + string.digits)

    used = set("".join(encoder.encode(number) for number in range(10_001)))

    assert used - allowed == set()


@pytest.mark.parametrize(
    ("number", "expected_length"),
    [
        pytest.param(62**7 - 1, 7, id="largest number with 7 symbols"),
        pytest.param(62**7, 8, id="smallest number with 8 symbols"),
    ],
)
def test_code_length_grows_at_a_power_of_62(number, expected_length):
    """AC6"""
    encoder = Base62Encoder()

    code = encoder.encode(number)

    assert len(code) == expected_length


def test_encode_is_the_only_public_method():
    """AC7: there is no decode method."""
    public_methods = [
        name
        for name in dir(Base62Encoder)
        if not name.startswith("_") and callable(getattr(Base62Encoder, name))
    ]

    assert public_methods == ["encode"]
