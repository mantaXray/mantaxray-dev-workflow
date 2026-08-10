# MCU Firmware Pitfalls

> 本文件记录可跨 MCU 项目复用的坑点规则。只写可预防、可检查、可泛化的内容；不要写项目代号、客户信息、具体寄存器编号、现场日期或专有协议字段。

## 契约与实现同步(SYNC)

### PIT-SYNC-001 - 改契约时同步核查已落地的代码
- **规则**: 修改需求/设计/协议里的**具体取值或位定义**后,立刻按关键词全文搜代码,确认已实现的地方跟着改;不能只改文档就算完。
- **触发**: 批量整改评审或自查意见、调整默认值/阈值/位图定义/枚举取值。
- **失败模式**: 文档改了、代码没改,而**测试是照旧实现写的,会把旧值断言为正确**——单测全绿,错误反被固化成基线。
- **检查**: 改动涉及的每个取值/位名,在源码与测试下全文搜一遍;文档内部也要搜。
- **搜新术语不够,还要搜被取代的旧表述。** 有一次改某个状态位的语义时搜的是新位名,改对了两处,**漏掉的第三处整段没出现那个位名**,它写的是被取代的旧描述。
- **写完变更记录后,回到正文确认被记录的内容真的改了。** 变更记录是"我打算改什么",不是"我改了什么";更糟的是变更记录看起来已说明这事改过,反倒降低了旁人再去核对正文的可能。

> 同一类错在一个项目里发生了三次(文档改了代码没改 / 漏掉不含关键词的旧表述 / 改了变更记录没改正文),
> 三次都在批量整改中,都是"主表述改了、连带处没改"。**批量整改收尾时要有一道独立的核对,不能改完就走。**

### PIT-SYNC-002 - 契约自相矛盾时不许动代码
- **规则**: 发现同一份文档前后打架,**先修文档再改实现**。
- **触发**: 复核或走查指出契约冲突。
- **失败模式**: 实现照哪半边改都能自证"符合文档",改完更难查出来。
- **检查**: 修完后确认冲突两侧都已一致,再把实现任务交出去。

### PIT-SYNC-003 - 交接件里对工具行为与能力的断言必须核对过再写
- **规则**: 写给别人执行的计划里,凡涉及"某工具会自动做什么 / 支持什么 / 不用管什么",**打开那个文件或跑一条命令确认后再写**,不凭印象。
- **触发**: 写 `implement.md`、交接说明、上手文档;把某项验证列为"核心成果"时尤其要先探。
- **失败模式**:
  - **半对半错的断言最危险**。曾写"测试运行器会自动发现新用例"——用例文件确实自动发现,但**被测源码目录是写死的**,前半句成立让整句读起来完全可信。执行方照做会链接失败,而计划又禁止他改运行器,**他会被迫另起一条构建路径绕开**,留下第二套并行的构建方式。
  - **把工具能力假设大了**。曾把"仿真里跑通某条硬件链路"列为核心成果,开工才发现仿真器的外设模型根本不产生对应的请求信号,做不到;而该目标的另一半又与既有单测重复。
- **检查**: 断言里出现"自动""支持""不用管""已就绪"这类词时,回到源文件核实或跑一条命令验证。**范围与目标要对照一遍**——"达成这个目标需要动哪些文件"与"允许动哪些文件"必须相容。

---

## How To Use This File

- 任务开始前先读 [`pitfalls-index.md`](pitfalls-index.md)，再跳到相关条目。
- PRD / Implementation Plan 中引用 pitfall ID，例如 `PIT-DMA-001`。
- 如果某条规则与项目实际冲突，以项目本地 spec 为准，并在任务收尾时更新项目 spec。
- 新 lesson 先进入项目本地 pitfall；跨项目可复用后再反哺本模板。
- 本文件保持精简；当单个章节规则数量超过 10 条时，把该章节拆到 `firmware/pitfalls-<category>.md` 同级文件，并更新本文件章节链接和 [`pitfalls-index.md`](pitfalls-index.md)。

---

## MCU Series Cheat Sheet (F1 / F4 / H7)

> 本节是三系列差异速查；具体规则见后面带 `[F1] [F4] [H7]` 标签的条目。没有标签的条目三系列通用。

