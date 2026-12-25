# 02 — Enforcement script hardening

**What changed**

- `commit-gate.py`: regex replaced by `shlex` tokenising (finds `git` by basename, skips global options, recurses into `sh -c "..."`, unparsable command mentioning both words counts as a commit). Config present but unreadable → deny; missing → allow.
- `agent-cleanup.py`: git folder refused anywhere in a cache path, case-folded, plus the real git dir from `git rev-parse --absolute-git-dir` (worktrees, relocated dirs). Dependency names case-folded, last path part only. Symlinked manifest refused; manifest rewritten via temp file + `os.replace`.
- `record-agent-file.py`: `scratch_dir` must be a real folder inside the project; symlinked scratch folder or manifest never followed (`O_NOFOLLOW`); path with a line break not recorded.
- `install-enforcement.py`: exits 2 before any write when `.claude`, `.claude/hooks`, `settings.json`, the config or a hook script is a symlink. Merges two `permissions.ask` rules guarding the config and the hook scripts.
- Snippet and reference updated to match; limits list extended.

- Second pass, same day: gate strips line continuations, turns off `shlex` comment handling and keeps the old regex as a backstop on the raw text; recorder rejects control characters and cleanup splits the manifest on `\n` only, so both read a name the same way; guard rules extended to `.claude/settings.json` and `.claude/settings.local.json`.
- This repo: hooks installed (`.claude/hooks/`, `.claude/settings.json`, `.agent-workflow.json`), `full_suite` = the governance validator. Ignore file changed from `.claude/` to `.claude/*` with exceptions, so rules, settings and hooks are tracked (the old form could not re-include anything under an excluded folder).

**Why**

Automated security review of the hooks commit: the gate runs `full_suite` from an agent-writable file with no prompt (permission bypass), the commit regex could be dodged, and three scripts followed symlinks or unchecked config paths.

**Alternative considered**

- Hash of the config stored outside the project: stronger, but breaks the maintainer's decision that hooks are project-level only. Chose `ask` rules and a documented limit (a shell write to the config is not prompted).
- Dependency names refused anywhere in a path: would block `node_modules/.cache`, a legitimate cache. Kept last-part-only.

**Checked**

48 cases on throwaway repos in the session scratchpad, all pass. Hooks then installed in this repo (maintainer: install and keep).

**Follow-ups**

- Git alias for commit is not detected by the gate.
- `pre-commit` (plain git) still runs config commands with `shell=True`; same trust model, no permission layer on other runtimes.
