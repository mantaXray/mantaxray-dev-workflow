# Documentation Sync And Cleanup

> **Closing principle sections.** These follow each domain's build commands and check matrix; neither
> depends on a toolchain.

## Markdown Sync Check

Every source-code change needs a documentation sync decision. Update Markdown in the same change set
when paths, behavior, architecture, style rules, build commands, version rules, or repeatable pitfalls change.

Common targets:

- the project's design baseline document under `doc/`
- the project's optimisation-plan document under `doc/`
- this domain's spec directory under `.trellis/spec/`
- `.trellis/spec/guides/`
- project protocol documents
- source comments

## Cleanup

- Run cleanup scripts in dry-run mode first.
- Keep generated build output out of Git unless the project explicitly versions release artifacts.
- Read and write Markdown and source files as UTF-8 when non-ASCII text is involved.
