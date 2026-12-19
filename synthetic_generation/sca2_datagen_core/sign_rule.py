"""Dimension-independent finite sign rule for the construction core."""

from __future__ import annotations

import math

ZERO_RULE = "nonnegative_is_A"


def pole(z: float, *, zero_rule: str) -> str:
    """Return the option pole for a finite score ``z``.

    ``zero_rule`` is required explicitly; the only supported rule is
    ``"nonnegative_is_A"``: z >= 0 maps to "A" and z < 0 maps to "B".
    Non-finite scores raise ValueError, consistent with the historical
    ``sca2_datagen.relabel.sign_choice``.
    """

    if zero_rule != ZERO_RULE:
        raise ValueError(f"zero_rule must be {ZERO_RULE!r}, got {zero_rule!r}")
    if not math.isfinite(z):
        raise ValueError(f"z must be finite, got {z!r}")
    return "A" if z >= 0 else "B"