| 维度 | F1 (Cortex-M3) | F4 (Cortex-M4F) | H7 (Cortex-M7) |
|---|---|---|---|
| 最高主频 | 72 MHz | 168~180 MHz | 400~480 MHz |
| SRAM 拓扑 | 单块 SRAM (20~96 KB) | SRAM1/2/3 + CCM 64 KB + BKPSRAM | DTCM 128 KB + ITCM + AXI SRAM 512 KB + SRAM1~3 (D2) + SRAM4 (D3) + BKPSRAM |
| Cache | 无 | 无 D-Cache（仅 Flash ART 加速器）| L1 I-Cache + L1 D-Cache（默认 writeback）|
| DMA buffer 可放区 | 任意 SRAM | 任意 SRAM **除 CCM** | AXI SRAM / SRAM1~3 / SRAM4(BDMA)；**DTCM 不可** |
| DMA 控制器 | DMA1/2（channel）| DMA1/2（stream + channel）| DMA1/2 + BDMA(D3) + MDMA |
| Flash 擦除单位 | 1 KB 或 2 KB page | 不均 sector（16K × 4 + 64K + 128K × N）| 固定 128 KB sector |
| Flash 写粒度 | half-word（16-bit），需半字对齐 | byte/half-word/word（受 VDD 与 PSIZE 限制）| flash word = 256-bit / 32 字节，整组一次写入 |
| Flash ECC 重写限制 | 无 | 无 | 同一 flash word 仅可写一次（除非保持全 0xFF）|

落具体条目时，凡涉及 DMA buffer 放置、cache、Flash 持久化布局、RTOS heap/stack 内存域，必须先确认目标系列，不要把 H7 假设套到 F1，也不要把 F4 经验直接搬到 H7。

---

## Repository And Tooling

### PIT-REPO-001 - Git/SVN 边界必须先定清楚

AI/Trellis 配置、`doc/`、`.gitignore` 只上 Git，不上 SVN；源码、工程文件、发布产物按项目约定双轨保留。提交 SVN 前必须显式检查 `svn status`，不要把 `.trellis/`、`.claude/`、`.codex/`、`doc/`、构建产物混进去。

### PIT-REPO-002 - Ignore 规则只忽略本地状态，不忽略共享 spec

`.trellis/spec/`、`.trellis/tasks/` 是团队共享上下文，不应被 Git ignore。可以忽略 `.trellis/workspace/*/journal-*.md`、`.trellis/.runtime/`、`.trellis/.backup-*/` 等本地状态。

### PIT-REPO-003 - 发布产物例外要放在 ignore 之后

如果用 `*.hex`、`*.bin`、`*.out` 忽略构建泄漏，必须先写 ignore，再写 `!Bin/*.hex`、`!Bin/*.bin`、`!Bin/*.out`。顺序反了会导致发布产物继续被忽略。

---

## CubeMX, IAR, And Active Paths

### PIT-PROJ-001 - 新增源文件必须同步工程成员

新增 `.c` 文件后，除了 Git/SVN add，还要确认 IAR `.ewp` 或 CubeIDE `.cproject` 已加入该文件。否则本机命令行可能没覆盖到，或同事打开 IDE 后缺模块。

### PIT-PROJ-002 - CubeMX 生成区只改 USER CODE 区块

CubeMX 管理的文件只能在 `USER CODE` 区块内写项目代码。生成区外的手工改动会在重新生成时丢失；需要持久化的架构约定应写入 `.ioc`、工程配置或项目 spec。

### PIT-PROJ-003 - 克隆项目后先清 active path 和项目代号

从旧项目复制时，必须检查 `.ewp/.eww`、`.ioc`、`.project/.cproject`、`*.code-workspace`、`Bin/` 发布命名和 SVN log 前缀。不要让旧项目路径或代号残留到新项目。

---

## UART, DMA, Cache, And Protocols

### PIT-DMA-001 - DMA 接收必须覆盖分片、多帧、跨帧

UART/DMA 回调可能一次只到半帧，也可能一次到多帧，还可能一帧跨多次回调。解析器必须有累积 buffer、长度上限和重同步策略，不能假设“一次回调一帧”。

### PIT-DMA-002 - Cache MCU 上 DMA buffer 要明确内存区和维护规则

STM32H7 等带 cache 的 MCU 中，DMA buffer 必须记录所在内存区、对齐、clean/invalidate 时机和 producer/consumer 所有权。低端无 cache MCU 可以简化，但不要把无 cache 假设写进通用驱动。

### PIT-DMA-003 [H7] - D-Cache + DMA buffer 必须配对维护

启用 D-Cache 时：

- DMA TX 启动前先 `SCB_CleanDCache_by_Addr(buf, len)`，保证 CPU 写入回内存
- DMA RX 完成后先 `SCB_InvalidateDCache_by_Addr(buf, len)` 再读
- buffer 起始地址、长度都按 32 字节（cache line）对齐，否则 invalidate 会影响相邻变量
- 替代方案：用 MPU 把 buffer 区段配成 noncacheable，省掉维护，代价是失去 cache 收益
- 同一 buffer 在 CPU/DMA 之间往返时，每次切换 owner 都要维护一次，不能只在初始化时做一次

