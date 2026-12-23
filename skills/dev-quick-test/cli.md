# Dev Quick Test CLI

## Commands

```bash
scripts/dev-quick-test --init /absolute/path/to/project
scripts/dev-quick-test --list-projects
scripts/dev-quick-test --check /absolute/path/to/project
scripts/dev-quick-test --check /absolute/path/to/project --unit <unit>
scripts/dev-quick-test --status /absolute/path/to/project
scripts/dev-quick-test --status /absolute/path/to/project --unit <unit>
scripts/dev-quick-test --pause /absolute/path/to/project
scripts/dev-quick-test --pause /absolute/path/to/project --unit <unit>
scripts/dev-quick-test --resume /absolute/path/to/project
scripts/dev-quick-test --resume /absolute/path/to/project --unit <unit>
scripts/dev-quick-test --archive /absolute/path/to/project --unit <unit>
scripts/dev-quick-test --doctor [/absolute/path/to/project]
```

Windows PowerShell 使用 `scripts\dev-quick-test.cmd`。

除 `--list-projects` 和无路径的 `--doctor` 外，CLI 必须接收显式项目路径。`--unit` 只适用于 `--check`、`--status`、`--pause`、`--resume` 和 `--archive`。

## Behavior

- `--init`：写入 schema 2 托管规则和空注册表，完成结构检查后登记项目；重复调用保持幂等。
- `--list-projects`：按绝对路径排序并读取当前 marker；缺失路径保留为 `schema=unavailable`。
- `--check`：只读检查项目；带 `--unit` 时只做局部诊断，不能替代项目级门禁。
- `--status`：只读输出项目状态、单元字段、实时输入/实现摘要以及所有状态计数。
- `--pause`、`--resume`：省略 unit 时只列出合格单元；指定 unit 时执行一个状态转换并重新检查项目。
- `--archive`：只归档 complete 单元；报告移入 `archive/`，注册表更新路径，归档前后运行全局检查。
- `--doctor`：只读检查 skill 包、命令文档一致性、编译、单元测试、注册表和项目。

CLI 不支持 `--start`、`--run`、`--migrate` 或 `--handoff-*`。

## Exit Codes

- `0`：命令成功，或列表/帮助正常输出。
- `1`：项目、状态或 doctor 检查发现问题。
- `2`：参数、路径、编码或数据格式错误。

## State Directory

默认项目注册表优先读取 `DEV_QUICK_TEST_STATE_DIR`，其次读取 `${CODEX_HOME}/state/dev-quick-test/projects.json`；当两者均未设置时，回退到脚本上级技能根目录外层（`parents[3]`，即 `skills/` 所在上级目录，如 `~/.agents` 或仓库上级目录）下的 `state/dev-quick-test/projects.json`。
