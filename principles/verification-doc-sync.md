# 文档同步与收尾检查

> **原则层收尾。** 接在各领域的构建命令与检查矩阵之后；这两节与工具链无关。

## Markdown Sync Check

Every source-code change needs a documentation sync decision. Update Markdown in the same change set when paths, behavior, architecture, style rules, build commands, version rules, or repeatable pitfalls change.

Common targets:

- `doc/软件设计说明_*.md`
- `doc/优化方案_*.md`
- `.trellis/spec/<domain>/`（MCU 项目即 `firmware/`）
- `.trellis/spec/guides/`
- project protocol documents
- source comments

## Cleanup

- Run cleanup scripts in dry-run mode first.
- Keep generated build output out of Git unless the project explicitly versions release artifacts.
- Read and write Markdown and source files as UTF-8 when Chinese text is involved.