### PIT-DMA-004 [H7] - DTCM 与 D3 域 RAM 不能给所有 DMA 用

- DTCM (`0x2000_0000`) CPU 访问最快，但 **DMA1/DMA2 不能访问**，只有 MDMA 部分场景可达
- SRAM4 (`0x3800_0000`) 在 D3 域，只有 BDMA 与 D3 外设（LPUART1、I2C4、SPI6、LPTIM 等）可访问，DMA1/2 走不到
- 跨域通用 buffer 放 AXI SRAM (`0x2400_0000`) 或 SRAM1~3 (`0x3000_0000`)
- 声明 DMA buffer 时同时记录：外设、所属 DMA 控制器、buffer 所在 RAM 域，三者必须可达

### PIT-DMA-005 [F4] - CCM RAM 是 CPU-only，不能放 DMA buffer

- CCM (`0x1000_0000`, 64 KB) 仅 Cortex-M4 内核可访问，DMA 控制器读写会拿到错误数据或挂死
- 可以放：task stack、不参与 DMA 的工作变量、查表常量、纯 CPU 中间状态
- 不要放：UART/SDIO/SPI/I2C 的 DMA buffer、Ethernet 描述符与 frame buffer、USB endpoint buffer
- FreeRTOS heap 放 CCM 时，所有用 `pvPortMalloc` 申请的对象都不能给 DMA，必须用静态变量另开分区

### PIT-PROTO-001 - 协议解析先验证再使用 payload

使用 payload 字段前必须先验证 delimiter、声明长度、最大 payload、CRC/checksum、字节序和命令合法性。任何失败路径都要丢弃或重同步，不能半解析半执行业务。

### PIT-PROTO-002 - 寄存器映射变更默认新增不破坏

Modbus 或主机协议寄存器变更时，默认保留旧编号和语义；新增功能使用未占用区域。破坏性变更必须有 PRD 明确授权，并同步主机端协议文档。

---

## RTOS, Watchdog, And Shared State

### PIT-RTOS-001 - 长循环和等待路径必须让出调度或喂狗

FreeRTOS 任务中的长循环、轮询等待、批处理和重试逻辑要有 `osDelay()`、超时退出或喂狗策略。不能用忙等拖死同优先级任务。

### PIT-RTOS-002 - ISR 只做短路径，跨上下文用 FromISR API

ISR 内不要做阻塞、长计算、文件系统操作或复杂协议解析。需要通知任务时使用符合中断优先级限制的 `*FromISR` API，并检查 queue/semaphore handle 非 `NULL`。

### PIT-RTOS-003 - 共享状态要有单写者或快照边界

传感器数据、协议状态、UI 展示状态等共享结构要明确单写者、锁、临界区或快照复制。不要让多个任务直接读写同一结构再靠”访问很快”碰运气。

### PIT-RTOS-004 [F4/H7] - FreeRTOS heap 和 task stack 的内存域选择

- F4：
  - heap 放 CCM 能省下 SRAM1，但所有 `pvPortMalloc` 出来的对象都不能给 DMA；DMA buffer 用 `__attribute__((section(“.sram1”)))` 或类似手段静态分区放到非 CCM SRAM
  - task stack 可以放 CCM（栈不参与 DMA），队列 payload 若被 DMA 访问则不行
- H7：
  - task stack 与 heap 进 DTCM 性能最好，但只能装纯 CPU 对象
  - 任务间通信 buffer（队列 payload、协议帧、IPC 区）若会被 DMA 访问，必须放 AXI SRAM 或 SRAM1~3
  - 与 D-Cache 配合：communication buffer 每次切换 owner 都要按 `PIT-DMA-003` 维护，或整段放进 noncacheable MPU 区
- 通用：不要在栈上临时声明数组当 DMA buffer，函数返回后内存复用会撕碎 DMA 事务

---

## Memory Placement

### PIT-MEM-001 - 大 buffer 必须说明放置区域

大数组、DMA buffer、帧缓存、日志缓存要说明放在 DTCM、SRAM、AXI、SDRAM 或其他区域。涉及 DMA 时确认该区域可被外设访问；涉及 cache 时确认维护策略。

### PIT-MEM-002 - 内存变化要看 map 文件或等价输出

新增大对象、UI/display buffer、文件系统 cache、协议缓存后，要检查 map 文件或编译输出中的 RAM/flash 占用。不要只看 C 文件大小判断风险。

### PIT-MEM-003 - SRAM 拓扑选择按系列对照

