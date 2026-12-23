<div align="center">

# ⚡ dev-quick-test

面向 AI Coding Agent 的 Schema 2 单轮快速开发验证工作流（计划 -> 开发 -> 弱验证 -> 报告）。

[![License: MIT](https://img.shields.io/badge/license-MIT-yellow.svg)](LICENSE)
[![CI](https://github.com/viggo-pod/dev-quick-test/actions/workflows/ci.yml/badge.svg)](https://github.com/viggo-pod/dev-quick-test/actions/workflows/ci.yml)
[![Skills](https://skills.sh/b/viggo-pod/dev-quick-test)](https://www.skills.sh/viggo-pod/dev-quick-test/dev-quick-test)
[![Python 3](https://img.shields.io/badge/python-3.9%2B-blue.svg)](skills/dev-quick-test/scripts/dev-quick-test)

**[English](README.md) · [简体中文](README-zh.md)**

</div>

`dev-quick-test` 是 schema 2 单轮开发验证工作流：按计划、开发、语义检测与 Mock API 弱验证、报告四个阶段执行。弱验证失败会直接记录到最终报告，不在同一单元内反复修复或迭代。

## 核心亮点

- **单轮快速验证**：以 `QUICK-TESTS.md` 作为项目注册表，以 `QUICK-TEST-<unit>.md` 记录单元报告。
- **边界清晰**：与 `dev-review-loop`、`dev-mvp-spec` 互斥管理同一项目；`--check` 只校验结构、摘要与状态，不直接运行实现测试。
- **确定性 CLI**：通过 `skills/dev-quick-test/scripts/dev-quick-test` 执行初始化、列表、检查、状态、暂停、恢复、归档与诊断（`--start` 与 `--run` 仅用于会话编排模式）。

## 环境要求

- Python 3.9+
- 支持 `SKILL.md` 的 Agent 运行时（Antigravity CLI、Codex、Claude Code、Gemini CLI）

## 安装方式

```bash
# 通过 skills CLI 安装
npx skills add viggo-pod/dev-quick-test

# 或手动复制
cp -r skills/dev-quick-test ~/.agents/skills/
```

## 使用方法

```text
$dev-quick-test --list-projects
$dev-quick-test --init /absolute/path/to/project
$dev-quick-test --start /absolute/path/to/project --unit <unit>
$dev-quick-test --check [path]
$dev-quick-test --status [path]
```

完整说明请参阅 `skills/dev-quick-test/usage.md`、`skills/dev-quick-test/cli.md` 与 `skills/dev-quick-test/references/project-format.md`（其中 `--start`/`--run` 与省略 `[path]` 为会话专用；直接调用 CLI 除 `--list-projects` 与无路径 `--doctor` 外均须传显式路径）。

## 仓库结构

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

## 质量验证

```bash
bash evals/run_self_test.sh
```

## 开源协议

[MIT](LICENSE)
