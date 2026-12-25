# AGENTS.md

Governing instructions for AI coding agents in this repo. This mirrors `CLAUDE.md`, which carries the same rules plus Claude Code-specific mechanics. **Any change to one must be mirrored in the other.**

## What this repo is

{{WHAT_THIS_IS — identical to CLAUDE.md.}}

Read before non-trivial work — do not re-derive what these already decide:

| Doc | Owns |
| --- | --- |
{{DOC_OWNERSHIP_ROWS — identical to CLAUDE.md.}}
| `INDEX.md` | where everything lives |

## The one rule everything serves

{{ONE_RULE — identical to CLAUDE.md. Omit here too if omitted there.}}

## Think before coding

State assumptions explicitly. Ask when the answer changes what gets built and the repo cannot answer it; otherwise state the assumption and continue. Interpretations that lead to different results → present them, do not pick silently. Simpler approach exists → say so.

Write the minimum code that solves the problem. No speculative features, no single-use abstractions, no unrequested flexibility, no error handling for impossible scenarios. If 200 lines could be 50, write 50.

**Surgical changes.** Every changed line traces to the request. Do not improve adjacent code, do not refactor what is not broken, match existing style. Clean up orphans *your* change created; mention pre-existing dead code rather than deleting it.

**Verifiable success criteria.** Define how the change will be checked before writing it, then verify. For multi-step work, state the plan as steps each with its own check.

**Plain final answers.** When a task is done, say in simple words what changed and what was checked, with a short example where it makes the point clearer. Say what was skipped and why.

## Context discipline (non-negotiable)

Context is scarce; flooding it causes thrashing — more searches, more noise, wrong or stuck.

- **Bounded search.** Aim for about 50 matches per search; past that the answer is buried. More → refine the query (narrower path, narrower file glob, sharper pattern, result limit) rather than read further.
- **Bounded reads.** Read what the task needs: a file of a few hundred lines in one go, a larger one in windows around the part you need. Track line numbers as you read — editing lines 47–52 means referencing 47–52, not re-reading the file to count.
- **Don't re-read a file already in context**, unless it changed on disk or the context was compacted since you read it.
- **Lint/typecheck after each batch of related edits**, one narrow run rather than one per edit. Fix a syntax error before anything else, not after tests fail and ten steps are burned.

## Delegation

**Default: no delegation.** Keep work in the main context; every handoff drops detail and costs context. A task being broad, touching many files, or finishing faster in parallel is not a reason to delegate.

**Two cases earn a sub-run:**

- **Reconnaissance, no approval needed.** A large mechanical sweep, or a broad/unknown file surface needing more than about ten files at once: **one** sub-run on the cheapest capable model your runtime offers, returning only a distilled brief — paths, line ranges, specific facts. It **locates, collects, extracts**; it never synthesises. Surface already small and knowable → read it directly.
- **Anything else, only with the maintainer's yes.** The main use is a fresh reviewer for finished work: a run that did not write the change sees what you no longer can. Say what you want to delegate and why, ask the maintainer in chat, and delegate after they approve.

**Delegate to a specific role, never a generic one.** Use the named agent or role your runtime offers for the task, or give the sub-run one narrow role written for it. If none fits, ask the maintainer which to use, or do the work yourself.

Root-cause analysis, design, integration, edits and decisions stay with the main agent.

**One at a time.** Never run delegated sub-runs concurrently unless the maintainer explicitly asks and it is genuinely necessary. Sequential wins.

Scope every delegated prompt explicitly: task, files to read, files it may modify, acceptance criteria, constraints, and where to write its report ({{REPORTS_PATH}}). Never pass full conversation history — summarise only what the subtask needs.

### Model tiers

Cheapest tier locates, collects, extracts. Top tier reasons, designs, decides, writes, reviews. Use the lowest tier and effort that fits the task, and name both each time you delegate.

<!-- BEGIN model-tiers -->
{{MODEL_TIER_TABLE}}
<!-- END model-tiers -->

## Right-size the ceremony, never skip it

Plan → implement → test → review, update-log entries, and docs sync stay **mandatory**. What scales is their *depth*, not their existence. A one-line fix earns an update-log entry with a terse inline plan; a real feature warrants the full chain. How much to test at each step is set in *Verify, commit, clean up*. Precision comes from *doing* each step, not from spending maximum effort on it.

