# 01 — Validator and mirror reference brought into agreement

**What:** final readiness check of `agent-governance-setup` found six places where
`verify-governance.py` checked less, or differently, than the references say. Fixed in
validator and references together.

- Leak scan exempts only the platform-specific section (heading to next H2), no longer
  everything from that section to end of file. Findings now carry `file:line`.
- New in both files, on every line outside the marked tier region: model id or `model:`
  directive is an error, a bare model name a warning (Opus is also an audio codec). New error in `AGENTS.md`: `Generated with [Claude Code]`. New error
  in `CLAUDE.md`: mirror-side skill invocation ("read the `SKILL.md` and follow it"),
  scanned in the platform section too since that is where the line lives.
- Heading parity now checks order of shared sections, as the reference always claimed.
- `.env` must be ignored by its own line at every depth (`.env`, `.env*`, `*.env`,
  `**/.env`, `**/.env*`); `.envrc`, `.env.example` or root-only `/.env` do not satisfy it.
- Index coverage matches a child name as a whole path segment, not a substring.
- Placeholder check extended to every `INDEX.md` in the tree and `update-logs/README.md`.
- `mirror-and-translation-rules.md` leak lists rewritten to what the validator enforces:
  `.claude/` is an error, `Claude Code` a warning outside mirror/multi-runtime lines,
  platform-section alias row added, `CLAUDE.md` warnings listed.
- Model names removed from prose in `agent-behavior-baseline.md` and the mirror
  reference; the cheap tier is pointed at through the marked region instead. Roster no
  longer tells Claude Code to write a `model:` directive into the governance prose.
- Independent review (fresh reviewer, read-only) found the roster contradiction, the
  codec false positive, the uneven scan scope and the `/.env` loosening; all fixed here.

**Why:** SKILL.md says the validator is what makes the rules real. A green run was
overstating: each gap was confirmed by seeding the defect in a throwaway project and
getting no finding. Model names in prose broke this repo's own one-roster rule.

**Alternative considered:** trimming the reference down to what the validator already
did. Rejected for the checks that were cheap to add — dropping them would weaken a
documented rule. Taken only where the validator was the verified decision: `.claude/`
stays an error (decided 2026-08-18), so the reference moved, not the check.

**Follow-ups:**
- Model-name patterns cover one provider's names; other providers' names are common
  words and would false-positive. Roster stays the only list of them.
- Leak scan is not code-fence aware; a fenced example in the pair is scanned as prose.
- Known edge cases left alone: a sentence in `CLAUDE.md` that forbids the mirror-side
  skill invocation trips the check for it; quoting the platform marker in an earlier
  section exempts that section instead of the real one.
- Not verified live: whether `onFailure: "block"` in the settings snippet is honoured,
  and that `permissions.ask` rules guard `Edit` only — a shell command can still rewrite
  the guarded files.
- Skill description does not mention the enforcement hooks; skill-creator eval loop
  still not run.
