# Piton Skills

[English](README.md) · 简体中文

用 Agent 查询 [Piton](https://pitonflow.com) 工作流、检查 Worker 在线状态、排查等待原因和恢复失败任务。默认使用[英文指南](skills/piton/SKILL.md)，中文请求使用[中文指南](skills/piton/SKILL.zh-CN.md)。

## 安装

在项目目录中运行以下命令，按提示选择 Agent。安装需要 Git 和带有 npx 的 Node.js。仓库为私有时，请确保本机 Git 有访问权限。

```sh
npx skills add pitonflow/skills
```

加上 `-g` 可安装到用户目录，供多个项目使用。加上 `-a` 可指定 Agent。例如，全局安装到 Pi：

```sh
npx skills add pitonflow/skills -g -a pi
```

| Agent | 选择参数 |
|---|---|
| [Codex](https://developers.openai.com/codex/skills/) | `-a codex` |
| [Claude Code](https://code.claude.com/docs/en/skills) | `-a claude-code` |
| [Cursor](https://cursor.com/docs/context/skills) | `-a cursor` |
| [GitHub Copilot CLI](https://docs.github.com/en/copilot/concepts/customizations/agent-skills) | `-a github-copilot` |
| [Gemini CLI](https://geminicli.com/docs/cli/skills/) | `-a gemini-cli` |
| [Pi](https://pi.dev/docs/latest/skills) | `-a pi` |
| [OpenCode](https://opencode.ai/docs/skills/) | `-a opencode` |

已打开的 Pi 会话可执行 `/reload`，再用 `/skill:piton 只查询等待中的任务，不做变更` 测试。

[Skills CLI](https://github.com/vercel-labs/skills) 负责安装。运行查询和变更时，Agent 需要能执行 Python 3 并访问 Piton。脚本只使用 Python 标准库。

## 首次查询

在 Agent 进程的环境变量 `PITON_API_KEY` 中配置目标工作空间专用的密钥。需要启动、控制或执行工作流时使用默认的 **workflow**。仅监控时选择 **read**。两者都能读取运行输入和输出。此技能无需 **admin**。不要把密钥发到聊天或提交到仓库。默认连接 `https://pitonflow.com`。切换到其他可信环境时，同时设置 `PITON_URL` 和该环境专用的密钥。

> 用 Piton 查一下最近失败的任务，告诉我失败在哪一步。只查询，不做变更。

## 变更运行

使用 **workflow** 密钥执行已获授权的变更。只读密钥可以预览，无法执行变更。启动、发送信号、取消和重放默认只预览。实际执行时需要同时提供 `--apply` 和预期的 `--workspace` UUID。执行前核对目标和可能触发的外部操作。预览不会锁定运行状态，也不能保证执行成功。
