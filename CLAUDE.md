# CLAUDE.md

Governing instructions for Claude Code in this repo. `AGENTS.md` mirrors this for other agents — **any change here must be mirrored there**, minus Claude-specific mechanics.

## What this repo is

A personal library of engineering skills — the standing operating procedure for working with agentic tools. It **produces skills**; other projects consume them. It is explicitly **not** application code, not a product, and not an install target: nothing here is written into another project's `.claude/` folder from this repo.

Read before non-trivial work — do not re-derive what these already decide:

| Doc | Owns |
| --- | --- |
| `skills-engineering/INDEX.md` | which skills exist and what each covers |
| `update-logs/README.md` | log format, end-of-session notes, session-start protocol |
| `INDEX.md` | where everything lives |

## The one rule everything serves

**Every skill here must work on a runtime that is not Claude Code.** Claude Code, Codex, Cursor and the rest all read this material, and a skill that assumes one of them breaks silently on the others.

Two failure directions, both real. Write a Claude-only mechanic as though universal — a tool name, a slash command, a `model:` directive — and it instructs a runtime that has no such thing, producing a failed call or an invented one. Overcorrect into runtime-neutral vagueness and Claude Code stops using the concrete tools it actually has. The fix for both is the same: state the rule platform-neutrally, then mark the mechanics **[Claude Code]** or **[Other runtimes]**.

## Think before coding

State assumptions explicitly. Ask when the answer changes what gets built and the repo cannot answer it; otherwise state the assumption and continue. Interpretations that lead to different results → present them, do not pick silently. Simpler approach exists → say so.

Write the minimum that solves the problem. No speculative features, no single-use abstractions, no unrequested flexibility, no error handling for impossible scenarios. If 200 lines could be 50, write 50.

**Surgical changes.** Every changed line traces to the request. Do not improve adjacent code, do not refactor what is not broken, match existing style. Clean up orphans *your* change created; mention pre-existing dead code rather than deleting it.

**Verifiable success criteria.** Define how the change will be checked before writing it, then verify. For multi-step work, state the plan as steps each with its own check.

**Plain final answers.** When a task is done, say in simple words what changed and what was checked, with a short example where it makes the point clearer. Say what was skipped and why.

## Token discipline (non-negotiable)

Context is scarce; flooding it causes thrashing — more searches, more noise, wrong or stuck.

- **Bounded search.** Aim for about 50 matches from `Grep`/`Glob`; past that the answer is buried. More → refine (scope `path` or `glob`, `head_limit`, sharper pattern) rather than read further.
- **Bounded reads.** Read what the task needs: a file of a few hundred lines in one call, a larger one in windows around the part you need via `Read` `offset`/`limit`. Use the line numbers `Read` prepends — editing lines 47–52 means referencing 47–52, not re-reading to count.
- **Don't re-read a file already in context**, unless it changed on disk or the context was compacted since you read it.
- **Validate after each batch of related edits**, once rather than once per edit. For a skill, that is the skill validator; for a script, run it. Fix a syntax error before anything else, not after ten steps are burned.

## Subagents

**Default: no subagent.** Keep work in the main context; every handoff drops detail and costs tokens. A task being broad, touching many files, or finishing faster in parallel is not a reason to delegate.

**Two cases earn one:**

- **Reconnaissance, no approval needed.** A large mechanical sweep, or a broad/unknown file surface needing >10 files at once: **one** agent on the cheapest tier, returning only a distilled brief — paths, line ranges, specific facts. It **locates, collects, extracts**; it never synthesises. Surface already small and knowable → read it directly.
- **Anything else, only with the maintainer's yes.** The main use is a fresh reviewer for finished work: an agent that did not write the change sees what you no longer can. Say what you want to delegate and why, ask with `AskUserQuestion`, and spawn after they approve.

**Spawn a specific agent, never a generic one.** Pick the named agent type built for the task. If none fits, ask the maintainer which to use, or do the work yourself.

Root-cause analysis, design, integration, edits and decisions stay with the main agent.

**One at a time.** Never run subagents concurrently unless the maintainer explicitly asks and it is genuinely necessary. `~/.claude/rules/orchestration-protocol.md` describes parallel subagent work; **this file overrides it** — sequential only here.

Scope every subagent prompt: task, files to read, files it may modify, acceptance criteria, constraints, reports path (`plans/reports/`). Never pass full conversation history — summarise only what the subtask needs.

### Model tiers

Cheapest tier locates, collects, extracts. Top tier reasons, designs, decides, writes, reviews. Use the lowest tier and effort that fits the task, and name both each time you delegate.

<!-- BEGIN model-tiers -->
| Task class | Effort | Claude | Codex |
| --- | --- | --- | --- |
| Locate, collect, extract | low | Haiku | Luna |
| Bounded implementation | medium | Sonnet | Terra |
| Reason, design, decide, write, review | high | Opus (Fable for the hardest calls) | Sol |
<!-- END model-tiers -->

## Right-size the ceremony, never skip it

Plan → implement → test → review, update-log entries, and docs sync stay **mandatory**. What scales is their *depth*, not their existence. A one-line fix earns an update-log entry with a terse inline plan; a real feature warrants the full chain. How much to test at each step is set in *Verify, commit, clean up*. Precision comes from *doing* each step, not from spending maximum tokens on it.

