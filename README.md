<div align="center">

# ⚡ dev-quick-test

Schema 2 single-round development workflow (plan, implement, weak validation, report) for AI coding agents.

[![License: MIT](https://img.shields.io/badge/license-MIT-yellow.svg)](LICENSE)
[![CI](https://github.com/viggo-pod/dev-quick-test/actions/workflows/ci.yml/badge.svg)](https://github.com/viggo-pod/dev-quick-test/actions/workflows/ci.yml)
[![Skills](https://skills.sh/b/viggo-pod/dev-quick-test)](https://www.skills.sh/viggo-pod/dev-quick-test/dev-quick-test)
[![Python 3](https://img.shields.io/badge/python-3.9%2B-blue.svg)](skills/dev-quick-test/scripts/dev-quick-test)

**[English](README.md) · [简体中文](README-zh.md)**

</div>

`dev-quick-test` implements a schema 2 single-pass workflow: plan, develop, run semantic checks / Mock API weak validation, and produce a unit report. Weak-validation failures are recorded directly in the final report rather than repaired inside the same unit.

## Highlights

- **Single-round quick validation**: Uses `QUICK-TESTS.md` as the registry and `QUICK-TEST-<unit>.md` for per-unit reports.
- **Clear isolation**: Mutually exclusive with `dev-mvp-spec` and `dev-review-loop` for the same project; `--check` validates structure, summaries, and state without executing implementation tests.
- **Deterministic CLI**: Initialize, list, check, inspect, pause, resume, archive, and diagnose schema 2 projects via `skills/dev-quick-test/scripts/dev-quick-test` (`--start` and `--run` are session-only modes).

## Requirements

- Python 3.9+
- An agent runtime supporting `SKILL.md` directories (Antigravity CLI, Codex, Claude Code, Gemini CLI)

## Installation

```bash
# Via skills CLI
npx skills add viggo-pod/dev-quick-test

# Or copy manually
cp -r skills/dev-quick-test ~/.agents/skills/
```

## Usage

```text
$dev-quick-test --list-projects
$dev-quick-test --init /absolute/path/to/project
$dev-quick-test --start /absolute/path/to/project --unit <unit>
$dev-quick-test --check [path]
$dev-quick-test --status [path]
```

See `skills/dev-quick-test/usage.md`, `skills/dev-quick-test/cli.md`, and `skills/dev-quick-test/references/project-format.md` for full details (`--start`/`--run` and omitted `[path]` are session-only; direct CLI requires an explicit project path except for `--list-projects` and pathless `--doctor`).

## Repository Structure

```text
dev-quick-test/
├── README.md
├── README-zh.md
├── LICENSE
├── .gitignore
├── skills/
│   └── dev-quick-test/
│       ├── SKILL.md
│       ├── README.md
│       ├── usage.md
│       ├── cli.md
│       ├── agents/
│       │   └── openai.yaml
│       ├── docs/
│       ├── references/
│       └── scripts/
│           ├── dev-quick-test
│           ├── dev-quick-test.cmd
│           └── tests/
└── evals/
    ├── trigger-eval-set.json
    └── run_self_test.sh
```

## Quality Evidence

```bash
bash evals/run_self_test.sh
```

## License

[MIT](LICENSE)
