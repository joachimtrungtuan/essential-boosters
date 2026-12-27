# Verification, Commits and Cleanup

How to fill the **Verify, commit, clean up** section of the governance pair, and the opt-in enforcement files that back it. Load this when filling that section in init, backfilling it in update, or installing any file from `assets/enforcement/`.

## What the section prevents

Three habits waste the maintainer's machine and their review time:

- **Over-testing.** Running the whole suite after every small edit. The suite answers "is the project still whole?", which is only worth asking when a unit of work is finished.
- **Building to look.** Rendering a video or running a production build just to see whether one thing looks right, when a preview would show it in seconds.
- **Litter.** Leaving intermediate files and caches behind, or worse, "cleaning up" something the maintainer made.

The section fixes each with one rule: match the check to the change, look through the cheapest view, delete only what you can prove you created.

## Filling `{{CHECK_COMMANDS}}`

Give the real command for each rung of the ladder. Read them from the project: the scripts in `package.json`, a `Makefile`, `pyproject.toml`, the CI config. Never invent a command; if a rung has no command yet, say so in the file rather than guessing.

| Rung | What to write | Shape of the answer |
| --- | --- | --- |
| One unit | how to run a single test file or test name | "one file: `<test runner> <path>`" |
| Two connected parts | how to run one integration test | "one integration test: `<runner> <path>`" |
| Before a commit | the full suite, plus build/lint/typecheck if the project has them | "full: `<test>` then `<build>`" |

**Worked example, a React site.** The agent changes one button component. It runs that component's test file only. Later it wires the button to the cart: it runs the one integration test that covers button and cart. When the whole "add to cart" feature works, it runs the full suite and the build once, then commits. Three runs in total, where the old habit produced a full run after each of a dozen edits.

The fourth row of the table, risky work, is the deliberate escape hatch: a migration, an auth change, or a bug that is hard to reproduce gets as much checking as it needs. Keep that row; without it the ladder reads as a cap on care.

## Filling `{{CHEAP_CHECKS}}`

Name the cheap view and the expensive step it replaces, per stack. Ask the maintainer which views they actually use.

| Stack | Cheap view | Expensive step, run once at the end or on request |
| --- | --- | --- |
| Web app | the running dev server, one page | a production build |
| Programmatic video (Remotion and similar) | the studio preview, or one still frame at the moment in question | a full render |
| Mobile | the running simulator with hot reload | a release build |
| Docs site | the local preview of one page | a full site build |
| Data pipeline | a small sample of the input | the full run |

**Worked example, a Remotion project.** The agent adjusts a title animation. It checks the timing values in code and, where it can see images, one still frame at the peak of the motion. It does not render the video. Whether motion *feels* right is the maintainer's call in the preview, so the agent says what to look at and at which second. The full render happens once, when the maintainer asks for the output.

Two things follow from this and are worth writing into the project's line when they apply: an agent cannot judge motion from a rendered file any better than from a still, so re-rendering buys nothing; and a dev server or preview the agent starts must be stopped when the task ends.

## Commits

The default the pair states:

- The agent commits **locally, on its own**, when one coherent unit works (a feature, a fix, a refactor) and the full suite passes. Small related edits are batched into that commit.
- It **never pushes** unless asked.
- "Hold commits" pauses the full suite and build as well, because their only job was to guard the commit. The narrow check for the thing just changed still runs, so the agent never works blind. Both resume when the maintainer says the work is final.

This is a default. If the maintainer wants commits only on request, or a different cadence, write their rule instead and keep the test ladder.

This default is about work done under the governance files. A run of this skill itself still never commits; see the approval gates in `SKILL.md`.

## Cleanup: three kinds of file

Deletion is decided by **where a file came from**, never by what its name looks like.

