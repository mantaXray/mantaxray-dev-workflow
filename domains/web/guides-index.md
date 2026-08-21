# Process Guides Index

> This layer is stack-independent: it still applies after a change of framework or language.
> Stack-specific conventions live in the `web/` directory.

| Guide | Covers | When to read |
|---|---|---|
| [`claude-codex-collaboration.md`](claude-codex-collaboration.md) | Criteria/implementation split, handoff artefacts, cross-review | Before starting work |
| [`task-process.md`](task-process.md) | Task phases and deliverables | Creating a task, finishing one |
| [`reuse-guide.md`](reuse-guide.md) | Look for what exists before adding | Before adding styles, scripts, or page structure |
| [`data-flow-guide.md`](data-flow-guide.md) | How many layers one change touches | Changes spanning HTML / styles / scripts / copy |
| [`defect-log.md`](defect-log.md) | How to keep a defect log, and its two disciplines | When review finds something |
| [`doc-writing-guide.md`](doc-writing-guide.md) | Style, terminology threshold, layout, self-check for documents people review | Writing any reviewed document |
| [`spec-document-set.md`](spec-document-set.md) | Which documents a formally reviewed project keeps, and which one owns what | Projects with review, freeze, or archiving |

## Why "Thinking" Guides

Most defects come from **not having thought of it**, not from lacking skill:

- Did not think the change also touches structure, styles, script, and copy -> half-finished result
- Did not think a token or utility class already existed -> hardcoded a value that will drift
- Did not think the shared block must match on every page -> pages diverge

**Asking the right question before starting is far cheaper than debugging afterwards.**
