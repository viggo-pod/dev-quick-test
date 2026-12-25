---
name: dev-quick-test
description: Initialize, list, start, run, check, inspect, pause, resume, archive, or diagnose schema 2 quick-test projects governed by plan, development, weak validation, and report phases.
license: MIT
metadata:
  author: cycliclab
  category: workflow-orchestration
  tags: [QuickTest, Validation, Schema2, Orchestration]
---

# Dev Quick Test

Apply the nearest project `AGENTS.md` as the authority for schema 2 state, transitions, and evidence. This skill supplies the protocol and holds no second state store.

Read [project format](references/project-format.md) before initialization or repair. Use [usage](usage.md) for agent-session behavior and [CLI](cli.md) for deterministic command behavior.

## Modes

- With no mode flag, do not inspect or modify a project. Summarize the modes from `usage.md` and `cli.md`.
- `--list-projects` runs the skill CLI without resolving the current directory.
- `--init <path>` initializes an empty or schema 2 project. Refuse unmanaged quick-test files and projects managed by `dev-review-loop` or `dev-mvp-spec`.
- `--start [path] [--unit <unit>] [--input <file>]` is session-only. Perform semantic intake, create exactly one unit, then run it through report. Never overwrite an existing unit.
- `--run [path] [--unit <unit>]` is session-only. Reconcile and continue an eligible active unit. A blocked unit becomes active only after its recorded resume condition is demonstrably satisfied.
- `--check [path] [--unit <unit>]` runs structural checks only. An unfiltered check is the project gate; a unit filter is diagnostic.
- `--status [path] [--unit <unit>]` reports metadata, current digests, and every Task and Weak Check status count, including zero.
- `--pause [path] [--unit <unit>]` and `--resume [path] [--unit <unit>]` list eligible units when `--unit` is omitted. Pause only active units; resume only paused units.
- `--archive <path> --unit <unit>` archives only complete unit reports under `archive/` after a passing project check.
- `--doctor [path]` is read-only and reports package, documentation, compilation, tests, registry, project, and framework-boundary defects.

Resolve the CLI from this skill's own `scripts/dev-quick-test` path. `--start` and `--run` are never passed to the CLI. This skill does not support `--migrate` or `--handoff-*`.

## Start and Run

1. Resolve the project, read its rules and inputs, and run the global structural check.
2. In `plan`, record observable outcomes, scope, exclusions, dependencies, environment, normal/failure behavior, the exact typecheck command, and normal/boundary/failure Mock API scenarios. Ask only about missing decisions that materially change implementation.
3. In `development`, implement only the recorded scope and prepare the smallest mock harness or fixture using existing facilities, the standard library, or installed dependencies. Development checks must not directly or indirectly execute the planned typecheck or Mock API scenarios.
4. Before weak validation, record `Frozen revision` for the implementation scope and enter `semantic-and-mock-test`. From this point, do not edit implementation, tests, or configuration.
5. Record semantic mapping, typecheck, and Mock API results. A missing typecheck is `not_available`; an unsafe or impossible Mock is `blocked`. Never turn an unexecuted check into a pass.
6. Enter `report`, record successes, failures, coverage gaps, evidence, and a concrete repair plan. Weak-check failure does not prevent `State=complete`.

If development is incomplete, report `partial` or `blocked`. A later repair is a new unit whose `Source unit` names the completed report; never reopen or overwrite the original unit.

## State Discipline

- The main session is the sole writer of `QUICK-TESTS.md` and `QUICK-TEST-<unit>.md`.
- Treat persisted files and current digests as authoritative.
- `complete` means the one-pass workflow reached report; it does not mean every weak check passed.
- `ignored` requires an explicit user or project-rule source.
- Do not create Checklist, round, migration, or handoff artifacts.
