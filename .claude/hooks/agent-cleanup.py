#!/usr/bin/env python3
"""Remove the agent's scratch files and, on request, regenerable tool caches.

Deletes by provenance, never by pattern:

  scratch  a file inside the scratch folder that the manifest lists as created
           by the agent. Anything else in that folder is reported, not deleted.
  caches   only with --caches: paths named in `caches` in `.agent-workflow.json`.
           A path is refused when it is a dependency folder, holds files git
           tracks, is a symlink, or lies outside the project.

A manifest entry outside the scratch folder is never deleted. It is reported
while git does not track it, and dropped from the manifest once git does.

Usage:
    python3 agent-cleanup.py [PROJECT_ROOT] [--caches] [--dry-run] [--json]

Exit 0 always, unless the root is not a directory (2). Standard library only.
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

DEFAULT_SCRATCH = ".agent-scratch"
MANIFEST_NAME = "manifest.txt"
# Never a cache, whatever the config says: installed dependencies and repo state.
PROTECTED_NAMES = {".git", "node_modules", "vendor", ".venv", "venv", "env"}


def protected(root: Path, path: Path) -> bool:
    """True for repository state and installed dependencies.

    Names are compared case-folded, since the common macOS and Windows file
    systems ignore case. `.git` is refused anywhere in the path; a dependency
    folder only as the last part, so a cache inside one stays clearable. The
    real git directory is checked too, for worktrees and relocated git dirs.
    """
    parts = [part.casefold() for part in path.relative_to(root).parts]
    if ".git" in parts or parts[-1] in PROTECTED_NAMES:
        return True
    try:
        found = subprocess.run(["git", "rev-parse", "--absolute-git-dir"],
                               cwd=root, capture_output=True, text=True)
    except OSError:
        return False
    if found.returncode != 0 or not found.stdout.strip():
        return False
    git_dir, real = Path(found.stdout.strip()).resolve(), path.resolve()
    return real == git_dir or git_dir in real.parents or real in git_dir.parents


def load_config(root: Path) -> dict:
    try:
        data = json.loads((root / ".agent-workflow.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return data if isinstance(data, dict) else {}


def inside(root: Path, raw: str) -> Path | None:
    """Resolve a project-relative path; None if it leaves the root.

    The lexical check alone is not enough: a symlinked parent folder would
    carry a path that looks inside the project to a target outside it. `root`
    is already resolved, so a parent that resolves elsewhere crosses a symlink.
    """
    if not raw or os.path.isabs(raw):
        return None
    path = Path(os.path.normpath(root / raw))
    try:
        rel = path.relative_to(root)
    except ValueError:
        return None
    if rel == Path("."):
        return None
    try:
        if path.parent.resolve() != path.parent:
            return None
    except OSError:
        return None
    return path


def git_tracks(root: Path, path: Path) -> bool:
    """True when git tracks the path or anything under it. False outside a repo.

    Inside a repo a failed query counts as tracked: when git cannot answer,
    the caller must not delete.
    """
    try:
        repo = subprocess.run(
            ["git", "rev-parse", "--is-inside-work-tree"],
            cwd=root, capture_output=True, text=True,
        )
    except OSError:
        return False  # no git on this machine, so nothing is tracked
    if repo.returncode != 0:
        return False
    result = subprocess.run(
        ["git", "ls-files", "--", str(path.relative_to(root))],
        cwd=root, capture_output=True, text=True,
    )
    return result.returncode != 0 or bool(result.stdout.strip())


def clean_scratch(root: Path, scratch: Path, dry: bool, out: dict) -> None:
    manifest = scratch / MANIFEST_NAME
    if manifest.is_symlink():
        out["refused"].append("manifest: is a symlink, nothing cleaned")
        return
    try:
        # Split on the newline only, as the recorder writes it: `splitlines`
        # would also break a name at other separators and forge entries.
        entries = manifest.read_text(encoding="utf-8").split("\n")
    except OSError:
        entries = []
    listed: list[str] = []
    for line in entries:
        line = line.strip()
        if line and line not in listed:
            listed.append(line)

    remaining: list[str] = []
    for rel in listed:
        path = inside(root, rel)
        if path is None or not (path.exists() or path.is_symlink()):
            continue  # gone or invalid: drop the entry
        if path.is_dir() and not path.is_symlink():
            continue
        if scratch in path.parents:
            if not dry:
                try:
                    path.unlink()
                except OSError as exc:
                    out["refused"].append(f"{rel}: {exc.strerror}")
                    remaining.append(rel)
                    continue
            out["deleted"].append(rel)
        elif git_tracks(root, path):
            continue  # committed work: no longer scratch, stop tracking it
        else:
            out["kept"].append(rel)
            remaining.append(rel)

    if scratch.is_dir():
        known = set(listed)
        for path in sorted(scratch.rglob("*")):
            if path.is_dir() and not path.is_symlink():
                continue
            rel = path.relative_to(root).as_posix()
            if path != manifest and rel not in known:
                out["unlisted"].append(rel)
        if not dry:
            # Remove folders the deletions left empty, deepest first.
            for path in sorted(scratch.rglob("*"), reverse=True):
                if path.is_dir() and not path.is_symlink() and not any(path.iterdir()):
                    path.rmdir()

    if not dry and manifest.is_file():
        # Write beside the manifest and swap it in, so a link is never followed.
        fd, tmp = tempfile.mkstemp(dir=scratch, prefix=".manifest-")
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            fh.write("".join(f"{r}\n" for r in remaining))
        os.replace(tmp, manifest)


def clean_caches(root: Path, caches, dry: bool, out: dict) -> None:
    if not isinstance(caches, list):
        return
    for raw in caches:
        raw = str(raw)
        path = inside(root, raw)
        if path is None:
            out["refused"].append(f"{raw}: outside the project, or reached through a symlink")
        elif protected(root, path):
            out["refused"].append(f"{raw}: dependency or repository folder, not a cache")
        elif path.is_symlink():
            out["refused"].append(f"{raw}: symlink")
        elif not path.exists():
            continue
        elif git_tracks(root, path):
            out["refused"].append(f"{raw}: git tracks files here, so it is source")
        else:
            if not dry:
                try:
                    shutil.rmtree(path) if path.is_dir() else path.unlink()
                except OSError as exc:
                    out["refused"].append(f"{raw}: {exc.strerror}")
                    continue
            out["caches_cleared"].append(raw)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("root", nargs="?", default=".", help="project root")
    parser.add_argument("--caches", action="store_true",
                        help="also clear the tool caches listed in the config")
    parser.add_argument("--dry-run", action="store_true", help="report, delete nothing")
    parser.add_argument("--json", action="store_true", help="emit JSON")
    args = parser.parse_args()

    root = Path(args.root).resolve()
    if not root.is_dir():
        print(f"not a directory: {root}", file=sys.stderr)
        return 2

    cfg = load_config(root)
    scratch = inside(root, str(cfg.get("scratch_dir") or DEFAULT_SCRATCH))
    out: dict = {"dry_run": args.dry_run, "deleted": [], "caches_cleared": [],
                 "kept": [], "unlisted": [], "refused": []}
    if scratch is None or scratch.is_symlink() or protected(root, scratch):
        out["refused"].append("scratch_dir: must be a real folder inside the project")
    else:
        clean_scratch(root, scratch, args.dry_run, out)
    if args.caches:
        clean_caches(root, cfg.get("caches"), args.dry_run, out)

    if args.json:
        print(json.dumps(out, indent=2))
        return 0
    verb = "would delete" if args.dry_run else "deleted"
    labels = [
        ("deleted", f"{verb} (agent scratch)"),
        ("caches_cleared", f"{verb} (tool cache)"),
        ("kept", "agent-created outside scratch, untracked — left alone"),
        ("unlisted", "in scratch but not on the manifest — left alone, ask the maintainer"),
        ("refused", "refused"),
    ]
    for key, label in labels:
        for item in out[key]:
            print(f"{label}: {item}")
    if not any(out[key] for key, _ in labels):
        print("Nothing to clean.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
