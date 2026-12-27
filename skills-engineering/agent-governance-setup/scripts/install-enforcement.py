#!/usr/bin/env python3
"""Check or install the project-level enforcement hooks.

Compares a project against `assets/enforcement/` and reports, per piece,
whether it is missing, current, or differs from the skill's copy. With
--install it adds what is missing; with --update it also replaces files that
differ. Everything lands inside the project (`.claude/hooks/`,
`.claude/settings.json`, `.agent-workflow.json`), never in user-level settings.

The settings file is merged, never replaced: a hook entry is added only when
no existing entry already runs the same script, and nothing is removed. From
the snippet's `permissions` block only the rules that guard the config and the
hook scripts are merged, plus one rule per project file that a `full_suite`
command names; the expensive-command rules are per project and written by hand. An existing `.agent-workflow.json` is never touched. A target
that is a symlink, or sits behind one, is refused before anything is written.

Usage:
    python3 install-enforcement.py PROJECT_ROOT [--install | --update] [--json]

Exit 0 when everything is current, 1 when something is missing or differs,
2 on a bad root, a symlinked target, or a settings or config file that is not
valid JSON.
Standard library only.
"""

from __future__ import annotations

import argparse
import json
import os
import shlex
import shutil
import sys
from pathlib import Path

ASSETS = Path(__file__).resolve().parent.parent / "assets" / "enforcement"
HOOK_SCRIPTS = ("subagent-guard.py", "record-agent-file.py", "commit-gate.py",
                "agent-cleanup.py")
CONFIG_NAME = ".agent-workflow.json"
# The hooks run commands from the config without a prompt, so an edit to the
# config, to a hook script, or to the settings that register and guard them
# must be confirmed by the maintainer.
GUARD_RULES = ("Edit(/.agent-workflow.json)", "Edit(/.claude/hooks/**)",
               "Edit(/.claude/settings.json)", "Edit(/.claude/settings.local.json)")
GLOB_CHARS = set("\\*?[]{}()!")


def unsafe_targets(root: Path) -> list[str]:
    """Write targets that are symlinks or would resolve outside the project."""
    targets = [root / ".claude", root / ".claude" / "hooks",
               root / ".claude" / "settings.json", root / CONFIG_NAME]
    targets += [root / ".claude" / "hooks" / name for name in HOOK_SCRIPTS]
    return [path.relative_to(root).as_posix() for path in targets
            if path.is_symlink() or path.parent.resolve() != path.parent]


def suite_rules(root: Path, suite: object) -> tuple[list[str], list[str]]:
    """Ask rules for the project files that full-suite commands name.

    The commit gate trusts these files' verdict, so an edit to one must be
    confirmed. Paths are read from the project root, where the gate runs. A
    symlinked file gets a rule for the link and one for its target. Also
    returns the commands left without full cover, so none is skipped silently.
    """
    rules: list[str] = []
    unguarded: list[str] = []
    for step in suite if isinstance(suite, list) else []:
        if not isinstance(step, str) or not step.strip():
            continue
        try:
            lexer = shlex.shlex(step, posix=True, punctuation_chars=True)
            lexer.whitespace_split = True
            lexer.commenters = ""
            tokens = list(lexer)
        except ValueError:
            tokens = []
        named = [path for path in (Path(os.path.normpath(root / t)) for t in tokens)
                 if path.is_relative_to(root) and path.is_file()]
        covered = bool(named)
        for path in dict.fromkeys(p for n in named for p in (n, n.resolve())):
            rel = path.relative_to(root).as_posix() if path.is_relative_to(root) else ""
            # Rule paths are glob patterns: a special character would make the
            # rule match something other than this file.
            if not rel or any(ch in GLOB_CHARS for ch in rel):
                covered = False
                continue
            rule = f"Edit(/{rel})"
            if rule not in rules and rule not in GUARD_RULES:
                rules.append(rule)
        if not covered:
            unguarded.append(step)
    return rules, unguarded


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
    bad = unsafe_targets(root)
    if bad:
        print("refusing to read or write through a symlink: " + ", ".join(bad),
              file=sys.stderr)
        return 2
    hooks_dir = root / ".claude" / "hooks"
    settings_path = root / ".claude" / "settings.json"
    config = root / CONFIG_NAME
    guard_rules = list(GUARD_RULES)
    unguarded: list[str] = []
    if config.exists():
        try:
            data = json.loads(config.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            data = None
        if not isinstance(data, dict):
            print(f"{config}: not a JSON object; fix it by hand, nothing was "
                  f"written", file=sys.stderr)
            return 2
        suite_files, unguarded = suite_rules(root, data.get("full_suite"))
        guard_rules += suite_files
    status: dict[str, str] = {}
    changed: list[str] = []

    for name in HOOK_SCRIPTS:
        src, dst = ASSETS / name, hooks_dir / name
        key = f".claude/hooks/{name}"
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
    perms = settings.get("permissions")
    asks = perms.get("ask") if isinstance(perms, dict) else None
    rules_absent = [r for r in guard_rules if not isinstance(asks, list) or r not in asks]
    for rule in guard_rules:
        status[f"permission ask: {rule}"] = "missing" if rule in rules_absent else "current"

    if (absent or rules_absent) and write:
        hooks = settings.setdefault("hooks", {})
        if not isinstance(hooks, dict) or not isinstance(hooks.setdefault("PreToolUse", []), list):
            print(f"{settings_path}: 'hooks' has an unexpected shape; merge by hand",
                  file=sys.stderr)
            return 2
        perms = settings.setdefault("permissions", {})
        if not isinstance(perms, dict) or not isinstance(perms.setdefault("ask", []), list):
            print(f"{settings_path}: 'permissions' has an unexpected shape; merge by hand",
                  file=sys.stderr)
            return 2
        hooks["PreToolUse"].extend(absent)
        perms["ask"].extend(rules_absent)
        settings_path.parent.mkdir(parents=True, exist_ok=True)
        settings_path.write_text(json.dumps(settings, indent=2) + "\n", encoding="utf-8")
        for group in absent:
            name = script_of(group["hooks"][0])
            status[f"settings hook: {name}"] = "current"
            changed.append(f"settings hook: {name}")
        for rule in rules_absent:
            status[f"permission ask: {rule}"] = "current"
            changed.append(f"permission ask: {rule}")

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
                          "unguarded": unguarded, "ok": not pending}, indent=2))
    else:
        for key, state in status.items():
            print(f"{state:<8} {key}")
        for item in changed:
            print(f"wrote    {item}")
        for step in unguarded:
            print(f"note     no ask rule covers every file behind: {step}")
        if pending:
            print(f"\n{len(pending)} piece(s) missing or different. "
                  f"Ask the maintainer, then run with --install or --update.")
    return 1 if pending else 0


if __name__ == "__main__":
    sys.exit(main())
