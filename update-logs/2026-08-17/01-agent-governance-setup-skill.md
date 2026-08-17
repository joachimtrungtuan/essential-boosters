# 01 — agent-governance-setup skill

**What:** new skill at `skills-engineering/agent-governance-setup/` — SKILL.md, 7 references,
6 asset templates, and `scripts/verify-governance.py`. Four modes: init, update, sync, audit.
Generates the CLAUDE.md + AGENTS.md mirror pair, the INDEX.md wayfinder layer,
`update-logs/README.md`, and `.gitignore` + `git init`.

**Why:** every new project started with the same lengthy re-briefing — mirror pair semantics,
platform command divergence, model tiers, 200-line cap, partial disclosure, index wayfinding,
update-log conventions. Pattern extracted by diffing 7 reference projects oldest→newest;
the newest (Design System Storybook, 97/91/62 lines) is the target.

**Key decisions:**
- Model names confined to one reference + one marked `<!-- BEGIN model-tiers -->` region.
  Found `GPT-5.4-mini` and `GPT-5.6 Luna` already dead in existing project files — names in
  prose rot, task classes don't.
- Marked regions excluded from platform-leak scanning but required byte-identical, otherwise
  the cross-provider tier table false-positives as a leak in both directions.
- INDEX.md is an **output** regenerated from the tree, never a hand-edited input.
- Nested-index expectation applies only to folders a parent index actually maps, and stops
  descending at the first folder without one.
- Lockfiles committed (reproducibility, sha512 integrity, `--frozen-lockfile` CI).

**Alternatives considered:**
- Verbatim mirror of CLAUDE.md → AGENTS.md — rejected, a Claude tool name pasted into
  AGENTS.md instructs a runtime with no such tool, producing a failed or invented call.
- Requiring an index in every folder over threshold — rejected after empirical run: fired 44
  warnings on the newest reference, demanding indexes inside `src/components/atoms/` and test
  fixtures. Upkeep would exceed the map's value.
- Pointing at the karpathy-guidelines skill instead of inlining its rules — rejected,
  "activate skill X" fails silently outside Claude Code.

**Validation:** `verify-governance.py` run against 3 reference projects. Design System
Storybook: 0 errors (confirms the skill encodes the newest pattern). AI Udemy Course: dead
index path, `.claude/` leak in AGENTS.md, `.gitignore` missing `.env`. AI Presentation:
drifted pair (different section names per side), `.claude/` leaks, corrupted merged
`.gitignore` line. Findings increase monotonically with project age — the intended gradient.
Templates self-checked; two defects found and fixed (differing model-tiers placeholder text,
the word "harness" in an AGENTS.md placeholder).

**Follow-ups:**
- Google and DeepSeek tier columns in `model-routing-roster.md` are *fill in* — need the
  maintainer's actual model preferences.
- Skill not yet exercised end-to-end on a real new project; `init` mode untested against
  a live evidence gate.
