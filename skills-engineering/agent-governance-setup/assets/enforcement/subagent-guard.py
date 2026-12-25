#!/usr/bin/env python3
"""Claude Code PreToolUse hook: keep subagent spawns specific and approved.

Reads the hook event on stdin. For a subagent spawn it:
  - denies a spawn with no agent type or a generic one;
  - lets the project's reconnaissance agents through untouched;
  - asks the maintainer to confirm every other spawn.

Settings come from `.agent-workflow.json` at the project root
(`generic_agents`, `recon_agents`, `confirm_spawns`). A missing or unreadable
config falls back to the defaults below. Standard library only.
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path

DEFAULTS = {
    "generic_agents": ["general-purpose", "claude"],
    "recon_agents": ["Explore"],
    "confirm_spawns": True,
}
SPAWN_TOOLS = {"Agent", "Task"}


def load_config(root: Path) -> dict:
    cfg = dict(DEFAULTS)
    try:
        data = json.loads((root / ".agent-workflow.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return cfg
    if isinstance(data, dict):
        cfg.update({k: data[k] for k in DEFAULTS if k in data})
    return cfg


def names(value) -> set[str]:
    return {str(v).lower() for v in value} if isinstance(value, list) else set()


def decide(decision: str, reason: str) -> int:
    print(json.dumps({
        "hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": decision,
            "permissionDecisionReason": reason,
        }
    }))
    return 0


def main() -> int:
    try:
        event = json.load(sys.stdin)
    except ValueError:
        return 0
    if not isinstance(event, dict) or event.get("tool_name") not in SPAWN_TOOLS:
        return 0

    root = Path(os.environ.get("CLAUDE_PROJECT_DIR") or event.get("cwd") or ".")
    cfg = load_config(root)
    tool_input = event.get("tool_input") or {}
    agent = str(tool_input.get("subagent_type") or "").strip()

    if not agent or agent.lower() in names(cfg["generic_agents"]):
        return decide(
            "deny",
            "This project spawns only specific, named subagents. Pick the one "
            "built for this task; if none fits, ask the maintainer which to "
            "use or do the work in the main context.",
        )
    if agent.lower() in names(cfg["recon_agents"]):
        return 0
    if cfg["confirm_spawns"]:
        return decide(
            "ask",
            f"Subagent '{agent}' is not a reconnaissance agent. This project "
            "needs the maintainer's approval before it runs.",
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
