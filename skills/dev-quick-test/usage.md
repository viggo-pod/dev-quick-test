# Dev Quick Test Usage

## Agent Session

```text
$dev-quick-test
$dev-quick-test --list-projects
$dev-quick-test --init /absolute/path/to/project
$dev-quick-test --start /absolute/path/to/project --unit <unit>
$dev-quick-test --start /absolute/path/to/project --unit <unit> --input /absolute/path/to/input.md
$dev-quick-test --run [path] [--unit <unit>]
$dev-quick-test --check [path] [--unit <unit>]
$dev-quick-test --status [path] [--unit <unit>]
$dev-quick-test --pause [path] [--unit <unit>]
$dev-quick-test --resume [path] [--unit <unit>]
$dev-quick-test --archive <path> --unit <unit>
$dev-quick-test --doctor [path]
```

空调用只显示帮助，不解析当前项目。除空调用、`--list-projects` 和无路径的 `--doctor` 外，会话可以从当前目录解析最近的 schema 2 项目；显式路径优先。

`--start` 和 `--run` 是会话专用模式。CLI 不创建计划、不执行开发、不运行弱验证。`--start` 一次只创建一个单元；已有 unit ID 会拒绝覆盖。

## Lifecycle

1. `plan`：记录目标、范围、排除项、依赖、环境、typecheck 命令和 Mock API 场景。
2. `development`：完成实现并准备 mock harness；允许自修正开发检查，但不能预跑计划中的弱验证。
3. `semantic-and-mock-test`：冻结实现摘要后运行语义检测、typecheck 和模拟数据 API 调测，不再修改实现。
4. `report`：记录成功、失败、缺口、证据和下一步修复计划。

弱验证失败仍完成本单元。`complete` 只表示报告已经形成；后续修复必须创建新单元，并通过 `Source unit` 指向原单元。

## Selection

- `--run` 省略 `--unit` 时列出 active 单元并等待选择。
- `--pause` 省略 `--unit` 时列出 active 单元。
- `--resume` 省略 `--unit` 时列出 paused 单元。
- `--archive` 仅接受 complete 单元，并将报告移动到项目 `archive/`。
- blocked 单元仅在恢复条件已经有证据满足时，才可由显式 `--run --unit` 重新激活。

## Input Safety

`--input` 只将源文件登记为权威输入，不替换源文件。生成的单元文件已经存在时停止，不覆盖旧报告。刷新托管规则前在 `.dev-quick-test/backups/` 保存 `.old.md`；备份内容冲突时停止。