## Verify, commit, clean up

Checks cost machine time and review tokens, so match the check to the change and run it once.

| Change | Check |
| --- | --- |
| One unit (a component, a function, a style) | its own test, or the narrowest check that covers it |
| Two parts that talk to each other | the integration test between those two parts only |
| A finished unit of work, about to be committed | the full suite and build, once |
| Risky or hard to reproduce (migration, auth, data) | as much as it needs |

Do not re-run passing checks, benchmark, or compare old and new unless asked. {{CHECK_COMMANDS — the project's real command for each row: one test file, one integration test, the full suite and build.}}

**Look before you build.** Use the cheapest view that answers the question: {{CHEAP_CHECKS — e.g. the dev-server preview or one still frame, not a full render or production build.}} Run the expensive step once, at the end or when asked.

**Commits.** Commit locally, without being asked, when one coherent unit works (a feature, a fix, a refactor) and the full suite passes. Batch small related edits into that one commit. Never push unless asked. If the maintainer says to hold commits, the full suite and build wait too, while the narrow check for what you just changed still runs; resume both when they say the work is final.

**Scratch and caches.** Write intermediate files to `{{SCRATCH_PATH}}`. Before each commit and at the end of a task, delete the files you created. Regenerable tool caches may be cleared only from this list: {{CACHE_PATHS — the stack's regenerable cache folders the maintainer approved; "none" if none.}} Never clear installed dependencies or output the maintainer asked for. Anything you did not create this session, or cannot place, is the maintainer's: leave it, list it, ask.

## Keep `INDEX.md` current — non-negotiable

`INDEX.md` is the map every session reads before touching the tree. **Update it in the same change** that adds, moves, renames or deletes anything it lists. A stale index routes the next session to a path that no longer exists, costing more than the map ever saved.

It maps **location only**. Never copy content into it — link to the authoritative file, or you have created a second source of truth to drift. Folders with 5+ children or any subfolder carry their own `INDEX.md`; read the nearest one before exploring a folder.

## Update logs — non-negotiable

Before or immediately after any non-trivial change, add an entry at `update-logs/YYYY-MM-DD/NN-short-slug.md` — **a numbered file inside a folder named for today's date**, `NN` zero-padded and incrementing within that date. Create today's folder if it does not exist. Non-trivial = structural or architectural decision, rule change, file split, tooling pick, scope interpretation, maintainer clarification, version bump, rollback. Trivial edits — typos, formatting, comment wording — need no entry.

Each entry states **what changed**, **why**, **what alternative was considered**, and any **follow-ups**. Grammar may be sacrificed for concision. Format: `update-logs/README.md`.

**End-of-session notes are triggered, not automatic** — only when the maintainer asks, or when a large uncovered span of work reaches a natural stop. One note covers the whole span since the last one, never one per task.

**Session start:** read the most recent end-of-session note; **if none exists, fall back to the most recent numbered entry** — mid-project sessions usually have no note and that is normal. Surface a one-line orientation; do not silently execute the pickup pointer. Once per session, not per task. Full protocol: `update-logs/README.md`.

## Git

**Conventional commits. No AI references of any kind** — no tool attribution in commit messages, no generated-by lines in PR bodies, no co-author trailers naming an AI. **If your runtime adds any of these by default, suppress it.**

{{GIT_SPECIFICS — same content as CLAUDE.md, minus the Claude-default override framing.}} Commit locally when a coherent unit is done and the full suite passes; never push unless asked.

## Working in this repo

- Markdown goes in {{MARKDOWN_LOCATIONS}} only, unless the maintainer asks otherwise. `CLAUDE.md`, `AGENTS.md`, `INDEX.md` and `update-logs/**` are the standing exceptions.
- Reports: {{REPORTS_PATH}}/{type}-{YYMMDD-HHMM}-{slug}.md
{{PROJECT_RULES — identical to CLAUDE.md.}}

## Runtime notes
<!-- platform-specific -->

- Activate a skill by reading its `SKILL.md` and following it. There is no skill tool and no slash commands here.
- For a structured choice, present numbered options in chat, one question per turn, and wait for the answer before continuing.
- Prefer purpose-built file-reading and search tooling over shell text utilities where your runtime offers it.
- Exclude dependency directories (`node_modules/`, `vendor/`) from every search.
