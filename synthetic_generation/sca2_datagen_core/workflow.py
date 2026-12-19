"""Reusable CPU construction workflow for the lightweight core.

All dimensions, dimension field name, zero rule and near-zero threshold are
explicit caller arguments. Groups are labeled exactly as provided; no sign
space is expanded and no external data is read.
"""

from __future__ import annotations

import math
from typing import Any, Mapping, Sequence

from .readout import probabilities
from .sign_rule import pole

SAME_SIGN_SHIFT = 0.5
ZERO_FLIP_NUDGE = -0.5


def _is_number(value: object) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def _finite_float(value: object, label: str) -> float:
    if not _is_number(value):
        raise TypeError(f"{label} must be a number, got {value!r}")
    number = float(value)
    if not math.isfinite(number):
        raise ValueError(f"{label} must be finite, got {value!r}")
    return number


def _normalize_dimensions(dims: Sequence[str]) -> tuple[str, ...]:
    if isinstance(dims, (str, bytes)):
        raise ValueError("dims must be a sequence of dimension names, not a string")
    dims_tuple = tuple(dims)
    if not dims_tuple:
        raise ValueError("dims must contain at least one dimension")
    for dim in dims_tuple:
        if not isinstance(dim, str) or not dim:
            raise ValueError(f"dimension names must be nonempty strings, got {dim!r}")
    if len(set(dims_tuple)) != len(dims_tuple):
        raise ValueError(f"dims must be unique, got {dims_tuple!r}")
    return dims_tuple


def _normalize_groups(
    groups: Mapping[str, Mapping[str, float]],
    dims: tuple[str, ...],
) -> dict[str, dict[str, float]]:
    if not isinstance(groups, Mapping):
        raise TypeError("groups must be a mapping of group id to dimension values")
    normalized: dict[str, dict[str, float]] = {}
    expected = set(dims)
    for group_id, vector in groups.items():
        if not isinstance(group_id, str) or not group_id:
            raise ValueError(f"group ids must be nonempty strings, got {group_id!r}")
        if not isinstance(vector, Mapping):
            raise TypeError(f"group {group_id!r} vector must be a mapping")
        keys = set(vector)
        missing = sorted(expected - keys)
        unknown = sorted(keys - expected)
        if missing:
            raise ValueError(f"group {group_id!r} missing dimensions: {missing}")
        if unknown:
            raise ValueError(f"group {group_id!r} has unknown dimensions: {unknown}")
        normalized[group_id] = {
            dim: _finite_float(vector[dim], f"groups[{group_id!r}][{dim!r}]")
            for dim in dims
        }
    return normalized


