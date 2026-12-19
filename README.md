# SCA2_PofW

Synthetic Cultural Agents from aggregate anchors. EconLLM Lab.

Country signs from the Global Preferences Survey label one shared bank of synthetic preference pairs. Each sign profile is written into a small DPO adapter. Evaluation prompts do not name a country.

This is a curated public release. It has a fresh git history. How it was produced, and what is not here, is in [PROVENANCE.md](PROVENANCE.md).

## Start

Clone the repository when you are developing. A clone is recommended. It is not required for the CPU checks on the repaired source archive.

```bash
uv sync --locked
```

That builds `.venv` from `pyproject.toml` and `uv.lock` (Python 3.14). Do not install packages into the system Python. Run project Python as `env -u PYTHONPATH .venv/bin/python`.

Then use the [researcher guide](docs/README.md): a CPU example, the paper's released evidence, or a coding agent.

[![SCA2 codebase and researcher usage map](docs/assets/researcher-map.svg)](docs/README.md)

Open `docs/index.html` locally in a browser. No documentation build is required. A hosted copy of this guide is not published. GitHub renders the diagram above; it does not embed the interactive HTML.

## What this repository offers

- Paper A is published. Paper B is in preparation. The headline, and the limit on what it shows, is under Papers.
- `sca2 train` and `sca2 eval` write plans. They do not launch GPU work, and `--execute` is refused.
- The construction core ships inside the existing `sca2-datagen` distribution. It is not a separate framework.
- CPU checks compare frozen files and shipped aggregates. They do not retrain a model.

## CPU first

Follow [docs/tutorial-harbor.md](docs/tutorial-harbor.md). The fictional example works without Git and without a survey file. A green run is a construction check on invented inputs. It is not evidence about people, and it does not recompute the paper headline.

Paper checks that stay on CPU are under Replicate.

## Limits

Passing frozen-file checks does not establish full scientific replication. Licensed microdata is not in this repository. Tests skip when those files, or private development history, are absent. The CLI plans only. The construction core stays inside the existing distribution.

On 2026-12-19 the repaired source archive was installed with `uv sync --locked --offline` in a new environment (uv-managed Python 3.14.9, warm cache, unchanged lock). The root suite was 634 passed, 49 skipped. The generator suite was 85 passed, 3 xfailed. The numbers table matched the frozen file. The harbor fixture repeated, and a tampered label was rejected. That install did not train a model or read licensed data, and it was not a cold-network install. File identities, and the older missing-interpreter run, are in [docs/verification.md](docs/verification.md).

## Papers

