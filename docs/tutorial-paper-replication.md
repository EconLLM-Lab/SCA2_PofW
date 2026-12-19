# What a CPU checkout can check

This page is not a retraining and not a full replication. The README headline, an adapter-GPS Spearman correlation of 0.744 on sixteen countries and nine trust items, is not recomputed here. Recomputing it needs the GPS country file in DATA.md. Nothing below starts GPU training or option-likelihood scoring.

Commands assume the repository root, after `uv sync --locked` as the README says. Set the interpreter and the plan directory before any later `cd`. Plans go under `SCA2_RUNS_ROOT`, not under the repository `runs/` directory.

A Git clone is the recommended development checkout. It is not a prerequisite for the CPU checks on the repaired source archive. That archive has no `.git` and no `.venv` until `uv sync --locked`. What that install showed is in [verification.md](verification.md). The measurement is not licensed-data replication and it did not train a model.

The CPU setup examples in both paper guides use `uv sync --locked`.

```bash
PYTHON="${SCA2_PYTHON:-$PWD/.venv/bin/python}"
SCA2_RUNS_ROOT="${SCA2_RUNS_ROOT:-$HOME/.cache/sca2/paper-plans}"
mkdir -p "$SCA2_RUNS_ROOT"
```

## Frozen artifacts

`paper_a/replication/_cells/01_verify.py` compares committed files with `paper_a/replication/HASHES.md`. A public sha recorded in `PUBLIC_REDACTIONS.md` counts as a pass for that redacted file.

```bash
env -u PYTHONPATH HF_TOKEN= PYTHONDONTWRITEBYTECODE=1 \
  "$PYTHON" paper_a/replication/_cells/01_verify.py
```

Exit 0. The script prints `ok` 3, `ok_via_declared_redaction` containing `paper_a/outputs/paper_a/country_item_scores.csv`, empty `missing` and `mismatch`, then `Tier A passed.` The scores file matches the declared public redaction, not the lab digest in `HASHES.md`.

Paper B's locked table is `paper_b/results/NUMBERS_TABLE.csv`. This test reads committed aggregates. It does not read respondent microdata.

```bash
env -u PYTHONPATH HF_TOKEN= PYTHONDONTWRITEBYTECODE=1 \
  "$PYTHON" -m pytest paper_b/tests/test_build_numbers_table.py -q -p no:cacheprovider
```

Exit 0: `30 passed, 4 skipped`. The four skips say they need development history kept in the private lab repository, one of them a preregistration tag. That is a limit of this public export. It is not a missing-license skip. The other thirty compare the committed aggregates.

`paper_a/22_paper_a_surface.py` is the surface script named in the README. Without the GPS country file it does not recompute the adapter-GPS correlation.

```bash
env -u PYTHONPATH HF_TOKEN= PYTHONDONTWRITEBYTECODE=1 \
  "$PYTHON" paper_a/22_paper_a_surface.py
```

Exit 0. It prints that the `tvd` column is absent, that GPS z-scores are not in the checkout, and that the adapter-GPS headline was not recomputed. See DATA.md.

## Plans, not jobs

`sca2 train` and `sca2 eval` write a plan. `train.wired` and `eval.wired` are false. `--execute` is refused and is not a step on this page.

The train refusal still says the notebook `sca2/train.py` is the GPU path. That sentence is legacy. `sca2/train.py` is the planner. Paper training is `paper_b/train_country.py`. Option-likelihood scoring is `paper_b/score_cohort.py`. The eval refusal already names `paper_b/score_cohort.py`. Do not run either paper script from this walkthrough. Both need a GPU stack and licensed inputs this page does not provide.

```bash
env -u PYTHONPATH HF_TOKEN= PYTHONDONTWRITEBYTECODE=1 \
  "$PYTHON" -m sca2 show --protocol sca2/protocols/gps_sign_dpo_wvs.toml
```

Exit 0. Stable lines: `status label_wired`, `labeling deterministic_sign`, `train wired=False`, `eval wired=False`, protocol hash `c510f0b9c3769cee`. A `root` line prints your checkout path.

```bash
env -u PYTHONPATH HF_TOKEN= PYTHONDONTWRITEBYTECODE=1 \
  "$PYTHON" -m sca2 train --protocol sca2/protocols/gps_sign_dpo_wvs.toml \
  --countries USA --runs-root "$SCA2_RUNS_ROOT"
```

Exit 0. Status `planned`, rule `dpo_qlora`, `rows 658`, country `USA`. The plan's `execute` field is false. `658` is a line count of the public `D_syn_USA.jsonl`. It is not a paper result. The shipped sign-label directory is not rewritten. The plan file is `train_plan.json` under `$SCA2_RUNS_ROOT`.

```bash
env -u PYTHONPATH HF_TOKEN= PYTHONDONTWRITEBYTECODE=1 \
  "$PYTHON" -m sca2 eval --protocol sca2/protocols/gps_sign_dpo_wvs.toml \
  --runs-root "$SCA2_RUNS_ROOT"
```

Exit 0. Status `planned`, `items 35  mapped=30  demographic=5`, `rows 30`, rule `tvd`, claim `fixed_policy_proximity`. That 35 is the row count of `sca2/data/question_map_wvs_edited.csv`. Five rows are demographic. No respondent file is opened. The plan file is `eval_plan.json` under `$SCA2_RUNS_ROOT`.

`sca2 generate` without `--materialize` only inspects the frozen June 23 bank. It does not call a teacher. `generate --materialize` is refused. `sca2 label` is not part of this page.

## Not on this page

Licensed prerequisites are listed in DATA.md. The GPS country file (`data/GPS/GPS_dataset_country_level/country_gps.dta`) is needed to recompute the adapter–GPS headline. Rebuilding model-to-human distances with `paper_a/tvd_rebuild.py` additionally needs WVS data and the derived extracts; Paper B respondent-based tests have their own listed prerequisites. `paper_a/reproduce_tables.py` stops when `tvd` is absent. Those data-dependent operations are not the frozen checks above.

Also absent here, and not reconstructed on this page: continuous GPS z-scores (`gps_z_vectors.json`; see PUBLIC_REDACTIONS.md), the public `tvd` column, files marked withheld, Paper B adapter weights, and the development history the four skipped tests ask for. No `uv sync --extra gpu`, no `paper_b/train_country.py`, and no `paper_b/score_cohort.py`.

The other walkthrough, `docs/tutorial-harbor.md`, uses invented inputs. A green run there is not a check of this page and not evidence about people.
