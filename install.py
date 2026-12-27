"""Install the bundled Piton skill for one local agent without replacing files."""

import argparse
import os
import shutil
from pathlib import Path

home = Path.home()
targets = {
    "codex": Path(os.environ.get("CODEX_HOME") or home / ".codex"),
    "claude": home / ".claude",
    "cursor": home / ".cursor",
    "copilot": home / ".copilot",
    "pi": Path(
        os.environ.get("PI_CODING_AGENT_DIR") or home / ".pi" / "agent"
    ).expanduser(),
    "gemini": home / ".gemini",
    "opencode": Path(os.environ.get("XDG_CONFIG_HOME") or home / ".config")
    / "opencode",
}
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("agent", choices=targets)
parser.add_argument("--dry-run", action="store_true", help="Only print the destination")
args = parser.parse_args()
dest = targets[args.agent] / "skills" / "piton"
print(dest)
if not args.dry_run:
    try:
        shutil.copytree(
            Path(__file__).resolve().parent / "skills" / "piton",
            dest,
            ignore=shutil.ignore_patterns("__pycache__", "*.pyc", ".DS_Store"),
        )
    except FileExistsError:
        parser.error("Destination already exists. Review it before updating.")
