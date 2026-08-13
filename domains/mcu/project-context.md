# Project Context

> Fill this file after installing the template. Keep it short; it is the first place an agent checks before touching firmware.
>
> 部分字段应当与 `AGENTS.md` 顶部的 `MCU-BOOTSTRAP:*` marker 保持一致：以 marker 为权威源，本文件展开成人类可读的说明。

## Project Facts

- Project code:
- MCU family and exact part:
- **MCU series** (F1 / F4 / H7 / multi): _matches `MCU-BOOTSTRAP:SERIES` marker_
- Board or hardware revision:
- **Toolchain** (IAR / STM32CubeIDE / mixed): _matches `MCU-BOOTSTRAP:TOOLCHAIN` marker_
- CubeMX model file:
- Middleware in use: HAL, FreeRTOS, filesystem, UI/display, USB, TCP/IP, or none
- Main firmware entry points:
- Build command:

## File Header Values

[`coding-standard.md`](coding-standard.md) §3.1 的文件头模板里那几个 `{{...}}` 占位符，
**在这里填一次**，全项目通用——不要每个源文件各写各的，也不需要额外的本地副本：

- `{{ORGANIZATION}}`:
- `{{AUTHOR}}`:
- `{{PROJECT_YEAR}}`: _项目工作年，不一定是当前自然年_

> 模板仓库是公开的，所以那边只发占位符；真实姓名与组织名属于项目事实，
> 落在本文件（随项目走，不回流模板）。**回流规则见模板仓库的坑点反哺 SOP。**

## Series Cheat Sheet Quick Link

确认了 MCU series 之后，所有涉及 DMA buffer 放置、cache、Flash 布局的任务先看 [`pitfalls.md`](pitfalls.md) 顶部 Cheat Sheet 的对应列，再决定写哪些 `PIT-*` ID 进 PRD：

- `F1` → 单 SRAM / 无 cache / page erase
- `F4` → 避开 CCM 做 DMA / 不均 sector
- `H7` → DTCM 不可 DMA / D-Cache 维护 / 128 KB sector + ECC
- `multi` → 三列都要对照

## Documentation Ownership

- Project-level design docs live under `doc/`.
- Trellis shared rules live under `.trellis/spec/`.
- Local reference inputs live under ignored folders such as `ref_docs/` or `ref_doc/`.
- When local reference material becomes implementation guidance, distill it into design docs, Trellis specs, source comments, or tests instead of committing raw private/vendor dumps.

## Before Coding

- Confirm the **MCU series** column and Cheat Sheet row you will follow.
- Confirm the active **toolchain** and generated-code boundary; build commands per toolchain live in [`verification.md`](verification.md).
- Confirm which task owns each UART, storage path, display path, and shared buffer.
- Confirm whether the change affects version macros, protocols, memory placement, or project docs.
