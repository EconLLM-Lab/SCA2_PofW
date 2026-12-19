from __future__ import annotations

import inspect
import json
import math
import re
import shutil
from pathlib import Path

import pytest

from sca2_datagen_core.readout import probabilities
from sca2_datagen_core.sign_rule import pole
from sca2_datagen_core import tutorial_harbor, workflow
from sca2_datagen_core.workflow import label_groups, run_cpu_workflow

DIMS = ("candor_fict", "defer_fict", "ritual_fict")
DIM_FIELD = "fictional_dimension"
GROUPS = {
    "grp_one": {"candor_fict": 0.0, "defer_fict": -0.4, "ritual_fict": 0.15},
    "grp_two": {"candor_fict": 0.6, "defer_fict": 0.2, "ritual_fict": -0.05},
    "grp_three": {"candor_fict": -0.3, "defer_fict": -0.9, "ritual_fict": -0.2},
}
PAIRS = [
    {"prompt": "p1", DIM_FIELD: "candor_fict", "response_a": "a1", "response_b": "b1"},
    {"prompt": "p2", DIM_FIELD: "defer_fict", "response_a": "a2", "response_b": "b2"},
    {"prompt": "p3", DIM_FIELD: "ritual_fict", "response_a": "a3", "response_b": "b3"},
    {"prompt": "p4", DIM_FIELD: "candor_fict", "response_a": "a4", "response_b": "b4"},
]
LOGPROB_ROWS = [
    {"unit": "fiction_unit_7", "options": ["alpha", "beta", "gamma"], "logprobs": [-0.2, -1.3, -2.4]},
    {"unit": "fiction_unit_7", "options": ["north", "south"], "logprobs": [-0.4, -0.8]},
]
ZERO_RULE = "nonnegative_is_A"
NEAR_ZERO = 0.25
TEMPERATURE = 0.6
SEED = 12345
UNIT = "fiction_unit_7"


def _run(**overrides):
    kwargs = {
        "dims": DIMS,
        "dim_field": DIM_FIELD,
        "pairs": PAIRS,
        "groups": GROUPS,
        "zero_rule": ZERO_RULE,
        "near_zero": NEAR_ZERO,
        "logprob_rows": LOGPROB_ROWS,
        "temperature": TEMPERATURE,
        "seed": SEED,
        "fictional_unit": UNIT,
    }
    kwargs.update(overrides)
    return run_cpu_workflow(**kwargs)


def test_workflow_signatures_require_explicit_arguments() -> None:
    for name in ("dims", "dim_field", "pairs", "groups", "zero_rule", "near_zero",
                 "logprob_rows", "temperature", "seed", "fictional_unit"):
        parameter = inspect.signature(run_cpu_workflow).parameters[name]
        assert parameter.default is inspect.Parameter.empty, name
    for name in ("dims", "dim_field", "pairs", "groups", "zero_rule", "near_zero"):
        parameter = inspect.signature(label_groups).parameters[name]
        assert parameter.default is inspect.Parameter.empty, name


def test_construction_labels_exactly_the_provided_groups() -> None:
    result = _run()
    labeled = result["labeled"]
    expected_rows = len(GROUPS) * len(PAIRS)
    assert len(labeled) == expected_rows
    assert {row["group"] for row in labeled} == set(GROUPS)
    assert len(labeled) != 2 ** len(DIMS)

    for row in labeled:
        z = GROUPS[row["group"]][row[DIM_FIELD]]
        expected_option = pole(z, zero_rule=ZERO_RULE)
        assert row["chosen_option"] == expected_option
        assert row["chosen"] == (row["response_a"] if expected_option == "A" else row["response_b"])
        assert row["rejected"] == (row["response_b"] if expected_option == "A" else row["response_a"])
        assert row["near_zero"] == (abs(z) < NEAR_ZERO)
        assert "z_value" not in row
        assert "gps_profile_vector" not in row

    counts = result["diagnostics"]["counts"]
    assert counts["n_groups"] == len(GROUPS)
    assert counts["n_pairs"] == len(PAIRS)
    assert counts["n_valid_pairs"] == len(PAIRS)
    assert counts["n_skipped_pairs"] == 0
    assert counts["n_labeled_rows"] == expected_rows


def test_dimension_order_swap_does_not_flip_named_choices() -> None:
    base = _run()
    swapped = _run(dims=tuple(reversed(DIMS)))
    base_map = {(row["group"], row["prompt"]): row for row in base["labeled"]}
    swapped_map = {(row["group"], row["prompt"]): row for row in swapped["labeled"]}
    assert set(base_map) == set(swapped_map)
    for key, row in base_map.items():
        assert swapped_map[key]["chosen_option"] == row["chosen_option"]
        assert swapped_map[key][DIM_FIELD] == row[DIM_FIELD]
        assert swapped_map[key]["near_zero"] == row["near_zero"]
    assert swapped["diagnostics"]["dimensions"] == list(reversed(DIMS))


