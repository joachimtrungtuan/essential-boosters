# Project-level hook install, checked in every mode

## What changed

- New `scripts/install-enforcement.py`: read-only check (missing / current / differs), `--install`, `--update`, `--json`. Writes only inside the project: `.claude/hooks/`, `.claude/settings.json` (merge, never replace), `.agent-workflow.json` (only when absent).
- New `assets/enforcement/commit-gate.py`: Claude Code PreToolUse hook that runs `full_suite` before an agent `git commit`. Plain-git `pre-commit` kept for other runtimes; one or the other.
- `SKILL.md`: new section "Enforcement hooks — checked in every mode". Init, update, sync and audit all run the check; install only after the maintainer says yes.
- `agent-cleanup.py`: refuses paths reached through a symlink and a symlinked scratch folder; git query fails closed inside a repo (security review finding).

## Why

Maintainer decision: hooks are project-based, not user-level, follow Claude Code's hook standard, and are checked and offered whenever the skill runs, since a skill update or a project change is what makes installed hooks stale.

## Alternative considered

- User-level install for the guard and recorder (my earlier recommendation). Rejected by maintainer: binds every project on the machine and does not travel with the repo.
- Keep the commit gate as a git hook only. Rejected: the git hooks folder is not versioned, so it is not project-based in the sense wanted.
- Hand-merging settings per the reference. Replaced by the script: a JSON merge done by prose is the step most likely to clobber existing hooks.

## Follow-ups

- Tested on throwaway projects only; `if`, `timeout` and `onFailure` hook fields taken from current docs, not yet exercised in a live session.
- Installer cannot tell "skill updated" from "project edited its copy"; both report as "differs". A version stamp would settle it if this becomes noisy.
- `permissions.ask` rules stay manual.
