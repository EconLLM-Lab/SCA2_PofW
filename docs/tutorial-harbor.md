# Illustrative harbor

This walkthrough builds a fictional preference bank, reads a categorical distribution off author-written log-probabilities, reruns the sign rule on perturbations, and checks construction markers. The groups are `group_amber`, `group_basalt`, and `group_cobalt`. The dimensions are `civic_frankness`, `longview_tendency`, and `ritual_reliability`. None of these are countries or GPS dimensions. The anchors are invented. The unit is `fictional_respondent_alpha`.

Exit 0 means this construction finished. It does not fit a policy and it does not validate a population. The receipt says `population_validity` is `not_assessed`, `execution_class` is `illustrative`, and `anchor_source` is `invented`. Those strings label the fixture. They are not a test against people.

The module is `sca2_datagen_core.tutorial_harbor`, inside the existing `sca2-datagen` distribution. Root `uv sync --locked` does not put it on the path. Run it from `synthetic_generation/`, or from any directory once that distribution is installed. The command is that full module name.

Set the interpreter and the output directory at the repository root, before `cd`. The default directory is under your home cache. Override `SCA2_OUTPUT_DIR` to put the bundle somewhere else. The command writes only there. It does not read `data/`, the GPS file, or the shipped sign-label directory.

```bash
PYTHON="${SCA2_PYTHON:-$PWD/.venv/bin/python}"
SCA2_OUTPUT_DIR="${SCA2_OUTPUT_DIR:-$HOME/.cache/sca2/harbor-demo}"
mkdir -p "$SCA2_OUTPUT_DIR"
cd synthetic_generation
env -u PYTHONPATH HF_TOKEN= PYTHONDONTWRITEBYTECODE=1 \
  "$PYTHON" -m sca2_datagen_core.tutorial_harbor \
  --output-dir "$SCA2_OUTPUT_DIR"
```

Exit 0. The first stdout line is:

```text
estimand=categorical_option_distribution fictional_unit=fictional_respondent_alpha seed=20261219 population_validity=not_assessed execution_class=illustrative n_labeled_rows=12
```

The second line is `wrote` plus the absolute directory you passed.

The bundle is `labeled.jsonl` and `receipt.json`: 12 rows, 3 groups times 4 pairs. Receipt counts: `n_groups` 3, `n_pairs` 4, `n_valid_pairs` 4, `n_skipped_pairs` 0, `n_labeled_rows` 12. Seed `20261219`. Zero rule `nonnegative_is_A` (zero and positive map to A, negative to B). Near-zero threshold `0.25` is an argument of this fixture, not the constant in `sca2_datagen/relabel.py`. Temperature `0.7`.

Labeled rows have no `z_value` and no `gps_profile_vector`. Continuous anchors are only in `receipt.json` under `anchors`. The first labeled row (spacing added here for readability; the file is compact JSON):

```json
{"group": "group_amber", "pair_index": 0, "prompt": "Fictional scenario 1", "fictional_dimension": "civic_frankness", "response_a": "Fictional response A1", "response_b": "Fictional response B1", "chosen_option": "A", "chosen": "Fictional response A1", "rejected": "Fictional response B1", "near_zero": true, "labeling_rule": "deterministic_sign"}
```

`near_zero` is true because that invented anchor is 0, below 0.25 in absolute value. The option is A because a non-negative finite score maps to A. `sign_choice` in `sca2_datagen/relabel.py` calls `pole` for finite scores with the same zero rule. This path does not call `relabel`, does not expand a factorial, and does not label a country panel.

## Readout and sensitivity

The probabilities are a softmax of log-probabilities written into the fixture, at temperature 0.7. They are not estimated from a model or from respondents. `estimand` is `categorical_option_distribution`.

| options | logprobs | probabilities |
|---|---|---|
| option_ochre, option_slate, option_fern | -0.2, -0.9, -1.7 | 0.6733106233118801, 0.24769713583876996, 0.07899224084934996 |
| option_north, option_south | -0.35, -0.65 | 0.6055324872205857, 0.3944675127794143 |

`sign_sensitivity` reruns `pole` on the stored anchors. It is not a refit. `same_sign.changed` counts same-sign perturbations that moved the pole (scale by 2, and a shift of 0.5 away from zero). A passing receipt has `changed` 0. This fixture: `checks` 24, `changed` 0.

`sign_flip.changed` does not count successful changes of choice. It increments when the pole after the flip still equals the baseline, so the flip left the pole unchanged. A passing receipt has `changed` 0. The perturbation is negation for a non-zero anchor, and -0.5 at exact zero. This fixture: `checks` 12, `changed` 0.

`zero_boundary`: `anchors` 3, `same_side_A` 3, `crossed_below_B` 3. Exact zero stays on A when shifted up by 0.5, and maps to B at -0.5. `passed` is true. If `passed` were false the writer would exit 2 and would not write the bundle.

## Check

`--check` reads `receipt.json` and `labeled.jsonl`. It checks that `population_validity` is `not_assessed`, that `execution_class` is `illustrative`, that the labeled row count matches the receipt, and that each row's `chosen_option`, chosen text, and `near_zero` flag match `pole` on the stored anchor. It does not recompute the probability vector or `sign_sensitivity`. A wrong probability block, or a receipt with `sign_flip.changed` set away from 0 and `passed` set false, can still print `integrity_ok` if the labels match. Use the write receipt for sensitivity and probabilities. Use `--check` for the construction markers.

Stay in `synthetic_generation/` (or anywhere the module imports) and reuse the variables set above:

```bash
env -u PYTHONPATH HF_TOKEN= PYTHONDONTWRITEBYTECODE=1 \
  "$PYTHON" -m sca2_datagen_core.tutorial_harbor \
  --check "$SCA2_OUTPUT_DIR"
```

Exit 0. Stdout is `integrity_ok:` and that same directory. Flipping the first row's `chosen_option` from A to B exits 1, with stderr `integrity_error: row 0: chosen_option='B' expected='A'`.

Twelve labeled rows and `integrity_ok` mean the fixture's markers match its own invented anchors. They do not measure a person, a country, or a survey, and they do not reproduce 0.744. The paper path is `docs/tutorial-paper-replication.md`.
