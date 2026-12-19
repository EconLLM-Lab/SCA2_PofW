# Researcher guide

Choose a purpose before choosing a command. SCA2 has a paper protocol CLI and a separate reusable construction core; it is not a generic end-to-end training platform.

[![SCA2 code and usage map](assets/researcher-map.svg)](index.html)

## Start here

- **Learn the mechanics:** [run the fictional harbor example](tutorial-harbor.md). CPU only; invented inputs; no model is trained or queried.
- **Check the paper:** [follow the bounded paper-check walkthrough](tutorial-paper-replication.md). A Git clone is recommended for development. The repaired source archive’s measured CPU checks did not require Git metadata.
- **Design a new study:** reuse construction functions only after defining constructs, permissions and validation. Training/scoring are separate implementation work, not a file swap.

## Read the visual guide

`docs/index.html` is a self-contained static guide. Download the repository and open it in a browser for the visual map, runnable CPU commands, CLI reference, agent prompt and evidence boundaries. No server, build, dependency installation or network connection is needed to READ the guide. Running its software commands has separate prerequisites.

Open `docs/index.html` locally. A hosted copy of this guide is not published. GitHub renders this Markdown and its SVG; it does not embed the interactive HTML. Relative links need the repository layout, with the root Markdown files beside `docs/`. Deeper links inside the bundled Paper A notes resolve only in the full checkout.

## Know the boundaries

- `python -m sca2 train` and `eval` write plans. `--execute` refuses.
- `sca2_datagen_core.tutorial_harbor` is a separate module, run from `synthetic_generation/` or the installed datagen distribution.
- Root `uv sync --locked` creates the CPU environment; it does not install the sibling core package.
- Frozen-file checks verify identity, not scientific replication. The repaired source archive ships with no `.git` and no `.venv`. What a later locked install showed, including skips, is in [verification.md](verification.md). That measurement is not licensed-data replication and it did not train a model. The bundled `paper_a/replication/README.md` still shows `uv sync` without `--locked`; that file was not rewritten. The CPU recipe here is `uv sync --locked`.
- Example `--check` verifies labels/construction markers, not every probability or sensitivity field.
- [DATA.md](../DATA.md) and [PUBLIC_REDACTIONS.md](../PUBLIC_REDACTIONS.md) explain prerequisites and omissions.

## Work with a coding agent

A Git clone is the recommended development checkout. It is not a prerequisite for the CPU checks measured on the repaired source archive. Ask your assistant to read the [curated SCA2 skill](../skills/sca2-research/SKILL.md), README.md and DATA.md. If your client supports repository skills, use its documented setup; otherwise explicitly asking it to read the file is enough. No automatic installation is implied.

Optional [codebase-memory-mcp](https://github.com/DeusData/codebase-memory-mcp) can help trace definitions and callers. Follow upstream client-specific setup after approval, index only public source, verify exclusions, and refresh after edits. A local index does not make a hosted model local. The visual guide explains the privacy boundary.

```text
Read README.md, DATA.md, docs/tutorial-harbor.md and docs/verification.md.
A Git clone is recommended for development. It is not a prerequisite for the CPU checks on the repaired source archive. Use uv sync --locked and the unchanged lock. The archive ships without .venv.
Run the fictional example twice; compare outputs and test a corrupted label.
Save commands, exit codes, environment details and receipts.
Do not train, call model APIs, download weights, read licensed data or publish.
Stop before changing scientific assumptions.
Explain what passed, what failed, and what remains untested. Do not call the result a full scientific replication.
```

See the full [agent-assisted guide](../REPLICATE_WITH_AN_AGENT.md).

## Contributions welcome

Spotted a confusing step or have a small fix? You—or your agent—are welcome to contribute. A useful bug report or clearer example is a great start. Review what your agent sends and see [CONTRIBUTING.md](../CONTRIBUTING.md) for the practical bits.
