# Firmware Spec Index

> MCU 固件任务开始前先读本入口。**默认只读 Tier 1 的 2 个文件**，其他全部按变更类型触发，不要一次性灌完整个 spec。

## 这套 spec 分两层，换芯片时结论不一样

本模板 `mcu-base` 里**只有一半内容是 STM32 专有的**（硅层在 STM32 上验证）。换芯片、换厂商时，
两层的处置完全不同——**先分清你要改的是哪一层**：

| 层 | 是什么 | 换芯片时 |
|---|---|---|
| **硅 / 工具链层** | 内存拓扑、DMA 与 cache、Flash 粒度与 ECC、外设寄存器、IAR/CubeMX 工程结构 | **必须逐条重核**，不能沿用 |
| **跨厂商流程层** | 角色分工与交叉复核、判据独立于实现、版本控制与提交规范、缺陷记录、任务流程、契约同步坑点 | **直接适用**，与芯片无关 |

按文件归属：

| 层 | 文件 |
|---|---|
| 硅 / 工具链 | [`memory-placement.md`](memory-placement.md)、[`uart-dma-protocol.md`](uart-dma-protocol.md)、[`storage-persistence.md`](storage-persistence.md)、[`directory-structure.md`](directory-structure.md)、[`project-context.md`](project-context.md)、[`pitfalls.md`](pitfalls.md) 的 Cheat Sheet 与 `PIT-DMA/MEM/PERIPH/PROJ/UIFS-*` |
| 跨厂商流程 | [`verification.md`](verification.md)、[`version-control.md`](version-control.md) 及其 git/svn 包、[`coding-standard.md`](coding-standard.md)、[`command-contracts.md`](command-contracts.md)、[`pitfalls.md`](pitfalls.md) 的 `PIT-SYNC/DOC-*`，以及 [`../guides/`](../guides/index.md) **全部** |

### GD32 等 STM32 同构芯片

流程层直接用。硅层**大部分可以借用，但必须逐条核对手册，不能按名字推断**——
借用时把「依据是什么」写进注释或任务记录，方便后来人复验。

> 一个实测教训：某 GD32L23x 项目在仿真里借用 STM32 的 UART 外设模型，
> 选了名字最像的那个（F1 布局 `SR@0x00/DR@0x04`），而 GD32L23x 实际是**新 STM32 布局**
> （`CTL0@0x00 ... STAT@0x1C/RDATA@0x24/TDATA@0x28`），驱动写控制寄存器会落到状态寄存器上。
> 换成 F7/G0 布局的模型后实测才对上。**同构不等于处处同构：先查偏移和中断号，再选型。**

## Tier 1 — 任务开始必读（轻量，~70 行）

| # | 文件 | 作用 |
|---|---|---|
| 1 | [`pitfalls-index.md`](pitfalls-index.md) | 按任务类型/症状快速定位高风险坑点 ID |
| 2 | [`project-context.md`](project-context.md) | 项目 MCU、工具链、中间件、文档归属 |

读完 Tier 1 后，agent 决定接下来要不要读 Tier 2 的哪些文件。**不要默认全读**。

## Tier 2 — 按变更类型触发

| 如果任务涉及 | 读取 |
|---|---|
| `pitfalls-index.md` 命中了具体条目 | [`pitfalls.md`](pitfalls.md) |
| 新增/重命名/移动源文件、IDE 工程成员同步 | [`directory-structure.md`](directory-structure.md) |
| 写或修改 C/C++ 代码、注释、API、外设逻辑 | [`coding-standard.md`](coding-standard.md) |
| 完成任务、选择验证命令、Markdown 同步检查 | [`verification.md`](verification.md) |
| Git/SVN 提交、版本号 bump、提交信息规范 | [`version-control.md`](version-control.md) |
| 大 buffer、linker、map、cache、DMA buffer、显示/存储内存 | [`memory-placement.md`](memory-placement.md) |
| UART DMA、idle callback、协议解析、TX complete、baud 切换 | [`uart-dma-protocol.md`](uart-dma-protocol.md) |
| FreeRTOS task、queue、ISR、watchdog、共享状态、文件系统上下文 | [`freertos-task-ownership.md`](freertos-task-ownership.md) |
| UI/显示、显示快照、生成 UI 文件、显示触发设备命令（不用 UI 的项目跳过） | [`ui-display.md`](ui-display.md) |
| 文件系统、Flash/EEPROM/SD/eMMC/SPI flash、日志、append-only 记录、持久化（无持久化的项目跳过） | [`storage-persistence.md`](storage-persistence.md) |
| 公开 command API、主机/UI/debug 触发设备命令、可选硬件 feature gate | [`command-contracts.md`](command-contracts.md) |
| 跨 F1/F4/H7 系列移植或对比、DMA buffer 区域选择、Flash 布局移植、cache 决策 | [`pitfalls.md`](pitfalls.md) 顶部 Cheat Sheet + 系列条目 |

## Pre-Development Checklist

- [ ] 当前任务涉及的模块已在 `pitfalls-index.md` 中查过
- [ ] PRD / Implementation Plan 已把相关 pitfall 转成检查项
- [ ] 跨 ISR / queue / task / parser / display / storage / command 的路径已写清楚
- [ ] 新增 `.c` 文件时同步 IAR `.ewp` 或 CubeIDE 工程文件
- [ ] 涉及 DMA / cache / RTOS / 协议解析时，明确 buffer 所有权和边界条件
- [ ] 涉及固件行为变化时，计划同步版本宏、设计文档和验证命令

## Quality Check

- [ ] 实现后重新对照相关 pitfall 条目
- [ ] 编译/检查命令已记录到 Git commit message 或任务 check 记录
- [ ] 发现可复发的新坑时，先写入项目本地 pitfall；可泛化时反哺模板
- [ ] 行为、架构、构建命令或版本规则变化已同步到 `doc/` 或 `.trellis/spec/`