def label_groups(
    *,
    dims: Sequence[str],
    dim_field: str,
    pairs: Sequence[Mapping[str, Any]],
    groups: Mapping[str, Mapping[str, float]],
    zero_rule: str,
    near_zero: float,
) -> dict[str, Any]:
    """Label exactly the provided groups over the provided pair bank.

    The named dimension on each pair selects the group vector entry. Pair
    order and dimension-tuple order do not change named-dimension choices.
    """

    dims_tuple = _normalize_dimensions(dims)
    if not isinstance(dim_field, str) or not dim_field:
        raise ValueError(f"dim_field must be a nonempty string, got {dim_field!r}")
    threshold = _finite_float(near_zero, "near_zero")
    if threshold < 0:
        raise ValueError(f"near_zero must be nonnegative, got {near_zero!r}")
    # Validate the zero rule explicitly even when there are no rows.
    pole(0.0, zero_rule=zero_rule)

    normalized_groups = _normalize_groups(groups, dims_tuple)
    dims_set = set(dims_tuple)
    pairs_list = list(pairs)
    valid_pairs: list[tuple[int, str, str, str, str]] = []
    skipped_pairs = 0
    for pair_index, pair in enumerate(pairs_list):
        if not isinstance(pair, Mapping):
            raise TypeError(f"pair {pair_index} must be a mapping")
        prompt = pair.get("prompt")
        if not isinstance(prompt, str) or not prompt:
            raise ValueError(f"pair {pair_index} requires a nonempty prompt")
        dim = pair.get(dim_field)
        if not isinstance(dim, str) or dim not in dims_set:
            raise ValueError(
                f"pair {pair_index} dimension {dim!r} is unknown; expected one of {dims_tuple!r}"
            )
        response_a = pair.get("response_a")
        response_b = pair.get("response_b")
        if response_a is None or response_b is None:
            skipped_pairs += 1
            continue
        valid_pairs.append((pair_index, prompt, dim, response_a, response_b))

    labeled: list[dict[str, Any]] = []
    for group_id, vector in normalized_groups.items():
        for pair_index, prompt, dim, response_a, response_b in valid_pairs:
            z_value = vector[dim]
            option = pole(z_value, zero_rule=zero_rule)
            if option == "A":
                chosen, rejected = response_a, response_b
            else:
                chosen, rejected = response_b, response_a
            labeled.append(
                {
                    "group": group_id,
                    "pair_index": pair_index,
                    "prompt": prompt,
                    dim_field: dim,
                    "response_a": response_a,
                    "response_b": response_b,
                    "chosen_option": option,
                    "chosen": chosen,
                    "rejected": rejected,
                    "near_zero": abs(z_value) < threshold,
                    "labeling_rule": "deterministic_sign",
                }
            )

    return {
        "labeled": labeled,
        "groups": normalized_groups,
        "counts": {
            "n_groups": len(normalized_groups),
            "n_pairs": len(pairs_list),
            "n_valid_pairs": len(valid_pairs),
            "n_skipped_pairs": skipped_pairs,
            "n_labeled_rows": len(labeled),
        },
        "dimensions": list(dims_tuple),
        "dim_field": dim_field,
        "zero_rule": zero_rule,
        "near_zero_threshold": threshold,
    }


def sign_sensitivity(
    *,
    labeled: Sequence[Mapping[str, Any]],
    groups: Mapping[str, Mapping[str, float]],
    dim_field: str,
    zero_rule: str,
) -> dict[str, Any]:
    """Recompute pole on same-sign and sign-flip anchor perturbations."""

    same_sign_checks = 0
    same_sign_changed = 0
    sign_flip_checks = 0
    sign_flip_changed = 0
    zero_anchors = 0
    zero_same_side_a = 0
    zero_crossed_below_b = 0

    for row in labeled:
        vector = groups[row["group"]]
        z_value = float(vector[row[dim_field]])
        baseline = pole(z_value, zero_rule=zero_rule)

        perturbations = (2.0 * z_value, z_value + SAME_SIGN_SHIFT if z_value >= 0 else z_value - SAME_SIGN_SHIFT)
        for perturbed in perturbations:
            same_sign_checks += 1
            if pole(perturbed, zero_rule=zero_rule) != baseline:
                same_sign_changed += 1

        flipped = -z_value if z_value != 0 else ZERO_FLIP_NUDGE
        sign_flip_checks += 1
        if pole(flipped, zero_rule=zero_rule) == baseline:
            sign_flip_changed += 1

        if z_value == 0:
            zero_anchors += 1
            if pole(SAME_SIGN_SHIFT, zero_rule=zero_rule) == "A":
                zero_same_side_a += 1
            if pole(ZERO_FLIP_NUDGE, zero_rule=zero_rule) == "B":
                zero_crossed_below_b += 1

    passed = (
        same_sign_changed == 0
        and sign_flip_changed == 0
        and zero_same_side_a == zero_anchors
        and zero_crossed_below_b == zero_anchors
    )
    return {
        "method": "rerun_pole_on_perturbed_anchors",
        "anchor_source": "invented",
        "same_sign": {
            "checks": same_sign_checks,
            "changed": same_sign_changed,
            "perturbations": [f"scale_by_2", f"shift_away_from_zero_{SAME_SIGN_SHIFT}"],
        },
        "sign_flip": {
            "checks": sign_flip_checks,
            "changed": sign_flip_changed,
            "perturbation": f"negate_nonzero_or_{ZERO_FLIP_NUDGE}_at_zero",
        },
        "zero_boundary": {
            "anchors": zero_anchors,
            "same_side_A": zero_same_side_a,
            "crossed_below_B": zero_crossed_below_b,
        },
        "passed": passed,
    }


