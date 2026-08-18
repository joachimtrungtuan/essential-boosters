# 03 — SKILL.md description had to be quoted; the skill was uninstallable

**What:** quoted the `description` value in `agent-governance-setup/SKILL.md`. One line changed.

**Why:** the description ended `Four modes: init, update, sync, audit.` — a `: ` inside an unquoted
YAML scalar, which is a parse error. A spec-conformant reader rejects the whole file. Verified with
`npx skills add . --list`, which reported *"Skipped … YAML parse error: Nested mappings are not
allowed in compact mappings at line 2, column 14"* and then *"No skills found"*. After quoting, the
same command reports *"Found 1 skill"*.

**The part worth remembering: two validators passed the broken file.** Claude Code loaded and ran
the skill all session, and skill-creator's `quick_validate.py` reported "Skill is valid!". Both use
lenient parsers. Only the strict spec parser rejected it. The skill looked correct on the authoring
machine and was invisible to every consumer — a failure that exists only on someone else's computer,
which is the kind local validation is structurally unable to catch.

**Distribution structure checked at the same time and left alone.** The `npx skills` CLI walks the
repo root, `skills/`, and agent directories three levels deep. `skills-engineering/` is none of
those, but the CLI falls back to a recursive search when the standard locations yield nothing, and
that fallback finds the skill. No rename needed.

**Consequence to know:** the fallback only fires when standard locations turn up *nothing*. If a
`skills/` or committed `.claude/skills/` directory ever appears in this repo with a skill in it,
everything under `skills-engineering/` becomes undiscoverable. The existing rule against writing
skills into `.claude/` is now load-bearing for distribution, not only for tidiness — and the
`.gitignore` exclusion of `.claude/` keeps it out of clones regardless.

**Alternatives considered:** renaming `skills-engineering/` to `skills/` to use the primary
discovery path — rejected, it would churn CLAUDE.md, AGENTS.md and both indexes to replace a
working mechanism. Adding a `.claude-plugin/marketplace.json` manifest, whose declared paths bypass
the depth walk — deferred; worth doing when there are several skills or when depending on a
fallback stops being acceptable, not now.

**Rejected:** adding `metadata.version` to the frontmatter. The spec allows it (nested under
`metadata`, never top-level — an unrecognised top-level field is a hard error on packaging). But
`npx skills` compares no versions, keeps no lockfile and supports no git ref pinning; updates are
`npx skills update` re-fetching the default branch. Version numbers would be decoration. Real
consequence: `main` must stay installable at all times, because consumers cannot pin to a tag.

**Follow-ups:**
- No check in this repo catches malformed SKILL.md frontmatter. Worth adding a strict-YAML parse
  to the pre-publish path, since the two validators already in use both miss it.
- Unchanged from entry 02: Google and DeepSeek roster columns unfilled; `sync` and `audit` still
  unexercised on a real change.
