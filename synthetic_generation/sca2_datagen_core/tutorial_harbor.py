"""Executable fictional transfer fixture for the lightweight core.

Run ``python -m sca2_datagen_core.tutorial_harbor --output-dir DIR`` to write
an illustrative construction and readout bundle, or ``--check DIR`` to verify
the integrity of a previously written bundle. All identifiers and magnitudes
are invented; the unit is fiction and population validity is not assessed.
"""

from __future__ import annotations

import argparse
import copy
import json
import sys
from pathlib import Path
from typing import Any

from .sign_rule import pole
from .workflow import run_cpu_workflow

FICTIONAL_FIXTURE: dict[str, Any] = {
    "fictional_unit": "fictional_respondent_alpha",
    "seed": 20261219,
    "dimensions": ["civic_frankness", "longview_tendency", "ritual_reliability"],
    "dim_field": "fictional_dimension",
    "zero_rule": "nonnegative_is_A",
    "near_zero_threshold": 0.25,
    "temperature": 0.7,
    "anchor_source": "invented",
    "groups": {
        "group_amber": {
            "civic_frankness": 0.0,
            "longview_tendency": -0.4,
            "ritual_reliability": 0.1,
        },
        "group_basalt": {
            "civic_frankness": 0.6,
            "longview_tendency": 0.0,
            "ritual_reliability": -0.05,
        },
        "group_cobalt": {
            "civic_frankness": -0.35,
            "longview_tendency": -0.9,
            "ritual_reliability": 0.45,
        },
    },
    "pairs": [
        {
            "prompt": "Fictional scenario 1",
            "fictional_dimension": "civic_frankness",
            "response_a": "Fictional response A1",
            "response_b": "Fictional response B1",
        },
        {
            "prompt": "Fictional scenario 2",
            "fictional_dimension": "longview_tendency",
            "response_a": "Fictional response A2",
            "response_b": "Fictional response B2",
        },
        {
            "prompt": "Fictional scenario 3",
            "fictional_dimension": "ritual_reliability",
            "response_a": "Fictional response A3",
            "response_b": "Fictional response B3",
        },
        {
            "prompt": "Fictional scenario 4",
            "fictional_dimension": "civic_frankness",
            "response_a": "Fictional response A4",
            "response_b": "Fictional response B4",
        },
    ],
    "logprob_rows": [
        {
            "unit": "fictional_respondent_alpha",
            "options": ["option_ochre", "option_slate", "option_fern"],
            "logprobs": [-0.2, -0.9, -1.7],
        },
        {
            "unit": "fictional_respondent_alpha",
            "options": ["option_north", "option_south"],
            "logprobs": [-0.35, -0.65],
        },
    ],
}


def build_fictional_inputs() -> dict[str, Any]:
    """Return a copy of the embedded fictional fixture."""

    return copy.deepcopy(FICTIONAL_FIXTURE)


def run_fictional_fixture() -> dict[str, Any]:
    fixture = build_fictional_inputs()
    return run_cpu_workflow(
        dims=tuple(fixture["dimensions"]),
        dim_field=fixture["dim_field"],
        pairs=fixture["pairs"],
        groups=fixture["groups"],
        zero_rule=fixture["zero_rule"],
        near_zero=fixture["near_zero_threshold"],
        logprob_rows=fixture["logprob_rows"],
        temperature=fixture["temperature"],
        seed=fixture["seed"],
        fictional_unit=fixture["fictional_unit"],
    )


