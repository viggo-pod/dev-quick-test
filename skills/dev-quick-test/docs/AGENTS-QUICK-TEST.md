# Dev Quick Test

## Authority

`QUICK-TESTS.md` 负责单元路由与版本。`QUICK-TEST-<unit>.md` 负责开发任务、弱验证、证据和最终报告。主会话是这些文件的唯一写入者。

## State

单元状态为 `pending`、`active`、`paused`、`blocked` 或 `complete`。阶段为 `plan`、`development`、`semantic-and-mock-test` 或 `report`。结果为 `pending`、`implemented`、`partial` 或 `blocked`。

正向流程为 `plan -> development -> semantic-and-mock-test -> report`。进入弱验证时冻结实现范围；从该时刻起，当前单元不得再修改实现、测试和配置。

`complete` 表示报告已经生成。弱验证可以是 `fail`、`blocked` 或 `not_available`；这些结果必须保留，并要求下一步修复计划。修复使用新单元，并通过 `Source unit` 关联原单元。

## Execution

计划必须记录可观察结果、范围、排除项、依赖、环境、精确的 typecheck 命令，以及正常、边界和失败 Mock API 场景。开发阶段准备最小 mock harness，不新增测试框架。开发检查不得直接或间接执行计划中的弱验证。

弱验证记录需求到实现的语义映射、计划中的 typecheck 和 Mock API 场景。不得调用真实外部服务、使用敏感数据或产生持久外部副作用。

## Conformance

marker、字段、表格、依赖、版本和阶段不变量必须通过 `dev-quick-test --check <project-root>`。结构合规不能替代已登记的弱验证。
