#!/usr/bin/env python3
"""Claude Code PreToolUse hook: record every file the agent creates.

Runs before the file-writing tool. When the target does not exist yet, the
agent is about to create it, so its project-relative path is appended to
`<scratch_dir>/manifest.txt`. A file that already exists is never recorded:
it may be the maintainer's.

The manifest is what lets `agent-cleanup.py` tell the agent's files from
everyone else's. This hook never blocks a tool call. Standard library only.
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path

DEFAULT_SCRATCH = ".agent-scratch"


def scratch_dir(root: Path) -> Path:
    name = DEFAULT_SCRATCH
    try:
        data = json.loads((root / ".agent-workflow.json").read_text(encoding="utf-8"))
        if isinstance(data, dict) and isinstance(data.get("scratch_dir"), str):
            name = data["scratch_dir"] or DEFAULT_SCRATCH
    except (OSError, ValueError):
        pass
    return root / name


def main() -> int:
    try:
        event = json.load(sys.stdin)
    except ValueError:
        return 0
    if not isinstance(event, dict):
        return 0
    raw = (event.get("tool_input") or {}).get("file_path")
    if not isinstance(raw, str) or not raw:
        return 0

    root = Path(os.environ.get("CLAUDE_PROJECT_DIR") or event.get("cwd") or ".").resolve()
    target = Path(raw)
    if not target.is_absolute():
        target = root / target
    target = Path(os.path.normpath(target))
    if target.exists() or target.is_symlink():
        return 0
    try:
        rel = target.relative_to(root)
    except ValueError:
        return 0  # outside the project: not ours to track

    scratch = scratch_dir(root)
    manifest = scratch / "manifest.txt"
    if target == manifest:
        return 0
    try:
        scratch.mkdir(parents=True, exist_ok=True)
        with manifest.open("a", encoding="utf-8") as fh:
            fh.write(rel.as_posix() + "\n")
    except OSError:
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
