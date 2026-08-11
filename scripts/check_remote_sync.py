#!/usr/bin/env python3
"""Gate: are the publish mirrors consistent, and do they descend from the dev repo?

Topology (since 2026-08-11): `private` is the development repo and the source of
truth; `origin` (GitHub) and `gitee` are public publish mirrors that receive `main`
one-way. So "everything is identical" is the WRONG expectation -- the dev repo being
ahead is the normal state, that gap is exactly the staging buffer the split exists for.

What is actually checked:

  * publish mirrors must agree with each other  -- FAIL otherwise. A downstream user
    pulling the registry from the lagging mirror gets stale specs and cannot tell.
  * every publish mirror must be an ancestor of the dev repo -- FAIL otherwise. Anything
    published that the dev repo does not contain was published from somewhere else.
  * the local branch must not be ahead of the dev repo -- FAIL otherwise. The incident
    that prompted this check was a commit that existed only on one machine while every
    remote agreed with every other remote, and all of them were wrong.
  * the dev repo ahead of the mirrors is fine, and is reported as "pending publish".

With no `private` remote configured (a downstream clone of the public mirror) this
falls back to the original rule: every reachable source must agree.

Reachability is not correctness here. GitHub is unreachable without a proxy and Gitee
can be blocked on some networks -- both are normal, so an unreachable remote is a WARN.
Only sources that answer are compared.

Usage:
    python scripts/check_remote_sync.py                  # compare `main`
    python scripts/check_remote_sync.py --branch main    # explicit branch
    python scripts/check_remote_sync.py --timeout 20     # per-remote timeout in seconds
    python scripts/check_remote_sync.py --dev-remote x   # override the dev repo remote

Exit codes: 0 = consistent, 1 = inconsistent, 2 = could not run.
"""
from __future__ import annotations

import argparse
import subprocess
import sys

DEFAULT_BRANCH = "main"
DEFAULT_TIMEOUT = 15
DEFAULT_DEV_REMOTE = "private"
LOCAL = "(local)"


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
    ap.add_argument("--dev-remote", default=DEFAULT_DEV_REMOTE,
                    help=f"remote holding the development repo (default: {DEFAULT_DEV_REMOTE})")
    args = ap.parse_args()

    remotes = list_remotes()
    if not remotes:
        print("CANNOT RUN: no remotes configured", file=sys.stderr)
        return 2

    dev = args.dev_remote if args.dev_remote in remotes else None
    if dev:
        print(f"remote sync check  (branch: {args.branch}, dev repo: {dev}, "
              f"mirrors: {', '.join(r for r in remotes if r != dev) or 'none'})")
    else:
        print(f"remote sync check  (branch: {args.branch}, no `{args.dev_remote}` remote "
              f"— every source must agree)")

    heads: dict[str, str] = {}
    unreachable: list[tuple[str, str]] = []

    local = run(["git", "rev-parse", "--verify", f"refs/heads/{args.branch}"])
    if local.returncode == 0:
        heads[LOCAL] = local.stdout.strip()
        print(f"  {LOCAL:<10} {heads[LOCAL][:7]}")
    else:
        print(f"  {LOCAL:<10} --       no local branch `{args.branch}`")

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

    if dev and dev in heads:
        return report_split(heads, dev, args.branch, warnings)
    return report_flat(heads, args.branch, warnings)


def report_split(heads: dict[str, str], dev: str, branch: str, warnings: int) -> int:
    """Dev repo is the reference: mirrors must agree and must descend from it."""
    dev_sha = heads[dev]
    mirrors = {name: sha for name, sha in heads.items() if name not in (dev, LOCAL)}
    failures: list[str] = []
    notes: list[str] = []

    distinct_mirrors = set(mirrors.values())
    if len(distinct_mirrors) > 1:
        failures.append(f"publish mirrors disagree on `{branch}`: " + ", ".join(
            f"{name}={sha[:7]}" for name, sha in sorted(mirrors.items())))
        failures.append(f"      pick the one that matches {dev} and re-publish the other: "
                        f"bash scripts/push-all.sh")

    for name, sha in sorted(mirrors.items()):
        if sha == dev_sha:
            continue
        rel = relation(sha, dev_sha)
        if rel == "behind":
            # Normal while work is staged; only worth naming so it is never a surprise.
            notes.append(f"{name} is behind {dev} ({sha[:7]} vs {dev_sha[:7]}) — pending publish")
        else:
            phrasing = {"ahead": "is ahead of", "diverged": "has diverged from"}
            failures.append(
                f"{name} {phrasing.get(rel, 'is unrelated to')} {dev} "
                f"({sha[:7]} vs {dev_sha[:7]}) — "
                f"a mirror must never hold what the dev repo does not")
            failures.append(f"      inspect: git fetch {name} && "
                            f"git log --oneline {dev_sha[:7]}..{sha[:7]}")

    if LOCAL in heads and heads[LOCAL] != dev_sha:
        rel = relation(heads[LOCAL], dev_sha)
        if rel == "ahead":
            failures.append(f"local `{branch}` is ahead of {dev} "
                            f"({heads[LOCAL][:7]} vs {dev_sha[:7]}) — those commits exist "
                            f"on this machine only")
            failures.append(f"      fix: git push {dev} {branch}")
        elif rel == "behind":
            notes.append(f"local `{branch}` is behind {dev} — "
                         f"fix: git fetch {dev} && git merge --ff-only {dev}/{branch}")
        else:
            failures.append(f"local `{branch}` has diverged from {dev} "
                            f"({heads[LOCAL][:7]} vs {dev_sha[:7]})")

    for note in notes:
        print(f"NOTE  {note}")

    if failures:
        print(f"\nFAIL  `{branch}` is inconsistent across the topology.")
        for line in failures:
            print(f"      {line}" if not line.startswith("      ") else line)
        return 1

    pending = "; ".join(notes) if notes else "mirrors in step with the dev repo"
    print(f"\nOK — {len(heads)} source(s) consistent ({pending}, {warnings} warning(s)).")
    return 0


def report_flat(heads: dict[str, str], branch: str, warnings: int) -> int:
    """No dev remote configured: every source must agree (downstream clone case)."""
    if len(set(heads.values())) == 1:
        print(f"\nOK — {len(heads)} source(s) agree on {branch} ({warnings} warning(s)).")
        return 0

    # Report against whichever answering remote is furthest ahead by local history.
    newest = max(heads, key=lambda r: sum(
        1 for other in heads.values() if relation(heads[r], other) == "ahead"))
    print(f"\nFAIL  remotes disagree on `{branch}`.")
    for remote, sha in sorted(heads.items()):
        if sha == heads[newest]:
            continue
        rel = relation(sha, heads[newest]) or "differs from"
        print(f"      {remote} is {rel} {newest} ({sha[:7]} vs {heads[newest][:7]})")
        if rel == "behind" and remote == LOCAL:
            print(f"        fix: git fetch {newest} && git merge --ff-only {newest}/{branch}")
        elif rel == "behind":
            print(f"        fix: git push {remote} {branch}")
        else:
            print(f"        {remote} has commits the others do not — inspect before pushing:")
            print(f"        git fetch {remote} && git log --oneline {heads[newest][:7]}..{sha[:7]}")
    print("\n      `bash scripts/push-all.sh` on an up-to-date main syncs the reachable ones.")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
