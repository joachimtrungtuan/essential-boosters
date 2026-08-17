# 01 — init mode run against this repo

**What:** ran `agent-governance-setup` init mode on this repo itself. Produced `CLAUDE.md` (110
lines), `AGENTS.md` (108), root `INDEX.md`, `skills-engineering/INDEX.md`, and
`update-logs/README.md`. Validator: 0 errors, 1 reviewed warning.

**Why:** the skill shipped with init untested end-to-end — the previous entry listed that as an
open follow-up. This repo is a real project with real evidence, so it is a valid subject.

**Evidence gate:** verdict *sufficient*, no interview needed. Outcome, constraints, non-goals and
success criteria were all answerable from the maintainer's direct statements plus the existing
update-log trail and SKILL.md. Non-goal that mattered most: this repo produces skills and is not
an install target — nothing here is copied into a runtime's agent-config folder from here.

**Two rule changes, both found by running it:**

1. **Skill folders are exempt from the nested-index threshold.** `agent-governance-setup/` has
   three subfolders, so the threshold demanded an `INDEX.md`. But `SKILL.md`'s reference map
   already states what to load and when — a sibling index would duplicate it, which is the
   exact second-source-of-truth failure the index protocol forbids. Changed in
   `index-wayfinder-protocol.md` and the validator together, per the never-weaken-a-check rule.
2. **Naming Claude Code alongside another runtime is discussion, not a leak.** The one-rule
   section legitimately names Claude Code, Codex and Cursor in one sentence about portability.
   Leak scanning now skips lines that enumerate several runtimes, as it already skipped lines
   about the mirror.

**Alternative considered:** dropping `slash command` from the leak patterns, since it fired on a
line listing runtime-specific mechanics to avoid. Rejected — `mirror-and-translation-rules.md`
already documents that pattern as "legitimate when naming what does not apply; review each".
The warning was doing its job. Reviewed and left in place; changing it would have been weakening
a working check to make a project pass.

**Translation notes:** two sentences needed real rewording rather than copying. `.claude/` is an
error-level leak, so the non-goal became "another project's agent-config folder", and the git
section became "local agent-tool state". The `~/.claude/rules/orchestration-protocol.md` override
in CLAUDE.md became "overrides any standing guidance of yours that encourages parallel work" —
same instruction, no unresolvable path.

**Follow-ups:**
- Google and DeepSeek columns in `model-routing-roster.md` still unfilled. The generated region
  here carries Claude and Codex only, per the roster's own rule that a table full of *fill in*
  rows is noise.
- `update`, `sync` and `audit` modes still unexercised on a real change.
