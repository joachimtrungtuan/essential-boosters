# Verification ladder, commit default, cleanup, approval-gated delegation

## What changed

`agent-governance-setup` skill, plus this repo's own pair re-synced (first real run of update mode).

- New pair section **Verify, commit, clean up** in both templates: test ladder (unit → the two connected parts → full suite once before commit → risky work unlimited), cheapest-view-first (preview or still, not render/build), commit default, scratch + cache cleanup. Four new placeholders: `CHECK_COMMANDS`, `CHEAP_CHECKS`, `SCRATCH_PATH`, `CACHE_PATHS`.
- Commit default written into projects: agent commits locally when a coherent unit works and full suite passes; never pushes unless asked. "Hold commits" pauses full suite + build; narrow check still runs. Skill's own run still never commits.
- Delegation: still off by default. Recon on cheapest tier needs no approval; any other spawn (main use: fresh reviewer) needs maintainer's yes. Specific named agent/role, never generic; none fits → ask. Lowest tier + effort that fits, named on each delegation. Tier table gained an Effort column (inside marked region).
- Softened: search/read sizes now guidance with reason; re-read allowed after on-disk change or compaction; lint/validate per batch of related edits, not per edit; "if uncertain, ask" scoped to questions that change what gets built and the repo cannot answer; session-start orientation follows a clear request instead of always asking.
- Removed "Sacrifice grammar for concision" from reporting style; added **Plain final answers** (simple words, example where it helps). Terse style kept for log entries only.
- New reference `references/verification-commit-and-cleanup.md`. New opt-in `assets/enforcement/`: `pre-commit` (git hook, every runtime), `agent-cleanup.py`, `subagent-guard.py` + `record-agent-file.py` (Claude Code hooks), `claude-settings.snippet.json`, `agent-workflow.template.json`.
- Validator: warn target 120 → 150 lines; new `verification` check (section missing; scratch folder not ignored). Mirror reference: fixed wrong validator filename.
- `.gitignore` here and in the template: `.agent-scratch/`.

## Why

Maintainer saw agents run the full suite after every small edit and re-render video to look at one animation: machine time and review tokens for no information. Also wanted cleanup that can never touch maintainer-made files, a stated commit cadence, and rules loosened where they were written for weaker models (source: Anthropic's guidance for current models, audited with the prompt-audit method).

## Alternative considered

- Keep "commit only when asked" in projects. Rejected by maintainer: local commits on a passing suite are cheap to undo; push stays gated.
- Hold-commits pauses all tests. Rejected: agent would work blind; only full suite + build pause.
- Cleanup by glob or `git clean`. Rejected: a pattern cannot tell agent files from maintainer files. Provenance (manifest) + an approved cache list instead.
- Hard ban on delegation. Rejected: fresh reviewer is worth it; approval gate keeps cost visible.
- Drop the "non-negotiable" heading labels. Maintainer kept them.

## Follow-ups

- Enforcement files tested on a throwaway repo only; not yet installed in a real project. `ask` behaviour of the guard under non-interactive permission modes unverified.
- Manifest hook sees file-tool writes only; shell-created files are reported, not deleted. By design, revisit if it leaves litter.
- Enforcement not installed in this repo (it is a source, not an install target).
- Still open from before: strict-YAML check for SKILL.md frontmatter; Google/DeepSeek roster columns; sync and audit modes unexercised.
- Skill-creator eval loop not run on this revision.
