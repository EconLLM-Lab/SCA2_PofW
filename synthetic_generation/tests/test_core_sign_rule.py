from __future__ import annotations

import inspect
import math

import pytest

from sca2_datagen_core.sign_rule import pole


def test_pole_nonnegative_is_a_rule() -> None:
    assert pole(0.15, zero_rule="nonnegative_is_A") == "A"
    assert pole(0.0, zero_rule="nonnegative_is_A") == "A"
    assert pole(-0.0, zero_rule="nonnegative_is_A") == "A"
    assert pole(-0.01, zero_rule="nonnegative_is_A") == "B"
    assert pole(1, zero_rule="nonnegative_is_A") == "A"


def test_pole_rejects_nonfinite() -> None:
    for bad in (math.nan, math.inf, -math.inf):
        with pytest.raises(ValueError):
            pole(bad, zero_rule="nonnegative_is_A")


def test_pole_requires_explicit_zero_rule_without_defaults() -> None:
    signature = inspect.signature(pole)
    assert list(signature.parameters) == ["z", "zero_rule"]
    assert signature.parameters["zero_rule"].kind is inspect.Parameter.KEYWORD_ONLY
    assert signature.parameters["zero_rule"].default is inspect.Parameter.empty
    with pytest.raises(TypeError):
        pole(0.1)  # type: ignore[call-arg]
    with pytest.raises(ValueError):
        pole(0.1, zero_rule="negative_is_A")


def test_pole_is_dimension_independent() -> None:
    signature = inspect.signature(pole)
    assert "dim" not in signature.parameters
    assert "dim_key" not in signature.parameters
    # Same finite score, same pole regardless of any dimension naming.
    assert pole(0.5, zero_rule="nonnegative_is_A") == pole(0.5, zero_rule="nonnegative_is_A")