def categorical_option_distribution(
    *,
    logprob_rows: Sequence[Mapping[str, Any]],
    temperature: float,
) -> dict[str, Any]:
    """Turn author-written logprob rows into categorical option distributions."""

    rows_input = list(logprob_rows)
    if not rows_input:
        raise ValueError("logprob_rows must be nonempty")
    rows: list[dict[str, Any]] = []
    for index, source in enumerate(rows_input):
        if not isinstance(source, Mapping):
            raise TypeError(f"logprob_rows[{index}] must be a mapping")
        options = list(source.get("options", []))
        logprobs = list(source.get("logprobs", []))
        if len(options) < 2:
            raise ValueError(f"logprob_rows[{index}] requires at least two options")
        if len(options) != len(logprobs):
            raise ValueError(
                f"logprob_rows[{index}] options and logprobs lengths differ: "
                f"{len(options)} vs {len(logprobs)}"
            )
        computed = probabilities(logprobs, temperature)
        rows.append(
            {
                "row": index,
                "unit": source.get("unit"),
                "options": options,
                "logprobs": logprobs,
                "probabilities": computed,
            }
        )
    return {
        "estimand": "categorical_option_distribution",
        "execution_class": "illustrative",
        "temperature": float(temperature),
        "rows": rows,
    }


def run_cpu_workflow(
    *,
    dims: Sequence[str],
    dim_field: str,
    pairs: Sequence[Mapping[str, Any]],
    groups: Mapping[str, Mapping[str, float]],
    zero_rule: str,
    near_zero: float,
    logprob_rows: Sequence[Mapping[str, Any]],
    temperature: float,
    seed: int,
    fictional_unit: str,
) -> dict[str, Any]:
    """Execute construction, sensitivity diagnostics and illustrative readout."""

    if isinstance(seed, bool) or not isinstance(seed, int):
        raise TypeError(f"seed must be an integer, got {seed!r}")
    if not isinstance(fictional_unit, str) or not fictional_unit:
        raise ValueError(f"fictional_unit must be a nonempty string, got {fictional_unit!r}")

    labeling = label_groups(
        dims=dims,
        dim_field=dim_field,
        pairs=pairs,
        groups=groups,
        zero_rule=zero_rule,
        near_zero=near_zero,
    )
    sensitivity = sign_sensitivity(
        labeled=labeling["labeled"],
        groups=labeling["groups"],
        dim_field=dim_field,
        zero_rule=zero_rule,
    )
    probability_section = categorical_option_distribution(
        logprob_rows=logprob_rows,
        temperature=temperature,
    )
    diagnostics = {
        "estimand": "categorical_option_distribution",
        "execution_class": "illustrative",
        "population_validity": "not_assessed",
        "fictional_unit": fictional_unit,
        "seed": seed,
        "dimensions": labeling["dimensions"],
        "dim_field": dim_field,
        "zero_rule": zero_rule,
        "near_zero_threshold": labeling["near_zero_threshold"],
        "anchor_source": "invented",
        "counts": labeling["counts"],
        "probability_temperature": probability_section["temperature"],
        "sign_sensitivity": sensitivity,
    }
    anchors = {
        "anchor_source": "invented",
        "groups": {
            group_id: dict(vector)
            for group_id, vector in labeling["groups"].items()
        },
    }
    return {
        "labeled": labeling["labeled"],
        "diagnostics": diagnostics,
        "probabilities": probability_section,
        "anchors": anchors,
    }
