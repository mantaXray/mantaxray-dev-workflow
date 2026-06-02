# Firmware Memory Placement

> Use this guide for large static objects, DMA buffers, task stacks, linker edits, cacheable memory, display buffers, storage buffers, and map-file reviews.

## Memory Ownership Rules

- Do not let large `static` or global objects silently consume the default RAM region.
- Record the intended memory area for large buffers, persistent state, DMA buffers, display buffers, and filesystem buffers.
- Keep CPU-only state, DMA-facing buffers, display-facing buffers, and low-power/backup state in areas that match the MCU memory map.
- Low-end MCU projects may have only one SRAM region, but the ownership note still matters for future ports.

## Section Selection

Choose placement by access pattern, not only by size:

| Object type | Placement intent |
|---|---|
| CPU-only parser, command, status, or context state | General-purpose SRAM away from scarce stack/heap regions when possible |
| DMA-facing RX/TX buffer | DMA-accessible SRAM with required alignment and cache maintenance |
| UI/display frame or draw buffer | Display-capable memory documented by the BSP/linker script |
| Filesystem/log/storage state | Non-DMA application memory unless a driver requires DMA access |
| Backup/RTC retention data | Backup or retention domain, with reset behavior documented |

## Series-Specific Section Selection (F1 / F4 / H7)

按目标系列把上表"intent"落到具体内存区。完整对照见 [`pitfalls.md`](pitfalls.md) 顶部 Cheat Sheet 和 `PIT-MEM-003`。

| 对象类别 | F1 | F4 | H7 |
|---|---|---|---|
| CPU-only 工作变量 / 解析器状态 | 任意 SRAM | **CCM** 优先（省 SRAM1）| **DTCM** 优先（最快） |
| DMA RX/TX buffer | 任意 SRAM | SRAM1/2/3（**不放 CCM**, 见 `PIT-DMA-005`）| AXI SRAM 或 SRAM1~3（**不放 DTCM**, 见 `PIT-DMA-004`）|
| BDMA / D3 外设 buffer（LPUART1/I2C4/SPI6 等）| — | — | **SRAM4** (`0x3800_0000`) |
| FreeRTOS heap | 任意 SRAM | CCM 或 SRAM1（见 `PIT-RTOS-004`）| DTCM（仅纯 CPU 对象）或 AXI SRAM |
| SD/SDMMC + 文件系统 buffer | 任意 SRAM | 不放 CCM | 不放 DTCM，32 字节对齐（见 `PIT-UIFS-002`）|
| Backup / 跨 VBAT 持久状态 | BKPSRAM (若有) | BKPSRAM | BKPSRAM |
| 大显示帧 / 外置 RAM | — | FSMC/FMC SDRAM | FMC SDRAM 或 AXI SRAM |

跨系列移植时，必须重新审视每个大 buffer 的放置；不能假设 F4 的 CCM 用法在 H7 上同样安全（CCM 在 H7 不存在，对应概念是 DTCM 但 DMA 行为不同）。

## DMA And Cache Rules

- DMA-facing buffers need the MCU's required alignment, commonly cache-line alignment on cache MCUs.
- CPU code invalidates cache before reading data written by DMA.
- CPU code cleans cache before starting DMA from CPU-written TX backing.
- Queue descriptors may reference shared buffers only while ownership prevents reuse.
- Moving a DMA buffer to a new region requires rechecking peripheral access, MPU/cache attributes, and alignment.

### H7 D-Cache Maintenance Pattern

H7 启用 D-Cache（默认开启）后，所有跨 CPU/DMA owner 的 buffer 必须满足下列时序，详细规则见 `PIT-DMA-003`：

```c
/* buffer 与长度按 32 字节（cache line）对齐 */
__attribute__((aligned(32))) static uint8_t txBuf[BUF_LEN_32B_ALIGNED];
__attribute__((aligned(32))) static uint8_t rxBuf[BUF_LEN_32B_ALIGNED];

/* TX: CPU 写入 → 启动 DMA 之前 clean */
fillTxPayload(txBuf, len);
SCB_CleanDCache_by_Addr((uint32_t *)txBuf, ALIGN_UP_32(len));
HAL_UART_Transmit_DMA(&huart, txBuf, len);

/* RX: DMA 完成 → CPU 读取之前 invalidate */
/* 在 RX complete callback 或 task wake-up 后 */
SCB_InvalidateDCache_by_Addr((uint32_t *)rxBuf, ALIGN_UP_32(len));
parseFrame(rxBuf, len);
```

替代方案：把整段 buffer 划进 MPU 配置的 noncacheable 区，省掉显式维护；代价是失去 cache 收益，适合频繁短帧或硬实时路径。两种方案在同一 buffer 上不要混用。

## Map-File Check

After an IAR or linker rebuild that changes buffers, stacks, memory sections, or large static objects:

1. Open the map file or equivalent memory report.
2. Find default RAM, stack, heap, and named section usage.
3. Look for unexpectedly large `.bss` or `.data` objects in scarce regions.
4. Treat meaningful RAM swings as review items, especially when task stacks, parsers, display, storage, or DMA buffers changed.
5. Record the result or the reason a build/map check was not possible.

## Pre-Commit Checklist

- [ ] Every new large or persistent object has intentional placement or a documented default-RAM reason.
- [ ] DMA-facing buffers have alignment and clean/invalidate rules.
- [ ] Display memory is not consumed by unrelated storage/log/protocol state.
- [ ] Map-file output or a skipped-build reason is recorded when memory placement changed.
