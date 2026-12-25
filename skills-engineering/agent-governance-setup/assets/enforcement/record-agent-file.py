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


def scratch_dir(root: Path) -> Path | None:
    """The scratch folder, or None when the configured one is not a real
    folder inside the project (absolute, climbing out, or behind a symlink)."""
    name = DEFAULT_SCRATCH
    try:
        data = json.loads((root / ".agent-workflow.json").read_text(encoding="utf-8"))
        if isinstance(data, dict) and isinstance(data.get("scratch_dir"), str):
            name = data["scratch_dir"] or DEFAULT_SCRATCH
    except (OSError, ValueError):
        pass
    if os.path.isabs(name):
        return None
    path = Path(os.path.normpath(root / name))
    try:
        if root not in path.parents:
            return None
        if path.is_symlink() or path.parent.resolve() != path.parent:
            return None
    except OSError:
        return None
    return path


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
    line = rel.as_posix()
    if len(line.splitlines()) != 1 or any(ord(ch) < 32 or ord(ch) == 127 for ch in line):
        return 0  # one path per line: a line break in a name would forge entries

    scratch = scratch_dir(root)
    if scratch is None:
        return 0
    manifest = scratch / "manifest.txt"
    if target == manifest:
        return 0
    try:
        scratch.mkdir(parents=True, exist_ok=True)
        flags = os.O_WRONLY | os.O_APPEND | os.O_CREAT | getattr(os, "O_NOFOLLOW", 0)
        with os.fdopen(os.open(manifest, flags, 0o644), "a", encoding="utf-8") as fh:
            fh.write(line + "\n")
    except OSError:
        pass  # includes a symlinked manifest, which is never followed
    return 0


if __name__ == "__main__":
    sys.exit(main())
