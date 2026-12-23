# Dev Quick Test

`dev-quick-test` 是 schema 2 单轮开发工作流：计划、开发、语义检测与 Mock API 弱验证、报告。弱验证失败会进入最终报告，不在同一单元中修复或迭代。

项目使用独立的 `QUICK-TESTS.md` 注册表和 `QUICK-TEST-<unit>.md` 单元报告，并通过确定性 CLI 执行初始化、结构检查、状态查询、暂停、恢复、归档、项目列表和诊断。

## Documents

- [`usage.md`](usage.md)：Agent 会话模式和生命周期。
- [`cli.md`](cli.md)：直接 CLI 参数、输出和退出码。
- [`references/project-format.md`](references/project-format.md)：schema 2 格式与不变量。
- [`docs/AGENTS-QUICK-TEST.md`](docs/AGENTS-QUICK-TEST.md)：部署到项目 `AGENTS.md` 的托管规则。

## Boundaries

- 不提供 `--migrate`。
- 不提供 `--handoff-*`，也不派发独立 reviewer 或 verifier。
- `--check` 只验证结构、摘要和状态，不执行实现测试。
- 与 `dev-review-loop`、`dev-mvp-spec` 互斥管理同一项目。

成功执行 `--init` 后，项目写入注册表 `state/dev-quick-test/projects.json`（优先读取 `DEV_QUICK_TEST_STATE_DIR` 或 `CODEX_HOME`，未设置时回退到 `skills/` 所在上级目录）。`--list-projects` 从任意目录读取该注册表，并以项目当前 marker 为准显示 `schema=2` 或 `schema=unavailable`。
