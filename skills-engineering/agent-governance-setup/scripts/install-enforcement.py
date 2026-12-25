#!/usr/bin/env python3
"""Check or install the project-level enforcement hooks.

Compares a project against `assets/enforcement/` and reports, per piece,
whether it is missing, current, or differs from the skill's copy. With
--install it adds what is missing; with --update it also replaces files that
differ. Everything lands inside the project (`.claude/hooks/`,
`.claude/settings.json`, `.agent-workflow.json`), never in user-level settings.

The settings file is merged, never replaced: a hook entry is added only when
no existing entry already runs the same script, and nothing is removed. The
`permissions` block of the snippet is not merged; those rules are per project
and written by hand. An existing `.agent-workflow.json` is never touched.

Usage:
    python3 install-enforcement.py PROJECT_ROOT [--install | --update] [--json]

Exit 0 when everything is current, 1 when something is missing or differs,
2 on a bad root or a settings file that is not valid JSON. Standard library only.
"""

from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path

ASSETS = Path(__file__).resolve().parent.parent / "assets" / "enforcement"
HOOK_SCRIPTS = ("subagent-guard.py", "record-agent-file.py", "commit-gate.py",
                "agent-cleanup.py")
CONFIG_NAME = ".agent-workflow.json"


def script_of(handler: dict) -> str:
    """The hook script a handler runs: the last path segment of its command."""
    return str(handler.get("command") or "").rsplit("/", 1)[-1].strip('" ')


def registered(settings: dict) -> set[str]:
    found: set[str] = set()
    groups = (settings.get("hooks") or {}).get("PreToolUse") or []
    for group in groups if isinstance(groups, list) else []:
        for handler in (group.get("hooks") or []) if isinstance(group, dict) else []:
            if isinstance(handler, dict):
                found.add(script_of(handler))
    return found


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("root", help="project root")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--install", action="store_true", help="add what is missing")
    mode.add_argument("--update", action="store_true",
                      help="add what is missing and replace files that differ")
    parser.add_argument("--json", action="store_true", help="emit JSON")
    args = parser.parse_args()

    root = Path(args.root).resolve()
    if not root.is_dir():
        print(f"not a directory: {root}", file=sys.stderr)
        return 2
    write = args.install or args.update
    hooks_dir = root / ".claude" / "hooks"
    settings_path = root / ".claude" / "settings.json"
    status: dict[str, str] = {}
    changed: list[str] = []

    for name in HOOK_SCRIPTS:
        src, dst = ASSETS / name, hooks_dir / name
        key = f".claude/hooks/{name}"
        if dst.is_symlink():
            status[key] = "symlink, left alone"
            continue
        if not dst.exists():
            state = "missing"
        elif dst.read_bytes() == src.read_bytes():
            state = "current"
        else:
            state = "differs"
        if (state == "missing" and write) or (state == "differs" and args.update):
            hooks_dir.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(src, dst)
            dst.chmod(0o755)
            changed.append(key)
            state = "current"
        status[key] = state

    settings: dict = {}
    if settings_path.exists():
        try:
            settings = json.loads(settings_path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            settings = None  # type: ignore[assignment]
        if not isinstance(settings, dict):
            print(f"{settings_path}: not a JSON object; fix it by hand, nothing "
                  f"was merged", file=sys.stderr)
            return 2
    snippet = json.loads((ASSETS / "claude-settings.snippet.json").read_text(encoding="utf-8"))
    have = registered(settings)
    absent = [g for g in snippet["hooks"]["PreToolUse"]
              if script_of(g["hooks"][0]) not in have]
    for group in snippet["hooks"]["PreToolUse"]:
        name = script_of(group["hooks"][0])
        status[f"settings hook: {name}"] = "missing" if group in absent else "current"
    if absent and write:
        hooks = settings.setdefault("hooks", {})
        if not isinstance(hooks, dict) or not isinstance(hooks.setdefault("PreToolUse", []), list):
            print(f"{settings_path}: 'hooks' has an unexpected shape; merge by hand",
                  file=sys.stderr)
            return 2
        hooks["PreToolUse"].extend(absent)
        settings_path.parent.mkdir(parents=True, exist_ok=True)
        settings_path.write_text(json.dumps(settings, indent=2) + "\n", encoding="utf-8")
        for group in absent:
            name = script_of(group["hooks"][0])
            status[f"settings hook: {name}"] = "current"
            changed.append(f"settings hook: {name}")

    config = root / CONFIG_NAME
    if config.exists():
        status[CONFIG_NAME] = "current"
    elif write:
        shutil.copyfile(ASSETS / "agent-workflow.template.json", config)
        status[CONFIG_NAME] = "current"
        changed.append(f"{CONFIG_NAME} (template: fill full_suite and caches)")
    else:
        status[CONFIG_NAME] = "missing"

    pending = {k: v for k, v in status.items() if v in ("missing", "differs")}
    if args.json:
        print(json.dumps({"status": status, "changed": changed,
                          "ok": not pending}, indent=2))
    else:
        for key, state in status.items():
            print(f"{state:<8} {key}")
        for item in changed:
            print(f"wrote    {item}")
        if pending:
            print(f"\n{len(pending)} piece(s) missing or different. "
                  f"Ask the maintainer, then run with --install or --update.")
    return 1 if pending else 0


if __name__ == "__main__":
    sys.exit(main())