| Kind | Example | Rule |
| --- | --- | --- |
| Agent scratch | a throwaway script, a captured log, a test fixture made to try something | Written to the scratch folder. Deleted before each commit and at the end of the task. |
| Regenerable tool cache | a bundler or framework cache, a test-runner cache, compiled bytecode | Cleared only when its path is on the project's approved cache list. |
| Everything else | the maintainer's notes, exports, drafts, any untracked file the agent cannot place | Never deleted. Listed, and the maintainer is asked. |

Never cleaned, whatever the request sounds like: installed dependencies (`node_modules/`, a virtualenv), and output the maintainer asked for (a rendered video, a built release). No glob deletes and no `git clean`: both delete by pattern, and a pattern cannot tell the agent's file from the maintainer's.

### `{{SCRATCH_PATH}}`

Default `.agent-scratch/`. It is ignored by git (the ignore baseline carries the line), so scratch never reaches a commit. If the project already has a temp folder convention, use that and update `scratch_dir` in the config below.

### `{{CACHE_PATHS}}`

Build the list from the stack that is actually present, show it to the maintainer, and write only what they approve. Starting points:

| Evidence | Candidate cache paths |
| --- | --- |
| Next.js | `.next/cache` |
| Bundlers and tools that cache under dependencies | `node_modules/.cache`, `node_modules/.vite` |
| Turborepo | `.turbo` |
| Parcel | `.parcel-cache` |
| Python | `.pytest_cache`, `.mypy_cache`, `.ruff_cache` |

A cache path is a *sub-folder that the tool rebuilds by itself*. If deleting it would force a reinstall or lose work, it is not a cache. Write "none" when nothing qualifies.

## Enforcement hooks (opt-in, per project)

Prose rules are followed most of the time. These files make them hold every time. They are installed in the project, never in user-level settings: the hooks then travel with the repo, and a project that did not choose them is not bound by them. They are separate files, never pasted into a governance file.

| File in `assets/enforcement/` | What it does | Works on |
| --- | --- | --- |
| `subagent-guard.py` | denies a generic or unnamed subagent; lets reconnaissance agents pass; asks the maintainer before any other spawn | **[Claude Code]** |
| `record-agent-file.py` | records each file the agent creates in `<scratch>/manifest.txt` | **[Claude Code]** |
| `commit-gate.py` | when the agent runs `git commit`, runs the `full_suite` commands first; a failure stops the commit and returns the output | **[Claude Code]** |
| `claude-settings.snippet.json` | registers the three hooks above, plus a permission rule that asks before an expensive command | **[Claude Code]** |
| `agent-cleanup.py` | deletes manifest-listed scratch; with `--caches`, clears the approved cache list | every runtime (plain script) |
| `pre-commit` | the commit gate as a plain git hook | **[Other runtimes]**, and people |
| `agent-workflow.template.json` | the one config all of them read | every runtime |

### Check and install

Every mode of the skill runs the check, because hooks go stale in two ways: the skill ships a newer script, or the project changes its commands.

```bash
python3 scripts/install-enforcement.py <project-root>            # read-only report
python3 scripts/install-enforcement.py <project-root> --install  # add what is missing
python3 scripts/install-enforcement.py <project-root> --update   # also replace files that differ
```

The script copies the hook scripts to `.claude/hooks/`, merges the hook entries into `.claude/settings.json`, and creates `.agent-workflow.json` from the template when there is none. It also merges four `permissions.ask` rules, for `.agent-workflow.json`, `.claude/hooks/**`, `.claude/settings.json` and `.claude/settings.local.json`: the commit gate runs the config's commands without a prompt, so an edit to the config, to a hook script, or to the settings that register them must be confirmed by the maintainer. For the same reason it adds one rule per project file that a `full_suite` command names, such as `scripts/check.py` in `python3 scripts/check.py .`: whoever edits that file decides what passes. It stops without writing when any target is a symlink or sits behind one. It merges and never replaces: existing hooks and permissions stay, an entry is added only when nothing already runs that script, and an existing config file is left alone. Ask the maintainer before `--install` or `--update`; for a file reported as "differs", show the diff first, since the difference may be their own edit.

After an install, by hand:

