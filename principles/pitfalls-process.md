# Contract And Documentation Sync Pitfalls (Principle Layer)

> **Principle layer.** These two groups are stack-independent: any domain with "the contract comes
> before the implementation" and "documentation follows behaviour" will hit them. The `PIT-SYNC` and
> `PIT-DOC` ID prefixes are unchanged, so downstream references in `pitfalls-index.md` still resolve.

---

## Contract And Implementation Sync (SYNC)

### PIT-SYNC-001 - Re-check the landed code whenever the contract changes
- **Rule**: after changing a **concrete value or bit definition** in a requirement, design, or protocol
  document, immediately search the code for the keyword and confirm the implemented sites follow.
  Changing the document alone is not done.
- **Triggers**: batch-applying review or self-check findings; adjusting defaults, thresholds, bit maps,
  or enum values.
- **Failure mode**: the document changes, the code does not, and **the tests were written against the
  old implementation, so they assert the old value as correct** — a green suite that has frozen the
  error into the baseline.
- **Check**: search every affected value and bit name across sources and tests, and inside the documents too.
- **Searching the new term is not enough — search the wording it replaced.** Once, when changing the
  meaning of a status bit, the search used the new bit name and fixed two sites; **the third site never
  mentioned that name at all**, because it was written in the superseded wording.
- **After writing the changelog entry, go back and confirm the body actually changed.** A changelog
  entry states what you intended to change, not what you changed — and worse, it makes the change look
  already accounted for, which lowers the odds anyone re-checks the body.

> The same class of error occurred three times in one project (document changed but code not;
> superseded wording missed because it lacked the keyword; changelog updated but body not). All three
> happened during batch fixes, all three were "the main statement was updated, the dependants were not".
> **A batch fix needs an independent reconciliation pass at the end. Do not change and walk away.**

### PIT-SYNC-002 - Do not touch code while the contract contradicts itself
- **Rule**: when a document disagrees with itself, **fix the document before changing the implementation**.
- **Triggers**: a review or walkthrough reports a contract conflict.
- **Failure mode**: the implementation can justify itself against either half, which makes the mismatch
  harder to find afterwards.
- **Check**: confirm both sides of the conflict agree before handing the implementation task over.

### PIT-SYNC-003 - Verify claims about tool behaviour before writing them into a handoff
- **Rule**: in a plan someone else will execute, any claim of the form "tool X does this automatically /
  supports this / you do not need to handle this" must be **confirmed by opening the file or running the
  command** — never from memory.
- **Triggers**: writing `implement.md`, handoff notes, or onboarding docs; especially when listing a
  verification step as a headline deliverable.
- **Failure mode**:
  - **A half-true claim is the most dangerous kind.** One plan stated "the test runner discovers new
    cases automatically" — case files are discovered automatically, but **the source directory under
    test was hardcoded**. The true half made the whole sentence read as credible. Following it produces
    a link failure, and since the plan also forbids editing the runner, **the executor is pushed into
    standing up a second build path to get around it** — leaving two parallel build mechanisms behind.
  - **Assuming a tool can do more than it can.** One plan listed "get an end-to-end path running on the
    existing tooling" as a headline deliverable; work started, and the tool turned out not to produce
    the signal that path requires at all. The other half of that goal duplicated existing tests.
- **Check**: when a claim contains "automatically", "supports", "no need to", or "already in place", go
  back to the source file or run a command. **Also reconcile scope against goal** — "which files this
  goal requires touching" and "which files may be touched" must be compatible.

---

## Documentation Sync

### PIT-DOC-001 - Behaviour changes must update the design baseline or the spec

If a change alters a state machine, a protocol, an external interface contract, version rules, build
commands, or directory conventions, the task must update the project's design baseline document or
`.trellis/spec/` before it closes. A commit message is not a substitute.

### PIT-DOC-002 - Project pitfalls and template pitfalls are maintained at different layers

A project's local pitfall file records field facts and project-specific experience; template pitfalls
keep only rules reusable across projects. Before promoting one, strip project code names, customer
information, specific interface numbers, and one-off symptoms.
