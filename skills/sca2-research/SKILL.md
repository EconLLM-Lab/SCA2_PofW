---
name: sca2-research
description: Use SCA2 for CPU checks and small contributions.
version: 0.1.0
author: Augusto Gonzalez-Bonorino (Bonorinoa), Hermes Agent
license: MIT
platforms: [linux, macos]
metadata:
  hermes:
    tags: [research, reproducibility, sca2]
    related_skills: []
---

# Work with SCA2

A short workflow for a coding agent using the public SCA2 source. It needs file-reading and approved terminal tools, not a particular model or MCP server. Read it explicitly at session start if your client does not load repository skills. Its shell recipes are documented for macOS/Linux; other shells need an explicit adaptation, not a claim of tested compatibility.

## When to use

Use for the fictional CPU example, bounded paper-artifact checks, source navigation, small fixes and documentation contributions. Do not use it as approval to train models, score adapters, read licensed survey data or publish changes.

## Prerequisites

- A fresh, isolated public checkout. A Git clone is recommended for development. It is not a prerequisite for the CPU checks on the repaired source archive. That archive has no `.git` and no `.venv` until you run `uv sync --locked`. The measured install is in [docs/verification.md](../../docs/verification.md). It is not licensed-data replication and it did not train a model.
- A client able to read files and run terminal commands after approval. This repository does not install or configure your client.
- The documented Python/uv environment for execution. No model API key is needed for the fictional CPU example.

## Procedure

1. **Agree on the task.** Choose learning, checking or contributing. State which commands and writes are allowed; default to CPU-only, no model calls, no publication. Ask before expanding scope.
2. **Read the source instructions.** From the repository root, read [README](../../README.md), [DATA](../../DATA.md), [the researcher guide](../../docs/README.md) and the relevant walkthrough. Record the revision and whether the working tree is dirty; do not print environment variables or credentials.
3. **Choose the right entry point.** `python -m sca2` is the paper protocol CLI. Its `train` and `eval` commands write plans and refuse `--execute`. The reusable core lives in the existing `sca2-datagen` distribution. Root installation does not install that sibling package: follow the [harbor walkthrough](../../docs/tutorial-harbor.md), including its working directory and absolute interpreter setup.
4. **Execute the bounded recipe.** Use the unchanged lock and project interpreter; do not install globally or add GPU extras. Unset inherited PYTHONPATH, blank HF_TOKEN and disable bytecode/cache writes for the documented tests. Write run outputs outside frozen input directories. Keep credentials and licensed/private files out of tool/model context.
5. **Check the result, not only the exit.** For harbor, inspect the invented-input markers and counts, repeat the run and compare outputs, then corrupt a COPY of a label and require rejection. Its `--check` does not recompute probability or sensitivity blocks. For paper checks, follow the [paper walkthrough](../../docs/tutorial-paper-replication.md); matching committed artifacts is not regenerating model scores or a full scientific replication.
6. **Make changes small.** Trace definitions and callers before editing. Add a focused regression test where appropriate. Never change frozen scientific values, pins or claims to clear a failure. Follow [CONTRIBUTING](../../CONTRIBUTING.md). Ask before dependencies, model execution, client configuration changes, commits, pushes or PR submission.
7. **Return evidence.** List changed paths, exact commands/working directories, exit codes, output locations, failures, skips and unrun checks. Identify what the evidence establishes and what it does not. Do not claim work that did not run.

## Optional code navigation

[codebase-memory-mcp](https://github.com/DeusData/codebase-memory-mcp) can help find symbols and callers. Use the upstream client-specific setup only after approval; the installer may modify client configuration. Index only a public source-only checkout, verify exclusions before indexing, and keep secrets, private/hidden state, licensed data, local outputs, environments and caches out of the index. Refresh after edits and verify graph results against current files. Indexing locally does not make a hosted model local: retrieved snippets may be sent to that model. The plain-file workflow above remains sufficient.

## Pitfalls

- Do not infer that a plan means a model ran, or that a receipt means a population was validated.
- Do not silently skip Git-dependent tests, fabricate HEAD/history or widen tolerances to make a run look successful.
- Do not read licensed inputs merely to eliminate skips. Ask the researcher to authorize an appropriate local data route.
- Do not treat this skill as permission to install tools, accept third-party terms, spend compute or publish.

## Verification

A useful handoff names the source revision and modified paths, preserves real command/exit evidence, separates passes/skips/failures and identifies missing prerequisites. Changes to scientific interpretation remain the researcher's decision; an agent can propose them, not silently adopt them.
