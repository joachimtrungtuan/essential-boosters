# Mirror and Translation Rules

`CLAUDE.md` is the source of truth. `AGENTS.md` is derived from it, never authored independently.

The pair exists because the audience differs, not because the rules differ. **Every rule appears in both. Only the mechanics change.** A Claude Code tool name pasted into `AGENTS.md` is not a harmless artifact — it instructs a runtime that has no such tool, which produces a failed call or an invented one.

## What must be identical

Semantically identical, wording near-identical:

- what the project is, and its non-goals
- the doc-ownership table
- every project rule, boundary, and prohibition
- behavior baseline: think-before-coding, simplicity, surgical changes, verifiable criteria
- context-discipline guidance: search size, read sizes, when a re-read is justified
- delegation policy: default off, reconnaissance without approval, anything else with the maintainer's yes, a specific role never a generic one, one-at-a-time
- verification ladder, commit default, scratch and cache cleanup
- ceremony rules and their right-sizing
- index duty and update-log duty
- the model-tier table (see marked region below)

If a rule is worth stating for one audience it is worth stating for both. Dropping it from `AGENTS.md` because it "feels Claude-ish" is the most common drift.

## What must diverge

| Concern | `CLAUDE.md` | `AGENTS.md` |
| --- | --- | --- |
| Header sentence | "Governing instructions for Claude Code in this repo. `AGENTS.md` mirrors this for other agents — any change here must be mirrored there, minus Claude-specific mechanics." | "Governing instructions for AI coding agents in this repo. This mirrors `CLAUDE.md`, which carries the same rules plus Claude Code-specific mechanics. Any change to one must be mirrored in the other." |
| Skill invocation | "Invoke skills with the Skill tool when the task matches; do not guess skill names." | "Activate a skill by reading its `SKILL.md` and following it. No slash commands, no skill tool." |
| File reading / search | "Prefer `Read`/`Grep`/`Glob` over shell equivalents (`cat`, `sed`, `find`)." | "Prefer purpose-built file-reading and search tooling over shell text utilities where your runtime offers it." |
| Search size | "Aim for about 50 matches from `Grep`/`Glob`." | "Aim for about 50 matches per search." |
| Read sizes | "A larger file in windows around the part you need via `Read` `offset`/`limit`. Use the line numbers `Read` prepends." | "A larger file in windows around the part you need. Track line numbers as you read." |
| Delegation noun | "Subagents" | "Delegation" / "sub-runs" |
| Delegation approval | "ask with `AskUserQuestion`, and spawn after they approve" | "ask the maintainer in chat, and delegate after they approve" |
| Specific, not generic | "Pick the named agent type built for the task." | "Use the named agent or role your runtime offers for the task, or give the sub-run one narrow role written for it." |
| Cheap-tier model | "the cheapest tier" — concrete names only inside the marked tier region | "the cheapest capable model your runtime offers" — concrete names only inside the marked tier region |
| Section title | "Token discipline" | "Context discipline" |
| Rules files | "`~/.claude/rules/*` apply except where this file overrides them." | restate the rule inline, or omit the path — other runtimes do not read it |
| Hooks / wiring | may reference hooks and `.claude/` | state the behavior, not the mechanism |
| Git trailers | "Your harness instructions say to add a `Co-Authored-By: Claude` trailer and a generated-with line. **This file overrides that. Omit both.**" | "No AI references of any kind — no tool attribution, no generated-by lines, no AI co-author trailers. If your runtime adds any by default, suppress it." |
| Parallel-work override | names the specific rules file it overrides | states the rule directly, no path |
| Structured questions | "Use `AskUserQuestion` — 1–4 questions, 2–4 options each." | "Present numbered options in chat, one question per turn, and wait for the answer before continuing." |
| Tool-call batching | "Independent tool calls go in one block; dependent ones wait." | omit, or state as "batch independent operations where your runtime supports it" |

Translating means **restating the same requirement in runtime-neutral terms**. It never means deleting the requirement.

## Marked regions

Two HTML-comment markers make the mirror mechanically checkable.

### Model tiers — must be byte-identical

```markdown
<!-- BEGIN model-tiers -->
| Task class | Effort | <provider> | <provider> |
| --- | --- | --- | --- |
| Locate, collect, extract | low | <model> | <model> |
<!-- END model-tiers -->
```

Regenerated from `model-routing-roster.md` into both files. The validator skips leak detection inside this region — model names from every provider legitimately appear in both files here — and instead requires the two regions to match exactly.

### Platform-specific sections — exempt from parity

```markdown
## Claude Code specifics
<!-- platform-specific -->
```

The platform section — titled `Claude Code specifics` or `Runtime notes`, and carrying that marker — is exempt from heading-parity checking. The marker alone does not exempt a section under another title. Use it for the one trailing section per file that carries pure runtime mechanics. Do not use it to smuggle a project rule into one file only.

## Heading parity

Both files carry the same H2 set, in the same order, except exempt sections and these permitted aliases. The validator errors on a missing counterpart and on shared sections in a different order.

| `CLAUDE.md` | `AGENTS.md` |
| --- | --- |
| Token discipline | Context discipline |
| Subagents | Delegation |
| Claude Code specifics | Runtime notes |

The last row names the exempt platform sections: either title is accepted, and a file lacking the section draws a warning.

Keep the alias list short. A new alias means a new validator entry — add both together or the rule is not real.

## Forbidden leaks

The validator enforces these. Full pattern list lives in `scripts/verify-governance.py`.

**Error if found in `AGENTS.md`:** `Skill tool` · `AskUserQuestion` · `Co-Authored-By` · `Generated with [Claude Code]` · backticked Claude tool names (`` `Grep` ``, `` `Glob` ``, `` `WebFetch` ``, `` `TodoWrite` ``) and tool parameters · `.claude/`, which covers `~/.claude/` · `harness`

**Warn if found in `AGENTS.md`:** `subagent` · `slash command` · `Claude Code` — legitimate when naming what does *not* apply. Review each.

**Error if found in either file:** a model id or a `model:` directive outside the marked tier region. **Warn:** a bare model name there — a warning because such names double as ordinary words. Both are checked on every line outside the region, the platform section and portability lines included. The validator carries the patterns, which cover the Claude family only; other providers' names are too close to common words to match safely, so the rule holds for them without a check.

**Error if found in `CLAUDE.md`:** "read the `SKILL.md` and follow it" as the skill-invocation instruction, checked in the platform section too.

**Warn if found in `CLAUDE.md`:** `your runtime` · `sub-run` — mirror phrasing where Claude Code has a concrete name.

**Always allowed in both:** the words `CLAUDE.md`, `AGENTS.md`, `Codex`, `Cursor`. A line that mentions the mirror, or names Claude Code alongside another runtime, is discussing portability and is scanned for model names only.

**Where the scan looks:** everything except the marked regions and the one platform-specific section, apart from the two checks above that say they reach into it. Text after that section is scanned like the rest.

## Sync direction

`CLAUDE.md` → `AGENTS.md`. A change that arrived only in `AGENTS.md` is ported back to `CLAUDE.md` first, then re-derived forward. Two sources of truth is the failure this whole design exists to prevent.
