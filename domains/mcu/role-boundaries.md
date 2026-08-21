# 本领域的具体边界（MCU 固件）

> **领域层。** 上面那张分工表规定「谁写实现、谁写判据」；这里把它落到 MCU 固件的具体路径上。
> 换领域时替换的是这一节。

| | 判据侧（Claude） | 实现侧（Codex） |
|---|---|---|
| **可写路径** | `.trellis/tasks/**`、`doc/**`、`.trellis/spec/**`、`.trellis/workspace/**`；以及 `tools/**` 下的门禁脚本与仿真平台描述（`.repl` 等） | `Core/**`、`User/**`、`Drivers/**`、`Middlewares/**` 等全部产品 C/H 代码；单元测试；CubeMX 的 `USER CODE` 块 |
| **禁止触碰** | 任何产品 `.c` / `.h`（即使一行）、单元测试、`iarbuild` / `make` 等编译命令 | PRD 与方案文档、门禁脚本、仿真平台模型、golden vector |

**本领域的构建验证**：IAR Embedded Workbench 或 STM32CubeIDE+GCC，命令见 `verification.md`。

**本领域的交接件命名**：设计基线 `doc/软件设计说明_<scope>.md`、优化方案 `doc/优化方案_<YYYY-MM-DD>_<scope>.md`。