## Verify, commit, clean up

Checks cost machine time and review tokens, so match the check to the change and run it once.

| Change | Check |
| --- | --- |
| One unit (a script, a reference, a template) | run that script, or re-read that file's own claims against its source |
| Two parts that talk to each other | the one check that joins them, e.g. the validator against the template it reads |
| A finished unit of work, about to be committed | the full check, once |
| Risky or hard to reproduce | as much as it needs |

Do not re-run passing checks, benchmark, or compare old and new unless asked. The full check here is `python3 skills-engineering/agent-governance-setup/scripts/verify-governance.py .` plus a run of every script the change touched.

**Look before you build.** Use the cheapest view that answers the question: run a changed script against a throwaway folder, not against a real project. This repo has no build or render step.

**Commits.** Commit locally, without being asked, when one coherent unit works (a feature, a fix, a refactor) and the full check passes. Batch small related edits into that one commit. Never push unless asked. If the maintainer says to hold commits, the full check waits too, while the narrow check for what you just changed still runs; resume both when they say the work is final.

**Scratch and caches.** Write intermediate files to `.agent-scratch/`. Before each commit and at the end of a task, delete the files you created. Regenerable tool caches may be cleared only from this list: none. Never clear installed dependencies or output the maintainer asked for. Anything you did not create this session, or cannot place, is the maintainer's: leave it, list it, ask.

## Keep `INDEX.md` current — non-negotiable

`INDEX.md` is the map every session reads before touching the tree. **Update it in the same change** that adds, moves, renames or deletes anything it lists. A stale index routes the next session to a path that no longer exists, costing more than the map ever saved.

It maps **location only**. Never copy content into it — link to the authoritative file, or you have created a second source of truth to drift. Folders with 5+ children or any subfolder carry their own `INDEX.md`; read the nearest one before exploring a folder. A folder containing a `SKILL.md` is exempt — that file is already its wayfinder.

## Update logs — non-negotiable

Before or immediately after any non-trivial change, add an entry at `update-logs/YYYY-MM-DD/NN-short-slug.md` — **a numbered file inside a folder named for today's date**, `NN` zero-padded and incrementing within that date. Create today's folder if it does not exist. Non-trivial = structural or architectural decision, rule change, file split, tooling pick, scope interpretation, maintainer clarification, version bump, rollback. Trivial edits — typos, formatting, comment wording — need no entry.

Each entry states **what changed**, **why**, **what alternative was considered**, and any **follow-ups**. Grammar may be sacrificed for concision. Format: `update-logs/README.md`.

**End-of-session notes are triggered, not automatic** — only when the maintainer asks, or when a large uncovered span of work reaches a natural stop. One note covers the whole span since the last one, never one per task.

**Session start:** read the most recent end-of-session note; **if none exists, fall back to the most recent numbered entry** — mid-project sessions usually have no note and that is normal. Surface a one-line orientation; do not silently execute the pickup pointer. Once per session, not per task. Full protocol: `update-logs/README.md`.

## Git — your defaults are wrong here

Your harness instructions say to end commit messages with a `Co-Authored-By: Claude` trailer and PR bodies with a "Generated with Claude Code" line. **This project forbids both. This file overrides your harness default. Omit both.**

Conventional commits, no AI references. Never commit secrets, tokens, keys, or personal data. `.agentkit/` and local `.claude/` state stay untracked, while `.claude/rules/` is tracked deliberately so repo-level rules travel with the repo. No lockfile — this repo has no dependencies. Commit locally when a coherent unit is done and the full check passes; never push unless asked.

## Working in this repo

- Markdown belongs in `skills-engineering/**` (skill content), `plans/`, or `docs/`. `CLAUDE.md`, `AGENTS.md`, `INDEX.md` and `update-logs/**` are the standing exceptions.
- Reports: `plans/reports/{type}-{YYMMDD-HHMM}-{slug}.md`
- Skills live in `skills-engineering/<skill-name>/` only. Never write one into `.claude/` — this repo is the source, not an install target.
- Every skill declares its scope ("handles X, does **not** handle Y") and carries a security policy.
- `SKILL.md` under 300 lines; each reference under 300. Detail is delegated to a reference, never accumulated in `SKILL.md`.
- Scripts: Python 3 standard library only, no dependencies, kebab-case filenames, `--json` wherever output is machine-read.
- **Model names appear in exactly one roster reference and one marked region — never in prose.** Names go stale faster than the rules around them.

## Claude Code specifics
<!-- platform-specific -->

- Invoke skills with the Skill tool when the task matches one; do not guess skill names.
- Use `AskUserQuestion` for structured choices — 1–4 questions, 2–4 options each.
- Prefer `Read`/`Grep`/`Glob` over shell equivalents (`cat`, `sed`, `find`).
- Independent tool calls go in one block; dependent ones must wait.
- A `PreToolUse:Bash` hook blocks commands that name `.git` or `node_modules` paths. Filter with `| grep -v` instead of naming the pattern in the command.
- User-level rules in `~/.claude/rules/` apply except where this file overrides them.
