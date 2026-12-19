"""Stdlib-only categorical probability readout for the construction core."""

from __future__ import annotations

import math
from typing import Sequence


def _is_number(value: object) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def probabilities(logprobs: Sequence[float], temperature: float) -> list[float]:
    """Return softmax probabilities over explicit log-probabilities.

    ``temperature`` is required explicitly, must be finite and positive.
    The input support must be nonempty and all values must be finite.
    Normalization subtracts the scaled maximum before exponentiation.
    """

    if not _is_number(temperature):
        raise TypeError(f"temperature must be a number, got {temperature!r}")
    temp = float(temperature)
    if not math.isfinite(temp) or temp <= 0.0:
        raise ValueError(f"temperature must be finite and > 0, got {temperature!r}")

    try:
        values = list(logprobs)
    except TypeError as exc:
        raise TypeError("logprobs must be a sequence of numbers") from exc
    if not values:
        raise ValueError("logprobs must be nonempty")

    scaled: list[float] = []
    for index, value in enumerate(values):
        if not _is_number(value):
            raise TypeError(f"logprobs[{index}] must be a number, got {value!r}")
        number = float(value)
        if not math.isfinite(number):
            raise ValueError(f"logprobs[{index}] must be finite, got {value!r}")
        scaled.append(number / temp)

    maximum = max(scaled)
    exponentials = [math.exp(value - maximum) for value in scaled]
    total = math.fsum(exponentials)
    return [value / total for value in exponentials]
