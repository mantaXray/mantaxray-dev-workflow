# MCU Trellis Guides Index

> Use this index for process and reasoning guides. Firmware implementation rules live under `../firmware/`.
>
> **Everything in this directory is the vendor-neutral process layer** — none of it depends on the MCU
> family or toolchain, so it carries over unchanged to GD32, other Cortex-M parts, or a different vendor.
> The silicon/toolchain layer and what to recheck when the chip changes are mapped in
> [`../firmware/index.md`](../firmware/index.md).

## When To Read

| Situation | Read |
|---|---|
| Starting any firmware task | [`../firmware/index.md`](../firmware/index.md) |
| Mapping ISR, queue, task, parser, display, storage, or command paths | [`firmware-data-flow-guide.md`](firmware-data-flow-guide.md) |
| Adding helpers, constants, drivers, parsers, or repeated logic | [`firmware-reuse-guide.md`](firmware-reuse-guide.md) |
| Creating PRD, research notes, implement/check context, or finishing a task | [`task-process.md`](task-process.md) |
| Coordinating Claude/Codex or single-agent task/code phases | [`claude-codex-collaboration.md`](claude-codex-collaboration.md) |
| Recording defects so "is AI-assisted development trustworthy" becomes checkable data | [`defect-log.md`](defect-log.md) |
| Writing any document meant for human review (requirements, design, protocol, review records) | [`doc-writing-guide.md`](doc-writing-guide.md) |
| Setting up the document set of a project that needs formal review, freeze, or archiving | [`spec-document-set.md`](spec-document-set.md) |
| Debugging by observed symptoms | [`debug-symptom-index.md`](debug-symptom-index.md) |

> Bootstrap 流程、坑点反哺、外部知识库等模板维护文档不再随 spec 发到下游项目，移到了模板仓库 `docs/` 目录（仅维护者参考）。

## Default Task Start

1. Read `../firmware/index.md`.
2. Search `../firmware/pitfalls-index.md` for relevant pitfall IDs.
3. If the task crosses modules or contexts, write a short data-flow map before editing.
4. Search existing code/specs before adding new helpers or constants.

