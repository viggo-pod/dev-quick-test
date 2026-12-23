# Project Format

Schema 2 是唯一托管版本。CLI checker 是可执行语法权威。

## Registry

`QUICK-TESTS.md` 包含：

```markdown
# Quick Test Registry

<!-- dev-quick-test:registry schema=2 -->

## Unit: `example`

- State: `active`
- Phase: `development`
- Result: `pending`
- Current report: `QUICK-TEST-example.md`
- Source unit: `none`
- Authoritative inputs: `["path:requirements.md"]`
- Input revision: `sha256:<digest>`
- Implementation scope: `["path:src/example", "path:tests/example"]`
- Dependencies: `[]`
- Blocker type: `none`
- Blockers: `none`
- Resume condition: `none`
- Disposition: `none`
- Frozen revision: `none`
- Final evidence: `none`
```

数组字段使用 JSON 字符串数组；`Authoritative inputs` 与 `Implementation scope` 必须为非空数组（`Authoritative inputs` 除 `path:<relative>` 外还允许 `external:<id>@<version>`）。路径相对于项目，不能指向项目根目录或使用父目录遍历。`Source unit` 为 `none` 或一个已完成单元。依赖必须存在，并在进入开发前完成。

## Unit Report

`QUICK-TEST-<unit>.md` 包含一个 Task 表、一个 Weak Check 表和一个 Report 字段区块：

```markdown
# Quick Test: example

<!-- dev-quick-test:unit unit=example schema=2 -->

## Tasks

| ID | Task | Development check | Status | Evidence | Disposition |
| --- | --- | --- | --- | --- | --- |
| T001 | Implement the endpoint | Syntax check | pending | none | none |

## Weak Checks

| ID | Kind | Scenario | Command | Expected | Status | Evidence |
| --- | --- | --- | --- | --- | --- | --- |
| W001 | semantic | Requirement mapping | source inspection | Inputs, outputs, and errors match | pending | none |
| W002 | typecheck | Changed scope | npm run typecheck | Exit code 0 | pending | none |
| W003 | mock | Normal input | npm run mock:test | Expected response | pending | none |

## Report

- Successful results: `none`
- Failed results: `none`
- Coverage gaps: `none`
- Next repair plan: `none`
- User action: `none`
```

Task 状态为 `pending`、`in_progress`、`blocked`、`resolved` 或 `ignored`。`resolved` 必须提供证据；`ignored` 必须提供 `source=<source>; reason=<reason>; evidence=<evidence>`。

Weak Check 类型为 `semantic`、`typecheck` 或 `mock`。状态为 `pending`、`pass`、`fail`、`blocked` 或 `not_available`；只有 typecheck 可以使用 `not_available`。每个终态检查都必须提供证据。

完成单元要求所有弱验证进入终态、存在最终证据，并填写报告（`Successful results` 与 `User action` 不能为 `none`）。任何失败、阻塞或不可用的弱验证，或 `Result` 为 `partial`/`blocked` 时，都要求填写 `Failed results`、`Coverage gaps` 和 `Next repair plan`。`implemented` 要求所有任务为 `resolved` 或 `ignored`；`partial` 和 `blocked` 保留未完成任务状态。

## Managed Rules

项目 `AGENTS.md` 必须包含且仅包含一个以下区块：

```text
<!-- dev-quick-test:rules:start schema=2 -->
<!-- dev-quick-test:rules:end -->
```

项目特定规则保留在区块外。`dev-review-loop` 和 `dev-mvp-spec` 托管 marker 属于框架冲突。
