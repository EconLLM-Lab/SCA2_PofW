# Contributing to SCA2

Found a confusing step, a reproducible bug, or a small improvement? We'd love to hear about it. You—or your coding agent—can help with clearer examples, portability fixes, tests and documentation. You do not need to train a model or reproduce the whole paper to make a useful contribution.

## Start small

- Open an issue describing what you tried, what you expected and what happened.
- For a fix, keep the pull request focused on one problem. Explain the change and how you checked it.
- For a new feature, scientific assumption, label rule or interpretation, discuss the proposal before building it.

Issues and pull requests belong in the [public repository](https://github.com/EconLLM-Lab/SCA2_PofW). Do not send private lab history or licensed data as an example.

## Working with an agent

Agent-assisted contributions are welcome. Ask your agent to read the [curated SCA2 skill](skills/sca2-research/SKILL.md) and the [researcher guide](docs/README.md) first. The person submitting the contribution reviews and takes responsibility for the patch, its explanation and its tests. Briefly say if an agent helped and which checks you actually ran; you do not need to share prompts, hidden reasoning or private chat logs.

Give agents a public, source-only checkout. Do not let an agent publish, open a pull request or change your client configuration without your approval. Do not run paid model calls, training or large downloads just to prepare a contribution.

## Check only what your change needs

For a root CPU-code change, use the locked environment and focused tests. The root suite is:

```bash
uv sync --locked
HF_TOKEN= PYTHONDONTWRITEBYTECODE=1 env -u PYTHONPATH \
  .venv/bin/python -m pytest -q -rs -p no:cacheprovider
```

The generator is a separate sub-project. From the repository root, after the same environment setup:

```bash
PYTHON="$PWD/.venv/bin/python"
cd synthetic_generation
HF_TOKEN= PYTHONDONTWRITEBYTECODE=1 env -u PYTHONPATH \
  "$PYTHON" -m pytest tests -q -rs -p no:cacheprovider
```

These shell snippets target macOS/Linux. Report your operating system and Python version for portability issues. A Git clone is the recommended development checkout. It is not a prerequisite for the CPU checks on the repaired source archive. That archive ships with no `.git` and no `.venv`; create the environment with `uv sync --locked` before the suite. Some checks skip when their local inputs or private history are absent. Report skips and expected failures separately from passes. The measured install is in [docs/verification.md](docs/verification.md). It is not licensed-data replication and it did not train a model.

For documentation-only changes, verify links and the rendered page instead of running model work. The standard-library checker in this repository covers local Markdown and HTML links, anchors and skill frontmatter:

```bash
python3 docs/validate_docs.py
```

It exits 0 when clean and lists each broken target otherwise; external URLs are counted, not fetched. For `docs/index.html`, also check a narrow viewport and keyboard navigation. Never invent test output or describe frozen-file identity checks as a full scientific replication.

## Keep scientific and data boundaries intact

- Do not edit frozen results, number tables, claim locks, protocol pins, historical hash records or manuscript claims to make a test pass. Describe the discrepancy in an issue.
- Use small invented fixtures for examples and bug reports, clearly labelled as invented. Do not add respondent rows, GPS magnitudes, model–human joins, survey downloads or private outputs.
- Never include secrets, `.env` files, local databases/indexes, virtual environments or caches. Check your diff before sharing it.
- Preserve exact compatibility contracts unless a change has been discussed. A small failing regression test is particularly useful.
- Code is MIT; third-party survey wording, GPS-derived material and model outputs retain their own terms. See [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

## A useful issue or PR includes

1. The problem and the smallest steps to reproduce it.
2. The source revision, operating system and Python version, where relevant.
3. Expected versus actual behavior, with private paths and credentials removed.
4. The change and checks you ran, including failed, skipped and unrun checks.
5. Any new dependency or effect on public interfaces, scientific assumptions or data handling.

Small, well-explained contributions are easier to review than sweeping rewrites. If you got stuck following the guide, that is useful feedback too.