| Paper | What it is | Where |
|---|---|---|
| A | Synthetic Cultural Agents from Aggregate Anchors (Gonzalez-Bonorino, Biriukova, Capra) | [arXiv:2610.06562](https://arxiv.org/abs/2610.06562) |
| B | Journal version of A | In preparation. Manuscript to be added with its preprint. |

Paper A's headline, on sixteen countries and nine trust items, is an adapter-GPS Spearman correlation of 0.744. That is coarse sign transfer, not recovery of magnitudes within a sign.

A live demo of the workbench is at <https://huggingface.co/spaces/EconLLM/sca2-workbench>. The source repository is private for now.

## Data

Licensed survey files are not in this repository. [DATA.md](DATA.md) is the current access documentation: where each file comes from, where to put it, and what an anonymous client can see of the Hugging Face artifacts. Older release checklists (`paper_a/replication/ARXIV_GATES.md`, `manuscripts/paper_a/README.md`, `data/phase2/README.md`) are historical. They are not the access note.

## Architecture

The paper stack and the construction core are different objects in one checkout.

- `sca2/` is the protocol CLI. `sca2 train` and `sca2 eval` write a plan. They do not launch GPU work, and `--execute` is refused. The train refusal still names `sca2/train.py` as a notebook. That wording is legacy: `sca2/train.py` is the planner. Paper training is `paper_b/train_country.py`. Paper scoring is `paper_b/score_cohort.py`.
- `paper_a/` and `paper_b/` read frozen outputs and, when the licensed files are present, rebuild the human side. Without those files a CPU checkout can check frozen artifacts only. That limit is [docs/tutorial-paper-replication.md](docs/tutorial-paper-replication.md). It is not a full replication.
- `synthetic_generation/sca2_datagen_core/` is the stdlib construction core (`pole`, `probabilities`, `run_cpu_workflow`) inside the existing `sca2-datagen` distribution (`synthetic_generation/pyproject.toml`, setuptools include `sca2_datagen*`). It is that distribution's lightweight sibling, not a separately distributed project, a plugin engine, or a new framework. The heavy generator remains `synthetic_generation/sca2_datagen/`. Finite scores in `sign_choice` call `pole` with `nonnegative_is_A`.
- The walkthrough module is `sca2_datagen_core.tutorial_harbor`, run from `synthetic_generation/` (or from an installed `sca2-datagen` wheel, which imports the core without importing the generator). See [docs/tutorial-harbor.md](docs/tutorial-harbor.md). A green run is a construction check on invented inputs. It is not evidence about people, and it does not recompute the paper headline.

## Replicate

Paper A, no licensed data. The committed scores cover 16 countries, 27 items and 8 model arms (3,424 scored cells):

```bash
env -u PYTHONPATH .venv/bin/python paper_a/22_paper_a_surface.py
```

Without the GPS country file the script says the extract is absent and does not recompute the adapter-GPS headline. With `data/GPS/GPS_dataset_country_level/country_gps.dta` in place (see DATA.md) it prints 0.744. The public bank ships sign labels only; see PUBLIC_REDACTIONS.md. The hash check of the committed score files is in [paper_a/replication/README.md](paper_a/replication/README.md).

Paper A, with licensed data. Place the files as DATA.md says, then run the same script. It rebuilds the 42-country human map. `paper_a/reproduce_tables.py` reprints the committed tables.

Paper B, no licensed data. The locked numbers are in `paper_b/results/NUMBERS_TABLE.csv`. Rebuild and check:

```bash
env -u PYTHONPATH .venv/bin/python -m pytest paper_b/tests/test_build_numbers_table.py -q
```

Paper B, with licensed data. Place the files as DATA.md says, then:

```bash
HF_TOKEN= env -u PYTHONPATH .venv/bin/python -m pytest paper_b -q
```

A test that needs a licensed file skips when the file is absent, and runs when it is present.

An agent can follow [REPLICATE_WITH_AN_AGENT.md](REPLICATE_WITH_AN_AGENT.md).

## Repository layout

| Path | Role |
|---|---|
| `sca2/` | Protocol CLI and frozen protocol files |
| `synthetic_generation/` | Synthetic-bank code. The shipped bank is `outputs/gps_sign_relabel_all/` |
| `paper_a/` | Paper A scripts, committed outputs, and the replication guide |
| `paper_a/outputs/paper_a/` | Doubled directory name. Left as-is: those paths are pinned in hashes |
| `paper_b/` | Paper B code, tests, and locked results. No manuscript yet |
| `manuscripts/paper_a/` | Paper A PDF as posted to arXiv (LaTeX source on arXiv) |
| `manuscripts/talks/presentation_v2.pdf` | Talk slides |
| `data/` | Build scripts and manifests only. No licensed rows |

## Contributing

Confusing instructions, a reproducible bug, a clearer example? You—or your coding agent—are welcome to help. Start with [CONTRIBUTING.md](CONTRIBUTING.md). Agent-assisted fixes are welcome; the person submitting them reviews and owns the change.

For agent setup, see the [researcher guide](docs/README.md) and the small [SCA2 skill](skills/sca2-research/SKILL.md). Optional code indexing is helpful, not required.

## License

Code is MIT. See [LICENSE](LICENSE). Survey wording in our prompts, GPS signs and Llama outputs stay under their
owners' terms; see [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md). To cite Paper A, use [CITATION.cff](CITATION.cff).
