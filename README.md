# ai-task-state-capsule

A lightweight, local-first **task state capsule format** for long-running AI workflows.

> **Status:** early release (v0.2.0). File format + CLI + templates + packaging/verification scripts — not a hosted product, IDE plugin, or auto-sync service.

## 30-second Quick Start

Requires Python 3.10+.

```bash
pip install git+https://github.com/infinitus01/ai-task-state-capsule.git
task-capsule init my-project
task-capsule verify my-project
```

Expected verification result:

```text
PASS
Capsule verified: my-project
```

Then edit `my-project/TASK_STATUS_REPORT.md` and `my-project/DECISION_LOG.md` as the task evolves. The CLI creates the six-file capsule, assigns a state version, and fails closed if required files or manifest identity fields are missing or malformed.

**Why this exists (short essay):** [English](docs/WHY_TASK_STATE_CAPSULE.md) · [中文](docs/WHY_TASK_STATE_CAPSULE.zh.md)

## Positioning: the Gap Between AI Endpoints

Most AI tools optimize models, IDEs, and agents. This project optimizes **what happens between them** — handoff, verification, evidence, and resume across sessions and tools.

That middle layer is the **AI Workflow Interlock Layer**. This repo implements one concrete format for it: the task state capsule.

**Conceptual core (read first):** [`docs/INTERLOCK_LAYER.md`](docs/INTERLOCK_LAYER.md) — endpoint interface format, Context / Control / Evidence, and how the two public examples prove domain vs process interlock.

## What this is

When a coding or research task spans multiple AI sessions, chat history becomes hard to diff, hand off, and recover. This project defines six files that capture **durable task state**:

| File | Purpose |
|------|---------|
| `TASK_STATUS_REPORT.md` | Progress, blockers, next actions, compressed summary |
| `DECISION_LOG.md` | Decisions, rationale, alternatives, status |
| `BRANCH_INFO.md` | Experiment / rollback / review branch lineage |
| `RESUME_INSTRUCTIONS.md` | Copy-paste prompt for the next AI session |
| `RECOVERY_CHECK.md` | Checklist when the AI drifts or a branch fails |
| `STATE_MANIFEST.json` | Machine-readable metadata |

Think: **checkpoint save for AI work** — versioned, auditable, tool-neutral.

## What this is not

Do not mistake this project for:

| Misread | Reality |
|---------|---------|
| Prompt manager / prompt library | Curated **task state**, not prompt collection |
| Chat exporter | Intentionally **not** a raw chat dump |
| Clipboard watcher | No background capture |
| Cloud sync platform | Local-first; ZIP/Git optional |
| VS Code / Chrome extension | File format + CLI only |
| Trading system / strategy platform | Can document research state; does not execute trades |
| Replacement for Git, issues, or design docs | Complements them for **session handoff** |

## Who it is for

- Developers using Codex, Claude Code, Grok, Cursor, or similar for **multi-day tasks**
- Research workflows with experiments, rejected options, and hard gates
- Teams that need **human or AI handoff** without re-explaining context
- Anyone who wants task state beside a code repo (`.capsule/` or sibling folder)

## Who it is not for

- One-shot Q&A
- Teams already fully covered by tickets + specs + CI with no AI handoff pain
- Real-time automation or intraday decision systems

## Examples

| Example | Interlock axis | Shows |
|---------|----------------|-------|
| [`examples/example-coding-task/`](examples/example-coding-task/) | (neutral) | Generic multi-day coding / planning capsule |
| [`examples/example-twse-research/`](examples/example-twse-research/) | **Domain boundary** | Research-state capsule: baseline null, virtual trade blocked, C-track audit-only |
| [`examples/handoff-pilot-hypothesis/`](examples/handoff-pilot-hypothesis/) | **Process boundary** | Sanitized handoff + sync build + rollback checkpoint; see `PILOT_EVIDENCE.md` |

```text
example-twse-research      → what the task must NOT become (research ≠ trade)
handoff-pilot-hypothesis   → how the task IS handed off (resume / verify / rollback)
```

TWSE pattern:

```text
research mode ≠ trade mode
baseline not accepted → do not enable simulation
next step = dry-run export / audit only
```

## CLI

```bash
task-capsule init my-project
task-capsule verify my-project
task-capsule --version
```

`init` refuses to overwrite a non-empty target directory. `verify` checks the six required files and the structure of [the manifest](schemas/STATE_MANIFEST.schema.json). It accepts historical version labels and extension fields. It requires a real UTC date and time with seconds and a final uppercase `Z`. Only `created_at` is parsed as a timestamp. File names must be unique by exact string comparison.

