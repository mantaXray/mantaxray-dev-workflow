#!/usr/bin/env python3
"""Gate: do all remotes agree on what `main` is?

This repo publishes to three remotes (private mirror / Gitee / GitHub). They drift
silently: a direct push to one, or a GitHub PR that merges but never gets synced back,
leaves the others behind and nothing complains. Downstream users pulling the registry
from the lagging mirror get stale specs and have no way to know.

Reachability is not correctness here. The private mirror is unreachable off-VPN and
GitHub is unreachable without a proxy -- both are normal, so an unreachable remote is a
WARN. Only remotes that answer are compared, and disagreement among them is a FAIL.

Usage:
    python scripts/check_remote_sync.py                  # compare `main` across all remotes
    python scripts/check_remote_sync.py --branch main    # explicit branch
    python scripts/check_remote_sync.py --timeout 20     # per-remote timeout in seconds

Exit codes: 0 = all reachable remotes agree, 1 = they disagree, 2 = could not run.
"""
from __future__ import annotations

import argparse
import subprocess
import sys

DEFAULT_BRANCH = "main"
DEFAULT_TIMEOUT = 15


def run(cmd: list[str], timeout: int | None = None) -> subprocess.CompletedProcess:
    return subprocess.run(
        cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout
    )


def list_remotes() -> list[str]:
    r = run(["git", "remote"])
    if r.returncode != 0:
        print("CANNOT RUN: not a git repository", file=sys.stderr)
        raise SystemExit(2)
    return [line.strip() for line in r.stdout.splitlines() if line.strip()]


def remote_head(remote: str, branch: str, timeout: int) -> tuple[str | None, str, str]:
    """Return (sha, kind, note).

    kind is "ok", "unreachable" (network/auth — we learned nothing), or "absent"
    (the remote answered and does not have this branch). Collapsing the last two into
    one bucket would report a healthy remote as unreachable, which sends the reader
    looking for a network problem that is not there.
    """
    try:
        r = run(["git", "ls-remote", "--heads", remote, branch], timeout=timeout)
    except subprocess.TimeoutExpired:
        return None, "unreachable", f"timed out after {timeout}s"
    if r.returncode != 0:
        detail = (r.stderr or r.stdout).strip().splitlines()
        return None, "unreachable", detail[-1] if detail else "unreachable"
    if not r.stdout.strip():
        return None, "absent", f"answered; has no branch `{branch}`"
    return r.stdout.split()[0], "ok", ""


def relation(a: str, b: str) -> str:
    """How does local git see a relative to b? Empty when either object is unknown here."""
    for sha in (a, b):
        if run(["git", "cat-file", "-e", f"{sha}^{{commit}}"]).returncode != 0:
            return ""
    if run(["git", "merge-base", "--is-ancestor", a, b]).returncode == 0:
        return "behind"
    if run(["git", "merge-base", "--is-ancestor", b, a]).returncode == 0:
        return "ahead"
    return "diverged"


def main() -> int:
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument("--branch", default=DEFAULT_BRANCH, help=f"branch to compare (default: {DEFAULT_BRANCH})")
    ap.add_argument("--timeout", type=int, default=DEFAULT_TIMEOUT,
                    help=f"per-remote timeout in seconds (default: {DEFAULT_TIMEOUT})")
    args = ap.parse_args()

    remotes = list_remotes()
    if not remotes:
        print("CANNOT RUN: no remotes configured", file=sys.stderr)
        return 2

    print(f"remote sync check  (branch: {args.branch})")

    heads: dict[str, str] = {}
    unreachable: list[tuple[str, str]] = []

    # The local branch is part of the comparison, not the reference point. The case that
    # started this check was a commit that existed only locally -- every remote agreed
    # with every other remote, and all of them were wrong.
    local = run(["git", "rev-parse", "--verify", f"refs/heads/{args.branch}"])
    if local.returncode == 0:
        heads["(local)"] = local.stdout.strip()
        print(f"  {'(local)':<10} {heads['(local)'][:7]}")
    else:
        print(f"  {'(local)':<10} --       no local branch `{args.branch}`")

    absent: list[tuple[str, str]] = []
    for remote in remotes:
        sha, kind, note = remote_head(remote, args.branch, args.timeout)
        if kind == "ok":
            heads[remote] = sha  # type: ignore[assignment]
            print(f"  {remote:<10} {sha[:7]}")  # type: ignore[index]
        else:
            (unreachable if kind == "unreachable" else absent).append((remote, note))
            print(f"  {remote:<10} --       {note}")

    for remote, note in unreachable:
        print(f"WARN  {remote} could not be reached ({note}) — not compared. "
              f"Check it before assuming the mirrors agree.")
    for remote, note in absent:
        print(f"WARN  {remote} does not have `{args.branch}` — not compared. "
              f"Expected for a branch you have not pushed there yet.")

    warnings = len(unreachable) + len(absent)

    if len(heads) < 2:
        print(f"\nOK — fewer than two sources answered, nothing to compare "
              f"({warnings} warning(s)).")
        return 0

    distinct = set(heads.values())
    if len(distinct) == 1:
        print(f"\nOK — {len(heads)} source(s) agree on {args.branch} "
              f"({warnings} warning(s)).")
        return 0

    # Report against whichever answering remote is furthest ahead by local history.
    newest = max(heads, key=lambda r: sum(
        1 for other in heads.values() if relation(heads[r], other) == "ahead"))
    print(f"\nFAIL  remotes disagree on `{args.branch}`.")
    for remote, sha in sorted(heads.items()):
        if sha == heads[newest]:
            continue
        rel = relation(sha, heads[newest]) or "differs from"
        print(f"      {remote} is {rel} {newest} ({sha[:7]} vs {heads[newest][:7]})")
        if rel == "behind" and remote == "(local)":
            print(f"        fix: git fetch {newest} && git merge --ff-only {newest}/{args.branch}")
        elif rel == "behind":
            print(f"        fix: git push {remote} {args.branch}")
        else:
            print(f"        {remote} has commits the others do not — inspect before pushing:")
            print(f"        git fetch {remote} && git log --oneline {heads[newest][:7]}..{sha[:7]}")
    print("\n      `bash scripts/push-all.sh` on an up-to-date main syncs the reachable ones.")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