完整对照见本文件顶部 Cheat Sheet。落到 PRD/Implementation Plan 时：

- F1：单 SRAM，无需区分，只关心总容量是否够装大 buffer
- F4：CCM 划给纯 CPU 对象（见 `PIT-DMA-005`）；SRAM1/2/3 装 DMA buffer、协议帧、外设描述符；BKPSRAM 装跨 VBAT 的少量状态
- H7：DMA buffer 进 AXI SRAM 或 SRAM1~3；BDMA/D3 外设 buffer 进 SRAM4；DTCM 留给关键 CPU 路径（FreeRTOS heap 上的纯 CPU 对象、解析器工作区、栈）；BKPSRAM 装跨 VBAT 状态

跨系列移植代码时，把每个大 buffer 的"放在哪个区、为什么"列成表，不要默认沿用旧系列的放置策略。

---

## Sensors, Display, Storage

### PIT-PERIPH-001 - I2C 地址统一按 7-bit 输入

传感器驱动 API 默认接收 7-bit I2C 地址，在 HAL 调用前由驱动内部左移。不要在调用层混用 7-bit 和 8-bit 地址。

### PIT-PERIPH-002 - Flash 写入必须有页边界和失败策略

Flash 持久化要明确页范围、对齐、擦写粒度、掉电风险、失败重试或回滚策略。不要把校准参数和运行日志写进未文档化地址。

### PIT-PERIPH-003 - Flash 擦除单位与写粒度按系列处理

- F1：page = 1 KB（中容量）或 2 KB（大容量）；写粒度 half-word（16-bit），地址与数据都需半字对齐；编程电压宽
- F4：sector 大小不均（典型 16 KB × 4 + 64 KB × 1 + 128 KB × N），擦除必须按整 sector；写粒度由 `FLASH_PSIZE` 决定，受 VDD 限制（低压时只能 byte 写）
- H7：sector 固定 128 KB；写必须以 flash word（256-bit = 32 字节）为单位整组写入，单次写完不能再写同 word（见 `PIT-PERIPH-004`）

设计 Flash 持久化布局（参数区、日志区、OTA 备份区）时必须按目标系列对齐 sector/word 边界；跨系列复用同一字节级 API 会在 H7 上直接挂掉。

### PIT-PERIPH-004 [H7] - Flash ECC 禁止同一 flash word 多次写入

- H7 Flash 默认开启 ECC，每个 256-bit flash word 的 ECC 校验码在第一次写入时锁定
- 同一 word 二次写入（即使只翻一个 bit）会触发 ECC 错误：读出未知值或总线挂死
- append-only 日志、计数器递增、状态位 in-place 翻转都不能在 word 内做；改成"一个 word 写满后跳到下一 word"或"擦整个 sector 重写"
- 保持全 0xFF 的 word 视为"未写"，可以一次写满；写过的 word 在下次 sector 擦除前不要碰

### PIT-UIFS-001 - UI/display 和 storage 要串行化访问边界

UI 对象更新应集中在 UI 线程或受控回调中；文件系统、Flash、日志轮转或其他持久化访问要明确串行化策略。不要让多个任务同时操作同一文件、同一持久化区域或同一 UI 对象。

### PIT-UIFS-002 [F4/H7] - SD/SDIO/SDMMC + 文件系统 buffer 不能放 CPU-only 区

- SDIO/SDMMC 走 DMA，buffer 不能落在 F4 CCM 或 H7 DTCM；文件系统驱动的 work buffer、扇区缓存、文件读写 API 的用户 buffer 都要满足同一约束
- H7：SDMMC1 在 D1 域，SDMMC2 在 D2 域；走 DMA1/2 时确认外设与 buffer 所在 RAM 域可达（见 `PIT-DMA-004`）
- H7：buffer 起始地址、长度按 32 字节对齐，cache 维护按 `PIT-DMA-003` 处理；或把整段 buffer 配成 noncacheable MPU 区
- FreeRTOS 上的 SD task 栈可以放 CCM/DTCM，但临时借栈上数组做 DMA buffer 是错的

---

## Documentation Sync

### PIT-DOC-001 - 行为变化必须同步设计基线或 spec

如果代码改变了状态机、协议、寄存器映射、版本规则、构建命令或目录约定，任务收尾时必须更新 `doc/软件设计说明_*.md` 或 `.trellis/spec/`。不能只靠 commit message 记录。

### PIT-DOC-002 - 本地 pitfall 和模板 pitfall 分层维护

项目本地 pitfall 记录现场事实和项目特化经验；模板 pitfall 只保留跨项目可复用规则。反哺前必须去掉项目代号、客户信息、具体寄存器编号和一次性现象。
