# AGENTS.md

Governing instructions for AI coding agents in this repo. This mirrors `CLAUDE.md`, which carries the same rules plus Claude Code-specific mechanics. **Any change to one must be mirrored in the other.**

## What this repo is

A personal library of engineering skills — the standing operating procedure for working with agentic tools. It **produces skills**; other projects consume them. It is explicitly **not** application code, not a product, and not an install target: nothing here is copied into another project's agent-config folder from this repo.

Read before non-trivial work — do not re-derive what these already decide:

| Doc | Owns |
| --- | --- |
| `skills-engineering/INDEX.md` | which skills exist and what each covers |
| `update-logs/README.md` | log format, end-of-session notes, session-start protocol |
| `INDEX.md` | where everything lives |

## The one rule everything serves

**Every skill here must work on more than one runtime.** Claude Code, Codex, Cursor and the rest all read this material, and a skill that assumes one of them breaks silently on the others.

Two failure directions, both real. Write a runtime-specific mechanic as though universal — a tool name, a slash command, a model directive — and it instructs a runtime that has no such thing, producing a failed call or an invented one. Overcorrect into total vagueness and a runtime with genuinely useful tooling stops reaching for it. The fix for both is the same: state the rule neutrally, then mark the mechanics for the runtime they belong to.

## Think before coding

State assumptions explicitly. Ask when the answer changes what gets built and the repo cannot answer it; otherwise state the assumption and continue. Interpretations that lead to different results → present them, do not pick silently. Simpler approach exists → say so.

Write the minimum that solves the problem. No speculative features, no single-use abstractions, no unrequested flexibility, no error handling for impossible scenarios. If 200 lines could be 50, write 50.

**Surgical changes.** Every changed line traces to the request. Do not improve adjacent code, do not refactor what is not broken, match existing style. Clean up orphans *your* change created; mention pre-existing dead code rather than deleting it.

**Verifiable success criteria.** Define how the change will be checked before writing it, then verify. For multi-step work, state the plan as steps each with its own check.

**Plain final answers.** When a task is done, say in simple words what changed and what was checked, with a short example where it makes the point clearer. Say what was skipped and why.

## Context discipline (non-negotiable)

Context is scarce; flooding it causes thrashing — more searches, more noise, wrong or stuck.

- **Bounded search.** Aim for about 50 matches per search; past that the answer is buried. More → refine the query (narrower path, narrower file glob, sharper pattern, result limit) rather than read further.
- **Bounded reads.** Read what the task needs: a file of a few hundred lines in one go, a larger one in windows around the part you need. Track line numbers as you read — editing lines 47–52 means referencing 47–52, not re-reading the file to count.
- **Don't re-read a file already in context**, unless it changed on disk or the context was compacted since you read it.
- **Validate after each batch of related edits**, once rather than once per edit. For a skill, that is the skill validator; for a script, run it. Fix a syntax error before anything else, not after ten steps are burned.

## Delegation

**Default: no delegation.** Keep work in the main context; every handoff drops detail and costs context. A task being broad, touching many files, or finishing faster in parallel is not a reason to delegate.

**Two cases earn a sub-run:**

- **Reconnaissance, no approval needed.** A large mechanical sweep, or a broad/unknown file surface needing more than about ten files at once: **one** sub-run on the cheapest capable model your runtime offers, returning only a distilled brief — paths, line ranges, specific facts. It **locates, collects, extracts**; it never synthesises. Surface already small and knowable → read it directly.
- **Anything else, only with the maintainer's yes.** The main use is a fresh reviewer for finished work: a run that did not write the change sees what you no longer can. Say what you want to delegate and why, ask the maintainer in chat, and delegate after they approve.

**Delegate to a specific role, never a generic one.** Use the named agent or role your runtime offers for the task, or give the sub-run one narrow role written for it. If none fits, ask the maintainer which to use, or do the work yourself.

Root-cause analysis, design, integration, edits and decisions stay with the main agent.

**One at a time.** Never run delegated sub-runs concurrently unless the maintainer explicitly asks and it is genuinely necessary. Sequential wins here, and this file overrides any standing guidance of yours that encourages parallel work.

Scope every delegated prompt explicitly: task, files to read, files it may modify, acceptance criteria, constraints, and where to write its report (`plans/reports/`). Never pass full conversation history — summarise only what the subtask needs.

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

Plan → implement → test → review, update-log entries, and docs sync stay **mandatory**. What scales is their *depth*, not their existence. A one-line fix earns an update-log entry with a terse inline plan; a real feature warrants the full chain. How much to test at each step is set in *Verify, commit, clean up*. Precision comes from *doing* each step, not from spending maximum effort on it.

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

## Git

**Conventional commits. No AI references of any kind** — no tool attribution in commit messages, no generated-by lines in PR bodies, no co-author trailers naming an AI. **If your runtime adds any of these by default, suppress it.**

Never commit secrets, tokens, keys, or personal data. Local agent-tool state stays untracked, while repo-level agent rules are tracked deliberately so they travel with the repo. No lockfile — this repo has no dependencies. Commit locally when a coherent unit is done and the full check passes; never push unless asked.

## Working in this repo

- Markdown belongs in `skills-engineering/**` (skill content), `plans/`, or `docs/`. `CLAUDE.md`, `AGENTS.md`, `INDEX.md` and `update-logs/**` are the standing exceptions.
- Reports: `plans/reports/{type}-{YYMMDD-HHMM}-{slug}.md`
- Skills live in `skills-engineering/<skill-name>/` only. Never write one into a runtime's agent-config folder — this repo is the source, not an install target.
- Every skill declares its scope ("handles X, does **not** handle Y") and carries a security policy.
- `SKILL.md` under 300 lines; each reference under 300. Detail is delegated to a reference, never accumulated in `SKILL.md`.
- Scripts: Python 3 standard library only, no dependencies, kebab-case filenames, `--json` wherever output is machine-read.
- **Model names appear in exactly one roster reference and one marked region — never in prose.** Names go stale faster than the rules around them.

## Runtime notes
<!-- platform-specific -->

- Activate a skill by reading its `SKILL.md` and following it. There is no skill tool and no slash commands here.
- For a structured choice, present numbered options in chat, one question per turn, and wait for the answer before continuing.
- Prefer purpose-built file-reading and search tooling over shell text utilities where your runtime offers it.
- Exclude dependency directories (`node_modules/`, `vendor/`) from every search.
