# MCU Pitfalls Index

> 这是坑点知识库的快速入口。任务开始前先按关键词扫本页，再跳到 [`pitfalls.md`](pitfalls.md) 的对应章节。
>
> 当某分类规则数量超过 10 条时，拆到 `firmware/pitfalls-<category>.md` 同级文件；本索引仍保持短小。

## 快速索引

| 如果任务涉及 | 先看 |
|---|---|
| 新项目初始化、Git/SVN、生成物、参考资料 | `PIT-REPO-*` |
| CubeMX、IAR 工程、`.ioc`、`.ewp`、active path | `PIT-PROJ-*` |
| UART、DMA、cache、协议解析 | `PIT-DMA-*`、`PIT-PROTO-*` |
| FreeRTOS、ISR、看门狗、共享状态 | `PIT-RTOS-*` |
| 大数组、SRAM/DTCM/AXI/SDRAM、map 文件 | `PIT-MEM-*` |
| I2C/SPI 传感器、Flash、RTC/backup | `PIT-PERIPH-*` |
| UI/display、日志、文件系统、持久化 | `PIT-UIFS-*` |
| 改需求/设计/协议里的取值或位定义、批量整改评审意见、写交接给别人执行的计划 | `PIT-SYNC-*` |
| 文档同步、spec 更新、项目坑点反哺 | `PIT-DOC-*` |

## 症状入口

| 症状 | 优先排查 |
|---|---|
| 本地编译通过但同事缺文件 | `.ewp` / `.cproject` 工程成员未同步，见 `PIT-PROJ-001` |
| 串口偶发丢包、粘包、解析错帧 | DMA 分片/多帧/跨帧处理，见 `PIT-DMA-001` |
| H7 DMA 数据偶发旧值 / 读到 0 | cache clean/invalidate 顺序与对齐，见 `PIT-DMA-002`、`PIT-DMA-003` |
| H7 启动 DMA 后挂死或拿到错误数据 | buffer 落在 DTCM 或 D3 域，见 `PIT-DMA-004`、`PIT-MEM-003` |
| F4 启动 DMA 后挂死或拿到错误数据 | buffer 落在 CCM RAM，见 `PIT-DMA-005`、`PIT-RTOS-004` |
| H7 Flash 第二次写同一地址直接 fault | flash word ECC 锁定，见 `PIT-PERIPH-004` |
| 跨系列移植后 Flash 持久化布局不对齐 | sector/word 粒度差异，见 `PIT-PERIPH-003` |
| SD/文件系统 DMA 读写偶发数据错乱 | buffer 区域与对齐，见 `PIT-UIFS-002` |
| 新功能运行一段时间后 watchdog reset | 长循环、任务心跳、阻塞 API，见 `PIT-RTOS-001` |
| SVN 提交混入 AI/Trellis 或构建产物 | Git/SVN 边界和 `svn:ignore`，见 `PIT-REPO-001` |
| 文档和代码越做越不一致 | 任务收尾缺少 spec/doc sync，见 `PIT-DOC-001` |
| 契约改了但单测全绿 / 旧值被断言成正确 | 只改了文档没改代码，测试照旧实现写，见 `PIT-SYNC-001` |
| 执行方照计划做却链接失败、或另起了一套构建路径 | 计划里对工具行为的断言没核实过，见 `PIT-SYNC-003` |

## 系列差异速查（F1 / F4 / H7）

> 详细对照表在 [`pitfalls.md`](pitfalls.md) 顶部 Cheat Sheet。本表只给"做这件事时按系列走哪条规则"的指针。

| 任务/外设 | F1 | F4 | H7 | 参考 |
|---|---|---|---|---|
| DMA buffer 内存区 | 任意 SRAM | 避开 CCM | 避开 DTCM；跨域选 AXI/SRAM1~3 | `PIT-DMA-003`、`PIT-DMA-004`、`PIT-DMA-005`、`PIT-MEM-003` |
| Cache 维护 | N/A | N/A | 配对 clean/invalidate，32 字节对齐 | `PIT-DMA-003` |
| Flash 写入与擦除 | 1/2 KB page，half-word | 不均 sector，byte~word | 128 KB sector，32 字节 word，ECC | `PIT-PERIPH-003`、`PIT-PERIPH-004` |
| FreeRTOS heap 放置 | 任意 SRAM | 不放 CCM（除非纯 CPU 对象）| 优先 DTCM，DMA buffer 另放 | `PIT-RTOS-004` |
| SD/SDMMC + 文件系统 buffer | 任意 SRAM | 不放 CCM | 不放 DTCM，按 32 字节对齐 | `PIT-UIFS-002` |

PRD/Implementation Plan 必须明确写出目标系列。若代码要跨系列复用，把上表每行的 buffer/heap 放置策略全部列出，不要默认沿用旧系列的假设。

## 使用规则

- 任务开始：把命中的 pitfall ID 写进 PRD 或实现检查清单。
- 实现阶段：不要只读标题，必须打开 `pitfalls.md` 看完整规则。
- 收尾阶段：如果出现新坑，先写项目本地记录；能泛化的再反哺模板。
