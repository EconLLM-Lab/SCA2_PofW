# Verification record

This page is the measurement record for the repaired source archive. It is not a methods section, and it is not a full scientific replication. Counts below are CPU test results. They are not paper estimates.

The git checkout you are reading is the place these notes live. The runs below were on the named archives, which ship with no `.git` and no `.venv`.

## Current: security-patched locks (2026-12-21)

The repository locks have a minimal security refresh, separate from the historical H7 archive below:

| Project | Package changes |
|---|---|
| Root analysis environment | `filelock` 4.2.4 → 4.3.0 |
| Independent generator environment | `filelock` 4.2.1 → 4.3.0; `litellm` 1.100.4 → 1.101.3 |

Only those package versions changed. The numerical stack, Python requirements and frozen scientific files did not. Security floors are recorded in the project metadata and generator requirements; the seven-day package cooldown is retained. LiteLLM 1.101.0 was not used: a separate advisory affects that release.

Fresh uv-managed Python 3.14 environments built from the final locks passed the root suite (634 passed, 49 skipped) and the generator suite (85 passed, 3 expected failures). The numbers table rebuilt byte-for-byte. `uv audit --frozen` reported zero vulnerabilities and zero adverse statuses for both projects on macOS and Linux, with all configured extras and groups included in the audit; GPU extras were not installed or exercised. No advisory ignores or dismissals were used.

The baseline GitHub report contained 61 open findings: 30 filelock findings in each lock and one generator LiteLLM finding. These are repository dependency checks, not scientific replication or proof that no undisclosed vulnerability exists. The H7 archive identity and its older installation record below remain historical and unchanged.

## Earlier: locked install of the H7 archive

| | |
|---|---|
| Archive | `SCA2-source-h7.zip` |
| Bytes | 28,250,315 |
| sha256 | `a7b86cdd71ab57e17c542814a3b56ecddd7bc20e00eb735bcadd2115345040fe` |
| When | 2026-12-19. Installed that afternoon. An independent re-run of the same environment finished 2026-12-19T22:33:45Z. |

The install command, from the extracted archive, was `uv sync --locked --offline`. It created a new virtual environment. That directory was not a symlink to an environment built elsewhere. The interpreter was uv-managed CPython 3.14.9. Wheels came from a warm uv cache, so this was not a cold-network install. `uv.lock` was unchanged (`d7c2d19169f2792ee5f93f0fa4afe35eabde32798a96e4e09b0e12bddc6bf75f`).

| Check | Result |
|---|---|
| Root suite | 634 passed, 49 skipped |
| Generator suite, from `synthetic_generation/` | 85 passed, 3 xfailed |
| Paper B numbers table | rebuilt file matched the frozen table byte for byte (`71ee7c8c68eb856bf7215165dd836aef7cc3f67993a6523790cee4b22ce186a4`) |
| Harbor fixture | a second run matched the first byte for byte; a tampered label was rejected |

The independent re-run reported the same two suite lines (root suite 634 passed, 49 skipped in 64.95s; generator suite 85 passed, 3 xfailed) and the same numbers-table match, repeat, and tamper result. It did not repeat the install.

The 49 skips are absent inputs: licensed WVS and GPS-derived files, bank outputs not on that machine, and private development history. They are not failures. Nothing in this install trained a model, scored adapters, read licensed microdata, or used a GPU.

## Earlier: H6, before that install

| | |
|---|---|
| Archive | `SCA2-source-h4.zip` |
| Bytes | 28,247,827 |
| sha256 | `4b532e1613029a9edae1445303c857f28fa5402759fa6784f5c378e262d1b27d` |
| When | 2026-12-19, 13:02–13:09 MST |

As shipped, with no `.venv`, the root suite was 4 failed, 630 passed, 49 skipped (60.88s). All four failures looked for `.venv/bin/python`. A temporary symlink to an environment built elsewhere, still with no `.git`, then gave 634 passed, 49 skipped (64.16s). The generator suite on that archive was 85 passed, 3 xfailed. The symlink was removed. That link was not a `uv sync` bootstrap. It is not the install in the section above.

H7 is H4 plus later documentation. The pins were the same. The H6 symlink result is history. It is not a description of the locked install.

## Older rehearsal

A still earlier rehearsal, kept so it is not mixed up with the rows above: a Git checkout reported 614 passed and 49 skipped, and a source ZIP reported 2 failed, 29 errors, 586 passed and 46 skipped. Those counts are not the H4 archive and not the H7 archive.

## What this does not show

Not a full scientific replication. Not a cold-cache or clean-network install. Not a container, and not a cross-platform test. The CPU setup recipe in this repository is `uv sync --locked`.
