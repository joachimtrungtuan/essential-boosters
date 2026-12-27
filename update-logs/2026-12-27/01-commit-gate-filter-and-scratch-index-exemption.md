# 01 — Commit gate filter removed; scratch folder exempt from index coverage

**What changed**

- Settings snippet (and this repo's `.claude/settings.json`): the commit-gate hook entry lost its `if: Bash(git *)` filter. Every shell command now reaches the script, which decides for itself.
- `verify-governance.py`: `.agent-scratch` added to the exempt folders, so the index-coverage check no longer warns about it.
- Reference limits list: chained commands run after the gate's check; the suite runs project code the agent can edit.

**Why**

- The filter is matched on the command's start, so a commit behind a path, a wrapper or `cd x &&` could skip the gate the script was built to catch.
- The recorder hook creates `.agent-scratch/` on the first new file. The skill's own validator then warned that the folder was missing from `INDEX.md`, which would push an agent to map a transient folder.

**Alternative considered**

- Deny any chained command that contains a commit: closes the check-then-run gap, but changes how the agent must commit in every project. Left as a documented limit; the plain-git `pre-commit` hook is the enforced route.
- Reading the scratch name from `.agent-workflow.json` in the validator: covers a renamed folder, more code for a rare case. Default name only.

**Follow-ups**

- The `permissions.ask` rules did not prompt in the session that installed them. Confirm in a fresh session, in normal permission mode.
- A renamed scratch folder still triggers the index-coverage warning.

**Deferred to real use (maintainer decision, 2026-12-27)** — not tested further now; watch for these in real projects and adjust from that feedback:

- Does a named subagent spawn ask first? Not observable from the agent side; auto mode may answer the prompt.
- Do the `permissions.ask` rules prompt on an edit to `.agent-workflow.json`, `.claude/hooks/**` or the settings files?
- Does the commit gate refuse a commit live when the suite fails? Seen only on throwaway repos; here the validator always passes, so the gate stays silent.
- The skill run end to end on another project (install offer, update re-scan, cleanup with a real cache list).
- Chained commands (`edit && git commit`) pass the gate's check before the earlier parts run. Documented limit; revisit if it shows up in practice.
- Automated security review had not reported on `1199f50` and `0dac227` when this was written.
