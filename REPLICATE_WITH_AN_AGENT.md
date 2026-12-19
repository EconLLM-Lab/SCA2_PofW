# Replicate with an AI agent

## A lightweight starting setup

You do not need an MCP server or a particular coding assistant. A Git clone is the recommended development checkout. It is not a prerequisite for the CPU checks measured on the repaired source archive. Have the assistant read the [curated SCA2 skill](skills/sca2-research/SKILL.md), README.md and DATA.md. Use your client's documented repository-skill mechanism if it supports one; otherwise explicitly ask it to read the skill file. Some clients load repository skills only from a fixed directory (Hermes Agent, for example, loads `./.hermes/skills` or `./.agents/skills` after you trust the project), so follow that client's instructions if you want automatic loading. The repository does not install the skill for you; it keeps one copy at `skills/sca2-research/SKILL.md`.

The [visual researcher guide](docs/index.html#agent) explains optional codebase-memory-mcp indexing and its privacy boundary. Keep private inputs and credentials outside the indexed checkout; a local index does not make a hosted assistant local.

Start with the fictional CPU example. The fuller recipe below includes licensed-data steps: it is not permission to proceed to those steps without the researcher's approval. Small agent-assisted improvements are welcome; see [CONTRIBUTING.md](CONTRIBUTING.md).

## Fuller paper-check recipe

Copy the prompt below into a coding agent that can run a terminal. The agent prepares everything it is allowed to. You do the parts that need your identity: registering with the survey archives, accepting their terms, and logging in to Hugging Face. No agent should accept a licence or type a password for you.

What you can check today without a GPU, and without licensed data: Paper B's locked numbers table, and that Paper A's surface script reports the GPS extract absent. The adapter-GPS headline 0.744 needs the GPS country file (DATA.md). Re-scoring or retraining adapters needs a GPU and the model weights. Paper B's manuscript is not in this release. It will be added with its preprint.

---

```text
You are setting up the SCA2_PofW public repository (EconLLM Lab) so that I can run its frozen-file and CPU checks. This is not a full scientific replication: it checks committed artifact identities and runs the fictional construction example. Work step by step. Report what you ran and what it printed, and never invent output. Stop and ask me whenever a step needs my account, a licence acceptance or a password. Do not accept terms, solve CAPTCHAs or enter credentials yourself.

1. Prefer a Git clone and enter it. A clone is the recommended development checkout. It is not a prerequisite for the CPU checks on the repaired source archive, which has no .git and no .venv. Create the environment with `uv sync --locked` before those checks. What that install showed, and what an older symlink run showed, is in docs/verification.md. This is not licensed-data replication and it does not train a model. Read README.md, DATA.md and paper_a/replication/README.md before doing anything else. The Paper A note still shows `uv sync` without `--locked`; that file was not rewritten. Use `uv sync --locked` as this prompt does.

2. Environment: use uv (https://docs.astral.sh/uv/) and no global pip installs. From the repository root run `uv sync --locked`. It builds `.venv` from the unchanged `pyproject.toml` and `uv.lock` (Python 3.14). Do not use `--extra gpu` unless you are on a GPU machine. Run Python as `env -u PYTHONPATH .venv/bin/python`.

3. Data: DATA.md lists every third-party file, its official download page and the exact path where the code expects it. For each source:
   a. Open its download page and show me the page.
   b. Wait while I register, accept the terms and start the download myself.
   c. Once I confirm that the file is in my Downloads folder, move it to the path in DATA.md and print its size and sha256.
   The GPS country-level file alone is enough to rebuild Paper A's human side of the headline. Add WVS Wave 7 for the 42-country human map and for Paper B tests that read respondents. Never upload, commit or paste the contents of these files anywhere.

4. Our artifacts: read the adapter access note in DATA.md before any download. The pinned commit named there is 03c43dfd27c9535283feb78ffa727da3bfa1b966. Ask me before any Hugging Face login, and do not type credentials. The note records an anonymous metadata check only. It does not say that accepting a gate succeeds. The table check below does not need the weights.

5. Check Paper A's frozen surface without licensed data:
   env -u PYTHONPATH .venv/bin/python paper_a/22_paper_a_surface.py
   Confirm the script says the GPS extract is absent and does not recompute the adapter-GPS headline.
   The headline 0.744 is checked only after country_gps.dta is in place (DATA.md).
   Then follow paper_a/replication/README.md and check the committed artifacts against paper_a/replication/HASHES.md.

6. Check Paper B's locked numbers table without licensed data:
   env -u PYTHONPATH .venv/bin/python -m pytest paper_b/tests/test_build_numbers_table.py -q
   The locked table is paper_b/results/NUMBERS_TABLE.csv.
   With the licensed files from step 3 in place, run:
   HF_TOKEN= env -u PYTHONPATH .venv/bin/python -m pytest paper_b -q
   Tests that need a licensed file skip when it is absent.

7. Finish with a table with one row per step: the command, its exit code, the key printed number and whether it matched. List anything that needed my action and anything that failed, with the error message.
```

---

If a step fails, the agent should report the exact error rather than work around it. A workaround can quietly change what is being replicated.
