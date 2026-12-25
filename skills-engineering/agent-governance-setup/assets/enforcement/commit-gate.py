#!/usr/bin/env python3
"""Claude Code PreToolUse hook: run the full suite before the agent commits.

Reads the hook event on stdin. When the shell command is a `git commit`, it
runs the `full_suite` commands from `.agent-workflow.json` at the project root,
in order. The first failure denies the commit and hands the tail of the output
back to the agent. An empty list or a missing config lets the commit through;
a config that exists but cannot be read stops it.

The suite commands run without a permission prompt, so the config must not be
something the agent rewrites freely: the installer adds a permission rule that
asks before any edit to `.agent-workflow.json`.

This gates the agent's commits only. `pre-commit` in the same folder is the
plain-git equivalent for other runtimes; install one or the other, not both,
or the suite runs twice. Standard library only.
"""

from __future__ import annotations

import json
import os
import re
import shlex
import subprocess
import sys
from pathlib import Path

# Global git options that take a separate value, skipped to reach the subcommand.
GIT_OPTS_WITH_VALUE = {"-C", "-c", "--git-dir", "--work-tree", "--namespace",
                       "--exec-path", "--super-prefix", "--config-env"}
# Backstop on the raw text, for anything the tokeniser reads differently
# from the shell: `git ... commit` within one simple command.
COMMIT_RE = re.compile(r"(?:^|[\s;&|(`])git\b[^;&|\n]*?\bcommit\b")
TAIL_LINES = 40


def is_commit(command: str, depth: int = 0) -> bool:
    """True when the shell command runs `git commit`.

    Errs toward True: running the suite when it was not needed costs time,
    while missing a commit defeats the gate. A command that cannot be parsed
    counts as a commit when it mentions both words.
    """
    command = command.replace("\\\n", "")  # the shell joins continued lines
    if COMMIT_RE.search(command):
        return True
    try:
        lexer = shlex.shlex(command, posix=True, punctuation_chars=True)
        lexer.whitespace_split = True
        lexer.commenters = ""  # a mid-word `#` is not a comment to the shell
        tokens = [tok.strip("`") for tok in lexer]
    except ValueError:
        return "git" in command and "commit" in command
    for i, token in enumerate(tokens):
        if depth < 3 and any(ch.isspace() for ch in token):
            if is_commit(token, depth + 1):  # e.g. sh -c "git commit -m x"
                return True
        if os.path.basename(token) != "git":
            continue
        j = i + 1
        while j < len(tokens) and tokens[j].startswith("-"):
            j += 2 if tokens[j] in GIT_OPTS_WITH_VALUE else 1
        if j < len(tokens) and tokens[j] == "commit":
            return True
    return False


def deny(reason: str) -> int:
    print(json.dumps({
        "hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "deny",
            "permissionDecisionReason": reason,
        }
    }))
    return 0


def main() -> int:
    try:
        event = json.load(sys.stdin)
    except ValueError:
        return 0
    if not isinstance(event, dict) or event.get("tool_name") != "Bash":
        return 0
    command = str((event.get("tool_input") or {}).get("command") or "")
    if not is_commit(command):
        return 0

    root = Path(os.environ.get("CLAUDE_PROJECT_DIR") or event.get("cwd") or ".")
    config = root / ".agent-workflow.json"
    if not config.exists():
        return 0
    try:
        data = json.loads(config.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return deny(".agent-workflow.json exists but cannot be read as JSON, so the "
                    "full suite is unknown and the commit is stopped. Fix the file.")
    suite = data.get("full_suite") if isinstance(data, dict) else None
    if not isinstance(suite, list):
        return 0

    for step in suite:
        if not isinstance(step, str) or not step.strip():
            continue
        run = subprocess.run(step, shell=True, cwd=root, capture_output=True, text=True)
        if run.returncode != 0:
            tail = "\n".join((run.stdout + run.stderr).splitlines()[-TAIL_LINES:])
            return deny(f"Full suite failed at '{step}', so the commit is stopped. "
                        f"Fix the failure, then commit again.\n{tail}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