def write_outputs(result: dict[str, Any], output_dir: Path) -> dict[str, Any]:
    """Write the bundle only below ``output_dir`` and return the receipt."""

    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    labeled_path = output_dir / "labeled.jsonl"
    with labeled_path.open("w", encoding="utf-8") as handle:
        for row in result["labeled"]:
            handle.write(json.dumps(row, ensure_ascii=False, separators=(",", ":")) + "\n")

    diagnostics = result["diagnostics"]
    receipt = {
        "schema_version": 1,
        "execution_class": diagnostics["execution_class"],
        "population_validity": diagnostics["population_validity"],
        "estimand": diagnostics["estimand"],
        "fictional_unit": diagnostics["fictional_unit"],
        "seed": diagnostics["seed"],
        "dimensions": diagnostics["dimensions"],
        "dim_field": diagnostics["dim_field"],
        "zero_rule": diagnostics["zero_rule"],
        "near_zero_threshold": diagnostics["near_zero_threshold"],
        "anchor_source": diagnostics["anchor_source"],
        "counts": diagnostics["counts"],
        "sign_sensitivity": diagnostics["sign_sensitivity"],
        "temperature": diagnostics["probability_temperature"],
        "probabilities": result["probabilities"],
        "anchors": result["anchors"],
        "artifacts": {"labeled": "labeled.jsonl"},
    }
    (output_dir / "receipt.json").write_text(
        json.dumps(receipt, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    return receipt


def check_integrity(output_dir: Path) -> list[str]:
    """Recompute expected labels from stored anchors and report mismatches."""

    output_dir = Path(output_dir)
    receipt_path = output_dir / "receipt.json"
    labeled_path = output_dir / "labeled.jsonl"
    problems: list[str] = []
    if not receipt_path.is_file():
        return [f"missing receipt: {receipt_path}"]
    if not labeled_path.is_file():
        return [f"missing labeled rows: {labeled_path}"]

    receipt = json.loads(receipt_path.read_text(encoding="utf-8"))
    labeled = [
        json.loads(line)
        for line in labeled_path.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    if receipt.get("population_validity") != "not_assessed":
        problems.append(f"population_validity must be 'not_assessed', got {receipt.get('population_validity')!r}")
    if receipt.get("execution_class") != "illustrative":
        problems.append(f"execution_class must be 'illustrative', got {receipt.get('execution_class')!r}")

    dim_field = receipt.get("dim_field")
    zero_rule = receipt.get("zero_rule")
    near_zero = receipt.get("near_zero_threshold")
    anchors = receipt.get("anchors", {}).get("groups", {})
    counts = receipt.get("counts", {})
    if counts.get("n_labeled_rows") != len(labeled):
        problems.append(
            f"row count mismatch: receipt={counts.get('n_labeled_rows')!r} labeled={len(labeled)}"
        )

    for index, row in enumerate(labeled):
        group_id = row.get("group")
        dim = row.get(dim_field)
        vector = anchors.get(group_id)
        if not isinstance(vector, dict) or dim not in vector:
            problems.append(f"row {index}: no anchor for group={group_id!r} dim={dim!r}")
            continue
        z_value = float(vector[dim])
        expected_option = pole(z_value, zero_rule=zero_rule)
        if row.get("chosen_option") != expected_option:
            problems.append(
                f"row {index}: chosen_option={row.get('chosen_option')!r} "
                f"expected={expected_option!r}"
            )
        expected_chosen = row.get("response_a") if expected_option == "A" else row.get("response_b")
        if row.get("chosen") != expected_chosen:
            problems.append(f"row {index}: chosen text does not match option")
        if row.get("near_zero") != (abs(z_value) < near_zero):
            problems.append(f"row {index}: near_zero flag does not match anchor")
    return problems


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Run the fictional transfer fixture for the lightweight core"
    )
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--output-dir", type=Path, help="directory to write the fixture bundle")
    mode.add_argument("--check", type=Path, help="verify integrity of an existing bundle")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.check is not None:
        problems = check_integrity(args.check)
        if problems:
            for problem in problems:
                print(f"integrity_error: {problem}", file=sys.stderr)
            return 1
        print(f"integrity_ok: {args.check}")
        return 0

    result = run_fictional_fixture()
    if not result["diagnostics"]["sign_sensitivity"]["passed"]:
        print("sign_sensitivity check failed", file=sys.stderr)
        return 2
    receipt = write_outputs(result, args.output_dir)
    print(
        "estimand=categorical_option_distribution "
        f"fictional_unit={receipt['fictional_unit']} "
        f"seed={receipt['seed']} "
        f"population_validity={receipt['population_validity']} "
        f"execution_class={receipt['execution_class']} "
        f"n_labeled_rows={receipt['counts']['n_labeled_rows']}"
    )
    print(f"wrote {args.output_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
