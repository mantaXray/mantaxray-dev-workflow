# Branch And Merge Discipline

> **Principle layer.** Independent of language, domain, and harness: it applies wherever branch-based
> version control is used. The concrete task-management commands — where the branch fields live, which
> command commits on your behalf — belong to the binding layer, which follows this section.

## 2. Branch And Merge: One Task, One Branch, Merge On Archive

**Rules**

- Every task gets **its own branch**, named after the task identifier.
- Merge back to the trunk **as soon as the task is archived**. Do not batch merges.
- Keep history **linear** (`--ff-only`); rebase before merging when there is a conflict.
- **The trunk only receives merges; never commit to it directly.** After a merge, **the first thing you
  do is switch to a new working branch** — do not keep working on the trunk.

**Criterion**: one PR should be reviewable in **a single focused sitting**. If it is not, it should have
been split — and the time to split is during task planning, not at PR time. Keep the reason for the
split in the repository (subtasks attached to a parent), **not only in the conversation where it was decided**.

**Why**

One project accumulated 137 commits on a single branch, interleaving six kinds of change: requirements,
design, protocol, tooling, product code, and process documents. Three consequences:

1. **Bisect stops working.** `git bisect` can only tell you "one of these 137", and since they span six
   areas, the commit it lands on is quite likely unrelated to the symptom.
2. **Revert granularity is too coarse.** Backing out one protocol change alone is impossible — it shares
   a history with the product-code changes.
3. **Review cost grows non-linearly.** Many commits are iterations of the same document whose
   **intermediate states have already been overwritten**, so reviewing commit by commit means reviewing
   content that no longer exists; reviewing the net diff instead discards the "why". **Being bad both
   ways is exactly the cost of batching.**

**Exception**: exploratory work may commit repeatedly on one branch, but before merging it must be
tidied into a readable history — or explicitly marked as a one-off exploration that is not expected to
be bisectable.