1. Fill `.agent-workflow.json`: `full_suite` (the same commands as the last rung of the ladder), `scratch_dir`, `caches` (the approved list, identical to `{{CACHE_PATHS}}`), and `generic_agents` / `recon_agents` (the agent names this project really has). Then run `--install` again: only now can it see which files `full_suite` names and add their ask rules. Do the same whenever `full_suite` changes; a rule for a file no longer named is left for the maintainer to remove.
2. Add one `permissions.ask` rule per expensive command from `{{CHEAP_CHECKS}}` to `.claude/settings.json`, in the form the snippet shows. The installer does not write these: they differ per project.
3. Make sure git tracks `.claude/settings.json`, `.claude/hooks/` and `.agent-workflow.json`, so the hooks reach every clone. If the ignore file excludes the whole `.claude/` folder, add exceptions for those two paths.
4. Run `agent-cleanup.py --dry-run` once and show the maintainer the output, then confirm that a generic spawn is refused and a reviewer spawn asks.

**[Other runtimes]** have no equivalent hook surface. Copy `pre-commit` to the repository's git hooks folder, marked executable (if one exists already, stop and ask), and run `agent-cleanup.py` by path. The spawn rule and the scratch rule stand as prose, and the agent keeps the manifest by hand: one project-relative path per line in `<scratch>/manifest.txt` for each file it creates. Install `commit-gate.py` or `pre-commit`, not both, or the suite runs twice.

### Limits to tell the maintainer

- The ask rule covers only files named by path in `full_suite`. `npm test` or `pytest` names none, nor does a path reached through `cd`, `sh -c` or a variable; the installer prints a `note` for each such command (it does not fail the check), so add a rule by hand where one script decides the verdict. Files that a named script loads are not covered, and get no note. A shell command that runs a program to rewrite the file can also get past the rule.
- The manifest hook sees files created through the agent's file-writing tool. A file created by a shell command is not recorded, so the cleanup script leaves it alone and reports it if it sits in the scratch folder. That errs toward keeping, on purpose.
- A manifest entry outside the scratch folder is never deleted: it is probably real work. It is reported until git tracks it.
- The cleanup script refuses a cache path that is a dependency folder, lies in or around the repository's own git folder, holds files git tracks, is a symlink, or leaves the project.
- The four `permissions.ask` rules cover the agent's file-editing tools. A shell command can still rewrite `.agent-workflow.json` without that prompt, so the maintainer reads a diff of that file as they would a diff of a build script.
- A config file that exists but is not valid JSON stops every agent commit until it is fixed; a missing one lets commits through.
- The commit gate recognises `git commit` behind options, paths and `sh -c`. It does not see a git alias for commit. Its hook entry carries no `if` filter on purpose: the script itself decides, so a commit behind a path or a wrapper still reaches it.
- The gate runs the suite before the shell command starts. In a chained command such as `edit && git add . && git commit`, the earlier parts run after the check, so the agent commits as a command of its own. Where that must be enforced, not just asked, use the plain-git `pre-commit` hook instead, which runs at commit time.
- The suite runs the project's own tests and scripts, which the agent can edit. The permission rules guard the list of commands, not the code those commands run; that is true of any test gate.
- `commit-gate.py` gates the agent's commits only; a commit the maintainer makes in their own terminal is not checked. `git commit --no-verify` skips the plain-git `pre-commit` hook. That switch belongs to the maintainer; the agent does not use it.
- The hook matcher is best-effort on unusual shell syntax, so the commit gate backs the prose rule and does not replace it.
- The config is read as data. A hook never executes anything from it except the `full_suite` commands, which the maintainer wrote and approved.

## Translation notes for the pair

The section is identical in both files: it names no tool. Only the surrounding mechanics differ.

**[Claude Code]** the Claude-specifics section names the installed hooks, so a blocked spawn or a permission prompt is understood rather than worked around.

**[Other runtimes]** state the behavior with no mechanism: ask before delegating, keep the manifest, run the full suite before committing.
