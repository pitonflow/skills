# Piton Skills

Use an AI agent to investigate [Piton](https://pitonflow.com) workflow runs, check worker availability, and recover failed runs.

## Install the [Piton skill](skills/piton/SKILL.md)

With access to this repository, ask Codex:

> Install the skill at https://github.com/pitonflow/skills/tree/main/skills/piton using $skill-installer.

For a manual installation, copy the entire `skills/piton` directory into your agent’s skills directory. For Codex, the default destination is `~/.codex/skills/piton`. The helper requires Python 3 and uses only the standard library.

## First query

Set `PITON_API_KEY` in the agent process environment using a dedicated **client** key for the intended workspace. Keep credentials out of prompts and source control. The default endpoint is `https://pitonflow.com`. Set `PITON_URL` only when targeting a trusted alternative with its own key.

> $piton List the latest failed runs and explain which steps failed. Do not change anything.

To verify connectivity directly from the repository root, run `python3 skills/piton/scripts/piton.py workflows`.

## Changes to runs

The client key can also change runs. The helper previews starts, signals, cancellations and replays by default. Applying an action requires both `--apply` and the expected `--workspace` UUID. Review the target and any external side effects before applying a change. A preview does not reserve the run or guarantee that the action will succeed.
