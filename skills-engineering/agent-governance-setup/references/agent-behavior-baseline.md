# Agent Behavior Baseline

The behavior sections both governance files carry. Written here in mirror-safe prose: where a mechanism is platform-specific, both phrasings are given.

Inline these as **prose rules**, not as skill invocations. "Activate the karpathy-guidelines skill" works in one runtime and fails silently in every other — and the rules are four short paragraphs, so pointing at them costs more than stating them.

## Think before coding

State assumptions explicitly. Ask when the answer changes what gets built and the repo cannot answer it; otherwise state the assumption and continue. Interpretations that lead to different results → present them, do not pick silently. A simpler approach exists → say so.

The scoping matters. An unscoped "if uncertain, ask" makes a capable agent stop for questions the repo already answers, and each stop costs the maintainer a turn.

## Simplicity first

Write the minimum code that solves the problem. No speculative features, no single-use abstractions, no unrequested flexibility, no error handling for impossible scenarios. If 200 lines could be 50, write 50.

Order of preference: **YAGNI → KISS → DRY.**

## Surgical changes

Every changed line traces to the request. Do not improve adjacent code, do not refactor what is not broken, match existing style even where you would do it differently. Clean up orphans *your* change created; mention pre-existing dead code rather than deleting it.

## Verifiable success criteria

Define how the change will be checked before writing it, then verify. For multi-step work, state the plan as steps each carrying its own check:

```
1. [Step] → verify: [check]
2. [Step] → verify: [check]
```

Weak criteria ("make it work") force constant clarification. Strong ones let the agent loop on its own.

## Context discipline — non-negotiable

Context is scarce; flooding it causes thrashing — more searches, more noise, wrong or stuck.

- **Bounded search.** Aim for about 50 matches per search; past that the answer is buried. More → refine: narrower path, narrower file glob, sharper pattern, result limit, rather than read further.
- **Bounded reads.** Read what the task needs: a file of a few hundred lines in one go, a larger one in windows around the part you need. Track line numbers as you read — editing lines 47–52 means referencing 47–52, not re-reading the file to count.
- **Don't re-read a file already in context**, unless it changed on disk or the context was compacted since you read it.
- **Lint/typecheck after each batch of related edits**, one narrow run rather than one per edit. Fix a syntax error before anything else, not after tests fail and ten steps are burned.

The numbers are guidance with a reason, not hard caps. Fixed caps written for weaker models made stronger ones read a 250-line file in three calls and refuse a re-read after their context had been compacted; state the reason and the agent sizes the read itself.

**[Claude Code]** name the tools: `Grep`/`Glob` for search, `Read` with `offset`/`limit` for windows, use the line numbers `Read` prepends, prefer `Read`/`Grep`/`Glob` over `cat`/`sed`/`find`. Section title: **Token discipline**.

**[Other runtimes]** state the same guidance against "search output" and "file reading", and prefer purpose-built tooling over shell text utilities where the runtime offers it. Section title: **Context discipline**.

## Delegation — off by default

**Default: no delegation.** Keep work in the main context; every handoff drops detail and costs context. A task being broad, touching many files, or finishing faster in parallel is not a reason to delegate.

**Two cases earn a sub-run:**

- **Reconnaissance, no approval needed.** A large mechanical sweep, or a broad and unknown file surface needing more than about ten files at once: **one** sub-run on the cheapest capable tier, returning only a distilled brief — paths, line ranges, specific facts. It **locates, collects, extracts. It never synthesises.**
- **Anything else, only with the maintainer's yes.** The main use is a fresh reviewer for finished work: a run that did not write the change sees what the author no longer can. The agent says what it wants to delegate and why, asks, and delegates after the maintainer approves.

**A specific role, never a generic one.** A generic sub-run inherits no focus and returns generic work. Use the named agent or role built for the task. If none fits, ask the maintainer which to use, or do the work in the main context.

**Lowest tier and effort that fits, named on every delegation.** The maintainer chose the main agent's model; the sub-run's is the agent's choice, so it is stated where the maintainer can see it.

Root-cause analysis, design, integration, edits and decisions stay with the main agent. Surface already small and knowable → read it directly instead of delegating.

**One at a time.** Never run sub-runs concurrently unless the maintainer explicitly asks and it is genuinely necessary. Sequential wins.

Scope every delegated prompt: task, files to read, files it may modify, acceptance criteria, constraints, where to write its report. **Never pass full conversation history** — summarise only what the subtask needs.

**[Claude Code]** call them subagents, ask through `AskUserQuestion`, point at the cheapest tier in the marked model-tier region rather than naming a model in prose, name the agent types available, say that the generic agent type is never used, and state explicitly that this **overrides** any parallel-work guidance in the user-level rules files — otherwise those rules win against vague prose.

**[Other runtimes]** call them sub-runs or delegated runs, ask in chat and wait for a yes, allow a narrow role written for the task where the runtime has no named agents, phrase the tier as "the cheapest capable model your runtime offers", and state the sequential rule directly with no rules-file path.

Tier routing detail: `model-routing-roster.md`.

## Right-size the ceremony, never skip it

Plan → implement → test → review, update-log entries, and docs sync stay **mandatory**. What scales is their *depth*, not their existence. A one-line fix earns an update-log entry with a terse inline plan; a real feature warrants the full chain. Precision comes from *doing* each step, not from spending maximum tokens on it.

"Test" here means the rung of the ladder that fits the change, not the full suite every time; the ladder lives in the pair's **Verify, commit, clean up** section. Detail: `verification-commit-and-cleanup.md`.

This paragraph matters more than it looks. Without it, "be token-efficient" gets read as permission to skip the plan, skip the log, and skip the review — which is how a project loses its decision trail while appearing disciplined.

## Never weaken a check

Never hide or weaken a failing lint, typecheck, build, test, or validator to make it pass. Fix the cause, or raise the rule as a deliberate change.

## Reporting style

When a task is done, say in simple words what changed and what was checked, with a short example where it makes the point clearer. List unresolved questions at the end. State what was skipped and why, rather than reporting partial work as complete.

The pair carries this as **Plain final answers** under *Think before coding*. Telegraphic, grammar-dropping reports save a few tokens and cost the maintainer a re-read; the terse style is kept only for update-log entries, where the reader is a later agent.
