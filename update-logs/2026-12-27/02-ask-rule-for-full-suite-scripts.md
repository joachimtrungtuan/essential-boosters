# 02 — Installer guards the scripts that `full_suite` names

**What changed**

- `install-enforcement.py`: reads `full_suite` from `.agent-workflow.json` and adds one `permissions.ask` rule per project file a command names. The read-only check reports an absent rule as `missing`.
- After security review: a command with no coverable file is printed as a `note` (`unguarded` in JSON) instead of skipped silently; a symlinked script gets a rule for the link and its target; a path with glob characters gets a note, not a rule that matches something else. A note does not fail the check, or `npm test` projects could never pass.
- A config that is not a JSON object now stops the installer (exit 2) before anything is written.
- `SKILL.md` and the verification reference: run `--install` again after filling the config; limits documented.
- This repo's `.claude/settings.json`: ask rule for `verify-governance.py`, written by the installer.

**Why**

- The gate, its config and the settings asked before an edit, but the script that decides pass or fail did not. An agent could weaken it and commits would still go through.

**Alternative considered**

- Guard the whole skill folder: prompts on every ordinary doc edit. Only the named file decides the verdict.
- A prose instruction to add the rule by hand: easy to skip, and the check could not report it.
- Guard `package.json` and test files for commands like `npm test`: constant prompts. Left as a documented limit.

**Follow-ups**

- Existing projects get the rule on their next skill run, once the install is approved.
- Rules for files no longer in `full_suite` are not removed.
- Whether `permissions.ask` rules actually prompt is still unconfirmed (see entry 01).
