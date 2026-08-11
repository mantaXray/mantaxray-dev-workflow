#!/usr/bin/env python3
"""Gate: does the installed trellis still behave the way these templates claim?

Every assertion comes from scripts/trellis-compat.json — never from reading trellis'
source. The gate scaffolds a throwaway project with the real CLI and compares observed
behaviour against that file.

Usage:
    python scripts/check_trellis_compat.py                 # scaffold a temp project and check
    python scripts/check_trellis_compat.py --with-template # also check registry install (needs network)
    python scripts/check_trellis_compat.py --project DIR   # check an existing project instead
    python scripts/check_trellis_compat.py --negative      # prove the gate fails (see below)

Exit codes: 0 = pass (drift warnings allowed), 1 = a required assertion broke, 2 = could not run.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_EXPECT = REPO_ROOT / "scripts" / "trellis-compat.json"

FAILURES: list[str] = []
WARNINGS: list[str] = []


def fail(message: str) -> None:
    FAILURES.append(message)


def warn(message: str) -> None:
    WARNINGS.append(message)


def die(message: str) -> "NoReturn":  # noqa: F821
    print(f"CANNOT RUN: {message}", file=sys.stderr)
    raise SystemExit(2)


def run(cmd: list[str], cwd: Path | None = None) -> subprocess.CompletedProcess:
    return subprocess.run(
        cmd, cwd=cwd, capture_output=True, text=True, encoding="utf-8", errors="replace"
    )


def trellis_cmd() -> list[str]:
    exe = shutil.which("trellis")
    if not exe:
        die("`trellis` not on PATH — install with `npm i -g @mindfoldhq/trellis`")
    return [exe]


def require_subset(observed: set[str], expected: list[str], label: str, used_by: list[str]) -> None:
    missing = sorted(set(expected) - observed)
    if missing:
        hint = f"  depended on by: {', '.join(used_by)}" if used_by else ""
        fail(f"{label}: missing {missing}\n{hint}")


def note_drift(observed: set[str], known: list[str], label: str) -> None:
    added = sorted(observed - set(known))
    if added:
        warn(f"{label}: trellis gained {added} — not a break, but the templates may want to use them")


# ---------------------------------------------------------------------------
# Probe: scaffold a throwaway trellis project
# ---------------------------------------------------------------------------

def scaffold(tmp: Path, expect: dict, registry: str | None, name: str = "probe") -> Path:
    project = tmp / name
    project.mkdir(parents=True)
    r = run(["git", "init", "-q"], cwd=project)
    if r.returncode != 0:
        die(f"git init failed: {r.stderr.strip()}")

    cmd = trellis_cmd() + ["init", "-y", "-u", "compat-probe", "--claude", "--codex"]
    if registry:
        cmd += ["-t", expect["registry_cannot_install_skills"]["spec_id"], "-r", registry]
    r = run(cmd, cwd=project)
    if r.returncode != 0:
        die(f"trellis init failed:\n{r.stdout}\n{r.stderr}")

    # trellis exits 0 when it cannot reach the registry, having created nothing at all.
    # Reporting that as "project_layout: missing .trellis/config.yaml, workflow.md, ..."
    # blames the templates for someone's proxy being down. A gate that cries wolf gets
    # ignored, so this is CANNOT RUN (exit 2), not a broken assertion.
    if not (project / ".trellis").is_dir():
        combined = r.stdout + r.stderr
        reason = next((l.strip() for l in combined.splitlines()
                       if "Error" in l or "not found" in l), "no diagnostic on stdout")
        die(f"`trellis init` exited 0 but created no .trellis/ — nothing to check.\n"
            f"  trellis said: {reason}\n"
            f"  This is the registry-unreachable path, not a broken assertion. "
            f"Check the network/proxy and re-run.")
    return project


def check_mirrors(tmp: Path, expect: dict) -> None:
    """Every registry URL the README offers must actually install the spec.

    Gitee is not GitLab-API-compatible; it only works because trellis resolves an
    unknown host to `https://<host>/<repo>.git` and clones it. That is a behaviour
    claim, so it gets exercised rather than assumed.
    """
    spec = expect["unknown_host_registry_is_cloned"]
    for i, mirror in enumerate(spec["mirrors"]):
        try:
            project = scaffold(tmp, expect, mirror, name=f"mirror{i}")
        except SystemExit:
            # scaffold() already explained why; a mirror we could not reach tells us
            # nothing about whether the template is installable, so warn rather than fail.
            warn(f"{mirror}: could not complete `trellis init` — mirror not verified this run")
            continue

        spec_dir = project / ".trellis" / "spec"
        if not spec_dir.is_dir():
            warn(f"{mirror}: init produced no .trellis/spec/ — registry unreachable, "
                 f"mirror not verified this run")
            continue
        fallback = expect["template_not_found_is_silent"]["fallback_markers"]
        hit = [m for m in fallback if (spec_dir / m).is_dir()]
        if hit:
            # `trellis init` exits 0 on an unknown template id and installs the built-in
            # fullstack spec instead. Checking merely that "a spec appeared" would pass here.
            fail(f"unknown_host_registry_is_cloned: {mirror} fell back to the built-in "
                 f"fullstack spec ({'/'.join(hit)} present) — the template id is not on that "
                 f"mirror yet, and trellis reports this only on stdout with exit code 0\n"
                 f"  depended on by: {', '.join(spec['used_by'])}")
        elif not (spec_dir / "firmware").is_dir() or not (spec_dir / "guides").is_dir():
            fail(f"unknown_host_registry_is_cloned: {mirror} installed but "
                 f"firmware/ or guides/ is missing — partial or wrong download\n"
                 f"  depended on by: {', '.join(spec['used_by'])}")
        else:
            print(f"  mirror ok: {mirror}")


# ---------------------------------------------------------------------------
# Checks
# ---------------------------------------------------------------------------

def check_version(expect: dict) -> None:
    r = run(trellis_cmd() + ["--version"])
    if r.returncode != 0:
        die("`trellis --version` failed")
    installed = r.stdout.strip().splitlines()[-1].strip()
    tested = expect["tested_against"]
    print(f"  trellis installed: {installed}   templates tested against: {tested}")
    if installed != tested:
        warn(
            f"version drift: installed {installed} != tested_against {tested}. "
            f"Read {expect['upstream']} -> {expect['manifests']} for every version in between, "
            f"then bump tested_against once this gate is green."
        )


def check_cli_commands(expect: dict) -> None:
    r = run(trellis_cmd() + ["--help"])
    observed = set(re.findall(r"^\s{2}([a-z][a-z-]*)\s", r.stdout, re.MULTILINE))
    spec = expect["cli_commands"]
    require_subset(observed, spec["required"], "cli_commands", [])
    note_drift(observed, spec["known"], "cli_commands")


def check_init_flags(expect: dict) -> None:
    r = run(trellis_cmd() + ["init", "--help"])
    help_text = r.stdout
    spec = expect["init_flags"]
    for flag in spec["required"]:
        if flag not in help_text:
            fail(f"init_flags: `{flag}` gone from `trellis init --help`\n"
                 f"  depended on by: {', '.join(spec['used_by'])}")

    sig = expect["init_template_is_singular"]
    if sig["expect_help_signature"] not in help_text:
        fail(
            f"init_template_is_singular: expected signature `{sig['expect_help_signature']}` not found — "
            f"-t may now accept multiple values, which would make the README warning wrong advice\n"
            f"  depended on by: {', '.join(sig['used_by'])}"
        )


def check_task_script(project: Path, expect: dict) -> None:
    task_py = project / ".trellis" / "scripts" / "task.py"
    if not task_py.exists():
        fail("project_layout: .trellis/scripts/task.py missing — every later check is unreachable")
        return

    r = run([sys.executable, str(task_py), "--help"], cwd=project)
    m = re.search(r"\{([a-z,\-]+)\}", r.stdout)
    if not m:
        fail("task_subcommands: could not parse the subcommand list out of `task.py --help`")
        return
    observed = set(m.group(1).split(","))
    spec = expect["task_subcommands"]
    require_subset(observed, spec["required"], "task_subcommands", spec["used_by"])
    note_drift(observed, spec["known"], "task_subcommands")


def check_task_schema_and_base_branch(project: Path, expect: dict) -> None:
    """One task creation covers two assertions: the task.json shape and the base_branch fallback."""
    task_py = project / ".trellis" / "scripts" / "task.py"
    if not task_py.exists():
        return

    branch = "feat/compat-probe"
    run(["git", "checkout", "-q", "-b", branch], cwd=project)
    r = run([sys.executable, str(task_py), "create", "compat probe", "-d", "gate probe"], cwd=project)
    if r.returncode != 0:
        fail(f"task_json_fields: `task.py create` failed:\n{r.stdout}\n{r.stderr}")
        return

    created = [p for p in (project / ".trellis" / "tasks").iterdir()
               if p.is_dir() and (p / "task.json").exists() and "compat-probe" in p.name]
    if not created:
        fail("task_json_fields: `task.py create` reported success but wrote no task.json")
        return

    task = json.loads((created[0] / "task.json").read_text(encoding="utf-8"))
    spec = expect["task_json_fields"]
    require_subset(set(task), spec["required"], "task_json_fields", spec["used_by"])

    bb = expect["base_branch_stamping"]
    if bb["expect_fallback_to_checked_out_branch"]:
        combined = r.stdout + r.stderr
        if task.get("base_branch") != branch:
            fail(
                "base_branch_stamping: with no resolvable remote, base_branch was "
                f"{task.get('base_branch')!r}, expected the checked-out branch {branch!r}. "
                "The branch-discipline section documents this fallback as a trap — recheck it.\n"
                f"  depended on by: {', '.join(bb['used_by'])}"
            )
        elif bb["expect_warning_substring"] not in combined:
            warn("base_branch_stamping: the fallback happened but trellis printed no warning "
                 "mentioning base_branch — the trap is now silent, make the doc louder")


def check_layout(project: Path, expect: dict) -> None:
    spec = expect["project_layout"]
    missing = [p for p in spec["required"] if not (project / p).exists()]
    if missing:
        fail(f"project_layout: missing {missing}\n  depended on by: {', '.join(spec['used_by'])}")


def check_skill_install(project: Path, expect: dict) -> None:
    spec = expect["registry_cannot_install_skills"]
    installed = any((project / root / spec["skill_id"]).exists()
                    for root in (".claude/skills", ".agents/skills", ".codex/skills"))
    if installed != spec["expect_skill_installed"]:
        state = "installed" if installed else "not installed"
        fail(
            f"registry_cannot_install_skills: skill `{spec['skill_id']}` is {state}, "
            f"expected installed={spec['expect_skill_installed']}. "
            f"If trellis can now install skills from a registry, drop the manual step from the README.\n"
            f"  depended on by: {', '.join(spec['used_by'])}"
        )


# ---------------------------------------------------------------------------
# Negative self-test — prove the gate actually fails, through the whole pipeline
# ---------------------------------------------------------------------------

def negative_self_test() -> int:
    """Run this script end to end against three expectation files.

    A pure-predicate self-test would not cover argument parsing, scaffolding, CLI
    invocation, or output parsing — so each sample re-invokes the real script as a
    subprocess. Samples are violating / borderline / compliant: violating-only samples
    prove the gate fires but say nothing about false positives.
    """
    real = json.loads(DEFAULT_EXPECT.read_text(encoding="utf-8"))

    violating = json.loads(json.dumps(real))
    violating["task_subcommands"]["required"].append("no-such-subcommand")

    borderline = json.loads(json.dumps(real))
    borderline["task_subcommands"]["known"] = [
        c for c in borderline["task_subcommands"]["known"] if c != "list-archive"
    ]

    samples = [
        ("violating  (a required subcommand that cannot exist)", violating, 1),
        ("borderline (trellis has one subcommand we do not know about)", borderline, 0),
        ("compliant  (the real expectations)", real, 0),
    ]

    rc = 0
    with tempfile.TemporaryDirectory() as td:
        for label, payload, want in samples:
            path = Path(td) / (label.split()[0] + ".json")
            path.write_text(json.dumps(payload), encoding="utf-8")
            r = run([sys.executable, str(Path(__file__).resolve()), "--expect", str(path)])
            got = r.returncode
            ok = got == want
            rc |= 0 if ok else 1
            print(f"[{'ok  ' if ok else 'FAIL'}] {label}: exit {got}, expected {want}")
            if not ok:
                print(r.stdout)
                print(r.stderr, file=sys.stderr)

    print()
    print("negative self-test PASSED" if rc == 0 else "negative self-test FAILED")
    return rc


# ---------------------------------------------------------------------------

def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--expect", type=Path, default=DEFAULT_EXPECT,
                    help="expectations file (default: scripts/trellis-compat.json)")
    ap.add_argument("--project", type=Path,
                    help="check an existing trellis project instead of scaffolding one")
    ap.add_argument("--with-template", action="store_true",
                    help="also install the spec template from the registry (needs network)")
    ap.add_argument("--negative", action="store_true",
                    help="prove the gate fails: run it end to end against violating/borderline/compliant samples")
    args = ap.parse_args()

    if args.negative:
        return negative_self_test()

    if not args.expect.exists():
        die(f"expectations file not found: {args.expect}")
    expect = json.loads(args.expect.read_text(encoding="utf-8"))

    print(f"trellis compat gate  (expectations: {args.expect.name})")
    check_version(expect)
    check_cli_commands(expect)
    check_init_flags(expect)

    tmp_holder: tempfile.TemporaryDirectory | None = None
    try:
        if args.project:
            project = args.project.resolve()
            if not (project / ".trellis").is_dir():
                die(f"{project} has no .trellis/ — not a trellis project")
            print(f"  probing existing project: {project}")
        else:
            tmp_holder = tempfile.TemporaryDirectory()
            registry = expect["unknown_host_registry_is_cloned"]["mirrors"][0] if args.with_template else None
            project = scaffold(Path(tmp_holder.name), expect, registry)
            print(f"  scaffolded probe: trellis init{' -t (registry)' if args.with_template else ''}")

        check_layout(project, expect)
        check_task_script(project, expect)
        if not args.project:
            # Mutates git state and creates a task — only ever on a throwaway probe.
            check_task_schema_and_base_branch(project, expect)
            if args.with_template:
                check_skill_install(project, expect)
                # Mirror 0 is already installed above; this re-checks it plus every other mirror.
                check_mirrors(Path(tmp_holder.name), expect)
        else:
            warn("--project mode skips task creation, base_branch stamping and skill install "
                 "(they would mutate your repo); run without --project for full coverage")
    finally:
        if tmp_holder is not None:
            shutil.rmtree(tmp_holder.name, ignore_errors=True)
            tmp_holder._finalizer.detach()  # type: ignore[attr-defined]

    print()
    for w in WARNINGS:
        print(f"WARN  {w}")
    for f in FAILURES:
        print(f"FAIL  {f}")

    if FAILURES:
        print(f"\n{len(FAILURES)} assertion(s) broke. Fix the listed docs, then update "
              f"{args.expect.name} and its tested_against.")
        return 1
    print(f"\nOK — {len(WARNINGS)} warning(s), no broken assertions.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
