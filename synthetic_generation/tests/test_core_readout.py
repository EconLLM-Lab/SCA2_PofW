from __future__ import annotations

import importlib.util
import math
import sys
from pathlib import Path

import pytest

from sca2_datagen_core.readout import probabilities


_FROZEN_EVAL_LIB_NAME = "frozen_eval_lib_for_f3_readout_check"
_FROZEN_IMPORT_NAMES = (_FROZEN_EVAL_LIB_NAME, "eval_config", "paths")


def _load_frozen_stable_softmax():
    paper_b = Path(__file__).resolve().parents[2] / "paper_b"
    path_before = list(sys.path)
    modules_before = {name: sys.modules.get(name) for name in _FROZEN_IMPORT_NAMES}
    try:
        # eval_lib.py imports eval_config, which imports paths, so paper_b must be
        # searchable while it executes. Restore the search state immediately so
        # paper_b never shadows the datagen tests package.
        sys.path.insert(0, str(paper_b))
        spec = importlib.util.spec_from_file_location(
            _FROZEN_EVAL_LIB_NAME, paper_b / "eval_lib.py"
        )
        assert spec is not None and spec.loader is not None
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
    finally:
        sys.path[:] = path_before
        for name, previous in modules_before.items():
            if previous is None:
                sys.modules.pop(name, None)
            else:
                sys.modules[name] = previous
    return module.stable_softmax


def test_load_frozen_stable_softmax_leaves_import_search_state_unchanged() -> None:
    state_names = _FROZEN_IMPORT_NAMES + ("tests", "tests.conftest")
    path_before = list(sys.path)
    modules_before = {name: sys.modules.get(name) for name in state_names}
    stable_softmax = _load_frozen_stable_softmax()
    assert callable(stable_softmax)
    assert sys.path == path_before
    for name, previous in modules_before.items():
        assert sys.modules.get(name) is previous, name


def test_probabilities_requires_explicit_temperature() -> None:
    with pytest.raises(TypeError):
        probabilities([0.0, -1.0])


def test_probabilities_validates_support_and_temperature() -> None:
    for bad_support in ([], [math.nan, 0.0], [0.0, math.inf], [0.0, -math.inf]):
        with pytest.raises(ValueError):
            probabilities(bad_support, 1.0)
    for bad_temperature in (0.0, -1.0, math.nan, math.inf, -math.inf):
        with pytest.raises(ValueError):
            probabilities([0.0, -1.0], bad_temperature)
    with pytest.raises(TypeError):
        probabilities([0.0, -1.0], True)
    with pytest.raises(TypeError):
        probabilities([0.0, "not-a-number"], 1.0)


def test_probabilities_single_support_is_one() -> None:
    assert probabilities([-3.2], 0.5) == [1.0]


def test_probabilities_matches_frozen_stable_softmax_characterization() -> None:
    stable_softmax = _load_frozen_stable_softmax()
    cases = [
        ([-0.2, -1.1, -2.0], 0.7),
        ([2.5, -3.0, 0.4, 1.2], 1.8),
        ([-1000.0, -1000.5, -1001.0], 0.5),
        ([800.0, 800.0, 799.0], 2.0),
        ([0.0, 0.0], 0.3),
        ([1000.0, -1000.0], 1.0),
        ([5.0, 5.0, 5.0, 5.0], 0.25),
    ]
    for logprobs, temperature in cases:
        ours = probabilities(logprobs, temperature)
        frozen = [float(value) for value in stable_softmax(logprobs, temperature)]
        assert len(ours) == len(frozen)
        assert all(math.isfinite(value) for value in ours)
        assert abs(sum(ours) - 1.0) <= 1e-12
        max_abs_diff = max(abs(a - b) for a, b in zip(ours, frozen))
        # Measured stdlib-vs-numpy agreement is well inside 1e-12; this is a
        # tolerance, not a claim of bit-for-bit equality.
        assert max_abs_diff <= 1e-12, (logprobs, temperature, max_abs_diff)
