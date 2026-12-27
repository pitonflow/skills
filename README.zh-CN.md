# Piton Skills

[English](README.md) · 简体中文

用 Agent 查询 [Piton](https://pitonflow.com) 工作流、检查 Worker 在线状态、排查等待原因和恢复失败任务。默认使用[英文指南](skills/piton/SKILL.md)，中文请求使用[中文指南](skills/piton/SKILL.zh-CN.md)。

## 安装

使用有权限的账号克隆仓库，在仓库根目录选择对应的命令。只需要 Python 3。

| Agent | 安装命令 | 默认目录 |
|---|---|---|
| [Codex](https://developers.openai.com/codex/skills/) | `python3 install.py codex` | `~/.codex/skills/piton` |
| [Claude Code](https://code.claude.com/docs/en/skills) | `python3 install.py claude` | `~/.claude/skills/piton` |
| [Cursor](https://cursor.com/docs/context/skills) | `python3 install.py cursor` | `~/.cursor/skills/piton` |
| [GitHub Copilot CLI](https://docs.github.com/en/copilot/concepts/customizations/agent-skills) | `python3 install.py copilot` | `~/.copilot/skills/piton` |
| [Gemini CLI](https://geminicli.com/docs/cli/skills/) | `python3 install.py gemini` | `~/.gemini/skills/piton` |
| [Pi](https://pi.dev/docs/latest/skills) | `python3 install.py pi` | `~/.pi/agent/skills/piton` |
| [OpenCode](https://opencode.ai/docs/skills/) | `python3 install.py opencode` | `~/.config/opencode/skills/piton` |

Pi 支持通过 `PI_CODING_AGENT_DIR` 指定安装目录。若使用 `--agent-dir` 启动 Pi，请在安装时将该环境变量设为同一路径。在已打开的会话中执行 `/reload`，然后试试 `/skill:piton 只查询等待中的任务，不做变更`。

加上 `--dry-run` 可以预览目标路径。安装脚本会读取 Codex 的 `CODEX_HOME` 和 OpenCode 的 `XDG_CONFIG_HOME`，遇到已有目录会停止。手动安装时，将整个 `skills/piton` 目录复制到目标位置。如果客户端已经从其他位置加载了该技能，无需重复安装。

所有客户端共用 SKILL.md 和执行脚本。agents/openai.yaml 仅提供 Codex 界面信息。Agent 需要能在本地执行命令并访问 Piton。

## 首次查询

在 Agent 进程的环境变量 `PITON_API_KEY` 中配置目标工作空间专用的 **client** 密钥。不要把密钥发到聊天或提交到仓库。默认连接 `https://pitonflow.com`。切换到其他可信环境时，同时设置 `PITON_URL` 和该环境专用的密钥。

> 用 Piton 查一下最近失败的任务，告诉我失败在哪一步。只查询，不做变更。

也可以在仓库根目录运行 `python3 skills/piton/scripts/piton.py workflows` 来检查连接。

## 变更运行

client 密钥有写权限。启动、发送信号、取消和重放默认只预览。实际执行时需要同时提供 `--apply` 和预期的 `--workspace` UUID。执行前核对目标和可能触发的外部操作。预览不会锁定运行状态，也不能保证执行成功。
