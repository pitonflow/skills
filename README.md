# Piton Skills

English · [简体中文](README.zh-CN.md)

Use an AI agent to investigate [Piton](https://pitonflow.com) runs, check worker availability, and recover failed workflows. The [English guide](skills/piton/SKILL.md) is the default. Chinese requests use the [Chinese guide](skills/piton/SKILL.zh-CN.md).

## Install

Run this from your project and select an agent when prompted. You need Git and Node.js with npx. For a private repository, Git must have access to the repository.

```sh
npx skills add pitonflow/skills
```

Use `-g` to install across projects and `-a` to select an agent. For example, install globally for Pi with the following command.

```sh
npx skills add pitonflow/skills -g -a pi
```

| Agent | Selection flag |
|---|---|
| [Codex](https://developers.openai.com/codex/skills/) | `-a codex` |
| [Claude Code](https://code.claude.com/docs/en/skills) | `-a claude-code` |
| [Cursor](https://cursor.com/docs/context/skills) | `-a cursor` |
| [GitHub Copilot CLI](https://docs.github.com/en/copilot/concepts/customizations/agent-skills) | `-a github-copilot` |
| [Gemini CLI](https://geminicli.com/docs/cli/skills/) | `-a gemini-cli` |
| [Pi](https://pi.dev/docs/latest/skills) | `-a pi` |
| [OpenCode](https://opencode.ai/docs/skills/) | `-a opencode` |

In an active Pi session, run `/reload`, then try `/skill:piton Inspect waiting runs without making changes`.

The [Skills CLI](https://github.com/vercel-labs/skills) handles installation. To query or change runs, the agent needs Python 3, command execution and network access to Piton. The helper uses only the Python standard library.

## First query

Set `PITON_API_KEY` in the agent process environment using a dedicated workspace key. Choose **workflow** (default) for agents that start, control or execute workflows. Choose **read** for monitoring alone. Both can access run inputs and outputs. The skill does not need **admin**. Keep credentials out of prompts and source control. The default endpoint is `https://pitonflow.com`. Set `PITON_URL` only when targeting a trusted alternative with its own key.

> Use the Piton skill to list the latest failed runs and explain which steps failed. Do not change anything.

## Changes to runs

Apply authorized changes with a **workflow** key. A read-only key can preview changes but cannot apply them. The helper previews starts, signals, cancellations and replays by default. Applying an action requires both `--apply` and the expected `--workspace` UUID. Review the target and any external side effects before applying a change. A preview does not reserve the run or guarantee that the action will succeed.
