# Piton Skills

English · [简体中文](README.zh-CN.md)

Use an AI agent to investigate [Piton](https://pitonflow.com) runs, check worker availability, and recover failed workflows. The [English guide](skills/piton/SKILL.md) is the default. Chinese requests use the [Chinese guide](skills/piton/SKILL.zh-CN.md).

## Install

Clone this repository with an authorized account. From its root, run one command for your local agent. Python 3 is the only dependency.

| Agent | Command | Default destination |
|---|---|---|
| [Codex](https://developers.openai.com/codex/skills/) | `python3 install.py codex` | `~/.codex/skills/piton` |
| [Claude Code](https://code.claude.com/docs/en/skills) | `python3 install.py claude` | `~/.claude/skills/piton` |
| [Cursor](https://cursor.com/docs/context/skills) | `python3 install.py cursor` | `~/.cursor/skills/piton` |
| [GitHub Copilot CLI](https://docs.github.com/en/copilot/concepts/customizations/agent-skills) | `python3 install.py copilot` | `~/.copilot/skills/piton` |
| [Gemini CLI](https://geminicli.com/docs/cli/skills/) | `python3 install.py gemini` | `~/.gemini/skills/piton` |
| [Pi](https://pi.dev/docs/latest/skills) | `python3 install.py pi` | `~/.pi/agent/skills/piton` |
| [OpenCode](https://opencode.ai/docs/skills/) | `python3 install.py opencode` | `~/.config/opencode/skills/piton` |

Pi uses `PI_CODING_AGENT_DIR` when set. If you launch Pi with `--agent-dir`, set that same directory when installing. In a running session, use `/reload`, then try `/skill:piton Inspect waiting runs without making changes`.

Add `--dry-run` to preview the path. The installer respects `CODEX_HOME` and OpenCode’s `XDG_CONFIG_HOME`. It refuses to overwrite existing installations. To install manually, copy the entire `skills/piton` folder to the destination. Avoid duplicate installations if your agent already discovers it elsewhere.

All agents use the same SKILL.md and helper. The optional agents/openai.yaml supplies Codex UI metadata. The agent needs local command execution and network access to Piton.

## First query

Set `PITON_API_KEY` in the agent process environment using a dedicated **client** key for the intended workspace. Keep credentials out of prompts and source control. The default endpoint is `https://pitonflow.com`. Set `PITON_URL` only when targeting a trusted alternative with its own key.

> Use the Piton skill to list the latest failed runs and explain which steps failed. Do not change anything.

To verify connectivity directly from the repository root, run `python3 skills/piton/scripts/piton.py workflows`.

## Changes to runs

The client key can also change runs. The helper previews starts, signals, cancellations and replays by default. Applying an action requires both `--apply` and the expected `--workspace` UUID. Review the target and any external side effects before applying a change. A preview does not reserve the run or guarantee that the action will succeed.