def test_unknown_dimension_and_bad_group_vectors_raise() -> None:
    bad_pair = dict(PAIRS[0])
    bad_pair[DIM_FIELD] = "missing_dim"
    with pytest.raises(ValueError):
        _run(pairs=[bad_pair] + PAIRS[1:])

    missing_group_dim = {"grp_one": {"candor_fict": 0.1, "defer_fict": 0.2}}
    with pytest.raises(ValueError):
        _run(groups=missing_group_dim)

    extra_group_dim = {"grp_one": {"candor_fict": 0.1, "defer_fict": 0.2,
                                   "ritual_fict": 0.3, "unknown_dim": 0.4}}
    with pytest.raises(ValueError):
        _run(groups=extra_group_dim)

    nonfinite_group = {"grp_one": {"candor_fict": math.nan, "defer_fict": 0.2,
                                   "ritual_fict": 0.3}}
    with pytest.raises(ValueError):
        _run(groups=nonfinite_group)

    with pytest.raises(ValueError):
        _run(zero_rule="negative_is_A")


def test_pair_missing_a_side_is_counted_and_not_labeled() -> None:
    incomplete_pair = {"prompt": "p_bad", DIM_FIELD: "candor_fict", "response_a": "a"}
    pairs = PAIRS + [incomplete_pair]
    result = _run(pairs=pairs)
    labeled = result["labeled"]
    expected_valid = len(pairs) - 1
    assert len(labeled) == len(GROUPS) * expected_valid
    assert all(row["prompt"] != "p_bad" for row in labeled)
    counts = result["diagnostics"]["counts"]
    assert counts["n_skipped_pairs"] == 1
    assert counts["n_valid_pairs"] == expected_valid


def test_near_zero_threshold_is_explicit_and_used() -> None:
    low = _run(near_zero=0.05)
    high = _run(near_zero=0.25)
    for row_low, row_high in zip(low["labeled"], high["labeled"]):
        assert row_low["group"] == row_high["group"]
        assert row_low["prompt"] == row_high["prompt"]
    assert low["diagnostics"]["near_zero_threshold"] == 0.05
    assert high["diagnostics"]["near_zero_threshold"] == 0.25
    assert low["labeled"] != high["labeled"]
    for row in low["labeled"]:
        z = GROUPS[row["group"]][row[DIM_FIELD]]
        assert row["near_zero"] == (abs(z) < 0.05)


def test_sign_sensitivity_recomputed_from_perturbed_anchors() -> None:
    groups = {"grp_one": GROUPS["grp_one"]}
    result = _run(groups=groups)
    sensitivity = result["diagnostics"]["sign_sensitivity"]

    cells = [
        (group_id, pair[DIM_FIELD], groups[group_id][pair[DIM_FIELD]])
        for group_id in groups
        for pair in PAIRS
    ]
    expected_same_checks = 2 * len(cells)
    expected_flip_checks = len(cells)
    expected_changed_same = sum(
        1
        for _, _, z in cells
        for perturbed in (2.0 * z, z + 0.5 if z >= 0 else z - 0.5)
        if pole(perturbed, zero_rule=ZERO_RULE) != pole(z, zero_rule=ZERO_RULE)
    )
    expected_changed_flip = sum(
        1
        for _, _, z in cells
        if pole(-z if z != 0 else -0.5, zero_rule=ZERO_RULE) == pole(z, zero_rule=ZERO_RULE)
    )
    zero_cells = [z for _, _, z in cells if z == 0]
    assert zero_cells, "fixture must include an exact zero anchor"
    assert all(pole(z, zero_rule=ZERO_RULE) == "A" for z in zero_cells)
    assert all(pole(0.5, zero_rule=ZERO_RULE) == "A" for _ in zero_cells)
    assert all(pole(-0.5, zero_rule=ZERO_RULE) == "B" for _ in zero_cells)

    assert sensitivity["same_sign"]["checks"] == expected_same_checks
    assert sensitivity["same_sign"]["changed"] == expected_changed_same == 0
    assert sensitivity["sign_flip"]["checks"] == expected_flip_checks
    assert sensitivity["sign_flip"]["changed"] == expected_changed_flip == 0
    assert sensitivity["zero_boundary"]["anchors"] == len(zero_cells)
    assert sensitivity["zero_boundary"]["same_side_A"] == len(zero_cells)
    assert sensitivity["zero_boundary"]["crossed_below_B"] == len(zero_cells)
    assert sensitivity["passed"] is True

    smaller = _run(groups={"grp_three": GROUPS["grp_three"]}, pairs=PAIRS[:1])
    small_sens = smaller["diagnostics"]["sign_sensitivity"]
    assert small_sens["same_sign"]["checks"] == 2
    assert small_sens["sign_flip"]["checks"] == 1