A directory PASS covers the six required paths and the manifest fields. Extra file names are declarations. The CLI checks the syntax of a supplied content digest. Use the ZIP verifier to recompute sealed content and compare the external records. Review the repository state, external effects and research conclusions separately.

Run the regression suite from the repository root with Python 3.10+.

```bash
python -m pip install ".[test]"
python -m pytest -q
```

The test extra enables JSON Schema date-time checks. The installed CLI uses only the Python standard library.

Resume in a new AI session:

1. Paste `RESUME_INSTRUCTIONS.md` into the new session
2. Attach the capsule files (or a sealed ZIP)
3. If the AI drifts, run `RECOVERY_CHECK.md`

## Packaging

```bash
python scripts/patch_release.py          # source + capsule + audit ZIPs
python scripts/generate_capsule_zip.py --source examples/example-twse-research
python scripts/verify_zips.py
python scripts/verify_capsule.py --check-git-tag   # capsule hash + tag consistency
```

Audit archives use **external sealing** (final SHA not stored inside the audit ZIP):

```text
dist/ai-task-state-capsule-work-audit-v....zip
dist/ai-task-state-capsule-work-audit-v....zip.sha256
dist/ai-task-state-capsule-work-audit-v....sealed.json   # external .sealed.json
```

## Version hash

Format: `vYYYYMMDD-HHMM-xxxx` — see [`docs/VERSION_HASH_RULES.md`](docs/VERSION_HASH_RULES.md).

## Branching and recovery

Lightweight branch names: `main`, `experiment/<name>`, `rollback/<hash>`, `review/<name>`.

See [`docs/BRANCH_AND_ROLLBACK.md`](docs/BRANCH_AND_ROLLBACK.md), [`docs/GIT_CAPSULE_ALIGNMENT.md`](docs/GIT_CAPSULE_ALIGNMENT.md) · [中文](docs/GIT_CAPSULE_ALIGNMENT.zh.md), and [`docs/AI_RESUME_PROTOCOL.md`](docs/AI_RESUME_PROTOCOL.md).

## Suggested GitHub repo metadata

**Name:** `ai-task-state-capsule`

**Description (short):**
```text
Local-first file format for versioning, handoff, and recovery of long-running AI task state.
```

**Topics:** `ai-workflow`, `developer-tools`, `markdown`, `handoff`, `context-management`

**Do not use in description:** "prompt manager", "clipboard", "cloud platform", "autopilot", "trading bot"

## Maturity

| Area | Status |
|------|--------|
| File format | usable v0.2 |
| CLI init / verify | yes |
| Templates + examples | yes |
| Packaging / verification scripts | yes |
| JSON Schema | yes |
| Editor integrations | not planned as core |
| Community adoption | early / personal-scale |

## Future extensions

- Capsule diff CLI
- Optional encryption for sensitive metadata
- Optional export adapters (never required for core use)

## License

MIT — see [`LICENSE`](LICENSE).

## Documentation

- [`docs/WHY_TASK_STATE_CAPSULE.md`](docs/WHY_TASK_STATE_CAPSULE.md) · [`docs/WHY_TASK_STATE_CAPSULE.zh.md`](docs/WHY_TASK_STATE_CAPSULE.zh.md) — motivation essay (EN / 中文)
- [`docs/INTERLOCK_LAYER.md`](docs/INTERLOCK_LAYER.md)
- [`docs/VERSION_HASH_RULES.md`](docs/VERSION_HASH_RULES.md)
- [`docs/BRANCH_AND_ROLLBACK.md`](docs/BRANCH_AND_ROLLBACK.md)
- [`docs/GIT_CAPSULE_ALIGNMENT.md`](docs/GIT_CAPSULE_ALIGNMENT.md) · [`docs/GIT_CAPSULE_ALIGNMENT.zh.md`](docs/GIT_CAPSULE_ALIGNMENT.zh.md) — Git + capsule dual rollback
- [`docs/HANDOFF_TEST_PROTOCOL.md`](docs/HANDOFF_TEST_PROTOCOL.md) · [`docs/HANDOFF_TEST_PROTOCOL.zh.md`](docs/HANDOFF_TEST_PROTOCOL.zh.md) — repeatable handoff tests
- [`docs/AI_RESUME_PROTOCOL.md`](docs/AI_RESUME_PROTOCOL.md)
- [`docs/CUSTOMIZATION_GUIDE.md`](docs/CUSTOMIZATION_GUIDE.md)
- [`RELEASE.md`](RELEASE.md)
