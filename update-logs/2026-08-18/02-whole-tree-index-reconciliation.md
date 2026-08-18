# 02 — index reconciliation covers the whole tree, not just the root

**What:** `check_index_coverage` in `verify-governance.py` now walks every index reachable
through the mapped chain instead of inspecting the root only. SKILL.md mode 2 step 3 and the
reconciliation algorithm in `index-wayfinder-protocol.md` both say explicitly that update mode
regenerates the root index *and* every nested one.

**Why:** the maintainer asked whether update mode updates the nested indexes too. Probing rather
than assuming found it half-true. The regeneration algorithm already walked the whole tree, but
the wording ("regenerate the index layer") could be read as root-only, and — the real defect —
the validator only ever checked root coverage. An unmapped folder one level down was reported
clean. Update mode would have consulted the validator, been told the map was fine, and left
stale nested indexes in place.

**Two checks each assuming the other had it.** `check_nested_index` skips unmapped folders with
the comment "not mapped — index-coverage owns that finding". Coverage did not own it below level
one. The nested check was written against the coverage check's intended contract rather than its
actual behavior; nothing failed loudly because both individually passed.

**Also added:** reconciliation now deletes an index when its folder drops below the threshold and
folds the entries back into the parent. The algorithm only ever added before, so the index layer
could grow but never shrink — accumulating three-line index files is the litter the threshold
exists to prevent.

**Stated, not just implied:** the validator writes nothing. It reports drift at every level;
creating and editing indexes is the agent's work. An "Owns" phrase is a judgment call, and a
generator would flatten every one into a filename — which is why this stays a reporting tool.

**Alternative considered:** having the script write the indexes, so update mode is one command.
Rejected for that reason. A machine-written map that names each file after itself is a map that
costs upkeep and returns nothing.

**Verification:** probe folder at root warns (as before); probe folder inside `skills-engineering/`
now warns too. No regression on the reference projects — Design System Storybook still 0 errors
with its five coverage warnings all pre-existing and root-level, AI Udemy Course still 4 errors,
AI Presentation still 5. This repo: 0 errors, 1 reviewed warning.

**Follow-ups:** unchanged from entry 01 — Google and DeepSeek roster columns still unfilled;
`sync` and `audit` still unexercised on a real change. `update` is now partially exercised
through its detection path, but has still never regenerated a real restructure.