def test_readout_uses_author_written_logprobs_and_temperature() -> None:
    result = _run()
    probabilities_section = result["probabilities"]
    assert probabilities_section["estimand"] == "categorical_option_distribution"
    assert probabilities_section["execution_class"] == "illustrative"
    assert probabilities_section["temperature"] == TEMPERATURE
    assert len(probabilities_section["rows"]) == len(LOGPROB_ROWS)
    for row, source in zip(probabilities_section["rows"], LOGPROB_ROWS):
        expected = probabilities(source["logprobs"], TEMPERATURE)
        assert row["options"] == source["options"]
        assert row["probabilities"] == expected
        assert abs(sum(row["probabilities"]) - 1.0) <= 1e-12

    with pytest.raises(ValueError):
        _run(logprob_rows=[{"unit": UNIT, "options": ["only"], "logprobs": [-0.1]}])


def test_diagnostics_markers_and_no_population_claim() -> None:
    diagnostics = _run()["diagnostics"]
    assert diagnostics["population_validity"] == "not_assessed"
    assert isinstance(diagnostics["population_validity"], str)
    assert diagnostics["population_validity"] is not True
    assert diagnostics["population_validity"] is not False
    assert diagnostics["execution_class"] == "illustrative"
    assert diagnostics["estimand"] == "categorical_option_distribution"
    assert diagnostics["fictional_unit"] == UNIT
    assert diagnostics["seed"] == SEED
    assert diagnostics["anchor_source"] == "invented"
    assert diagnostics["dimensions"] == list(DIMS)
    assert diagnostics["dim_field"] == DIM_FIELD
    assert diagnostics["zero_rule"] == ZERO_RULE
    assert diagnostics["near_zero_threshold"] == NEAR_ZERO


def test_tutorial_harbor_cli_fixture_and_tamper_check(tmp_path, capsys) -> None:
    fixture = json.loads((Path(__file__).resolve().parents[1] / "examples" / "harbor" / "fixture.json").read_text())
    assert fixture == tutorial_harbor.FICTIONAL_FIXTURE

    out = tmp_path / "harbor_out"
    code = tutorial_harbor.main(["--output-dir", str(out)])
    assert code == 0
    stdout = capsys.readouterr().out
    assert "categorical_option_distribution" in stdout
    assert fixture["fictional_unit"] in stdout
    assert str(fixture["seed"]) in stdout
    assert "population_validity=not_assessed" in stdout

    files = sorted(path.relative_to(out).as_posix() for path in out.rglob("*") if path.is_file())
    assert files == ["labeled.jsonl", "receipt.json"]

    receipt = json.loads((out / "receipt.json").read_text())
    assert receipt["population_validity"] == "not_assessed"
    assert isinstance(receipt["population_validity"], str)
    assert receipt["execution_class"] == "illustrative"
    assert receipt["fictional_unit"] == fixture["fictional_unit"]
    assert receipt["seed"] == fixture["seed"]
    assert receipt["anchor_source"] == "invented"
    assert receipt["near_zero_threshold"] == fixture["near_zero_threshold"]
    assert receipt["near_zero_threshold"] != 0.10

    labeled = [json.loads(line) for line in (out / "labeled.jsonl").read_text().splitlines()]
    expected_rows = len(fixture["groups"]) * len(fixture["pairs"])
    assert len(labeled) == expected_rows
    assert all("z_value" not in row and "gps_profile_vector" not in row for row in labeled)
    for row in labeled:
        z = fixture["groups"][row["group"]][row[fixture["dim_field"]]]
        assert row["chosen_option"] == pole(z, zero_rule=fixture["zero_rule"])
        assert row["near_zero"] == (abs(z) < fixture["near_zero_threshold"])
    for row, source in zip(receipt["probabilities"]["rows"], fixture["logprob_rows"]):
        assert row["probabilities"] == probabilities(source["logprobs"], fixture["temperature"])

    assert tutorial_harbor.main(["--check", str(out)]) == 0

    tampered = tmp_path / "harbor_tampered"
    shutil.copytree(out, tampered)
    rows = [json.loads(line) for line in (tampered / "labeled.jsonl").read_text().splitlines()]
    rows[0]["chosen_option"] = "B" if rows[0]["chosen_option"] == "A" else "A"
    (tampered / "labeled.jsonl").write_text("".join(json.dumps(row) + "\n" for row in rows))
    assert tutorial_harbor.main(["--check", str(tampered)]) != 0


def test_core_sources_stay_independent_of_paper_and_heavy_modules() -> None:
    package = Path(workflow.__file__).resolve().parent
    forbidden = [
        r"\bsca2_datagen(?!_core)\b",
        r"\bpaper_a\b",
        r"\bpaper_b\b",
        r"\btrain_country\b",
        r"\bscore_cohort\b",
        r"\brun_teacher_pipeline\b",
        r"\bGPS_DIMENSIONS\b",
        r"\ball_units\b",
        r"\bexport_sign_relabel\b",
        r"\brun_label\b",
        r"\bgps_dimension\b",
        r"\bimport numpy\b",
        r"\bimport pandas\b",
    ]
    for name in ("readout.py", "workflow.py", "tutorial_harbor.py"):
        text = (package / name).read_text()
        for pattern in forbidden:
            assert not re.search(pattern, text), (name, pattern)
