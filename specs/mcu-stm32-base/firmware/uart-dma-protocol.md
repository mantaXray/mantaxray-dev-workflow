# UART DMA And Protocol Boundaries

> Use this guide for UART RX/TX DMA, idle callbacks, TX-complete callbacks, protocol parsers, runtime baud changes, and command services.

## Receive Path Rules

- Never assume a UART idle/Rx event callback contains one complete protocol frame.
- Parsers must tolerate partial frames, multiple frames in one callback, and payloads split across callbacks.
- ISR paths may copy bounded fragments, update lightweight diagnostics, maintain cache, and enqueue descriptors.
- Protocol parsing, logging, UART reconfiguration, storage work, and blocking waits belong in task context.
- Queues should carry descriptors such as source, length, command, buffer ID, and backing pointer; do not queue large protocol arrays by value.
- Do not pass a reusable DMA RX buffer pointer to a task unless ownership prevents reuse until the task releases it.

## Transmit Path Rules

- A HAL-style TX-complete callback is often global; dispatch affected UARTs by instance or link record.
- TX-complete callbacks may release a slot, start the next frame, or set a pending flag.
- TX-complete callbacks must not block, print logs, wait, or reinitialize UARTs.
- Runtime baud-rate changes complete in task context. ISR code records only a pending switch.
- Public command APIs that may queue or start DMA TX are thread-context APIs.
- Blocking chunked sends that need exclusive bus ownership must suppress normal FIFO continuation and track ownership generation.

## Protocol Contracts

- Validate delimiter/header, declared length, maximum payload, CRC/checksum, command ID, and endian conversion before reading payload fields.
- Parser output pointers are valid only for their documented lifetime. Copy data immediately when callers need to retain it.
- Protocol modules should expose clear good/base/bad cases and regression tests for malformed frames.

## Link Separation

- Keep debug/log links, host links, module links, and internal command links separate in documentation.
- Do not route debug text commands through business data queues.
- Floating or optional UART RX lines need a safe idle level when hardware allows it.

## Vendor Library Portability Boundary

- Protocol parsers/builders should stay HAL-free and vendor-library free.
- UI/display, protocol, and business-state code should not call raw UART HAL/DMA functions directly.
- Route TX through command services, RX through generated/Core callback dispatch plus task-owned parsers, and board operations through BSP or narrow wrappers.

## Buffer Placement And Cache (Series-Specific)

UART DMA buffer 的放置与维护按目标系列处理。完整规则见 [`memory-placement.md`](memory-placement.md) 和 `PIT-DMA-003`~`005`。

- **F1**：单 SRAM，buffer 放哪都行；只关心对齐和总容量
- **F4**：buffer 放 SRAM1/2/3；**不能放 CCM** (`0x1000_0000`)，否则 DMA 拿不到数据。若 FreeRTOS heap 在 CCM，UART buffer 必须用静态变量另开非 CCM 分区
- **H7**：
  - buffer 放 AXI SRAM 或 SRAM1~3；DMA1/DMA2 不能访问 DTCM，BDMA 只能访问 SRAM4
  - buffer 起始地址、长度按 **32 字节**对齐，否则 cache invalidate 会污染相邻变量
  - 启用 D-Cache 时：TX 前 `SCB_CleanDCache_by_Addr`，RX 后 `SCB_InvalidateDCache_by_Addr`
  - 替代方案：MPU 把 buffer 区段配成 noncacheable，跳过维护

```c
/* H7: 静态 DMA buffer 模板 */
__attribute__((section(".axi_sram"), aligned(32)))
static uint8_t uartRxBuf[UART_RX_LEN_32B_ALIGNED];

/* RX 完成（idle 或 half/full complete callback）后 */
SCB_InvalidateDCache_by_Addr((uint32_t *)uartRxBuf, ALIGN_UP_32(rxLen));
```

跨系列复用 UART 驱动时，把 buffer 声明放在 BSP/board 层，按目标系列切 section 或 MPU 属性；不要在协议解析层做 cache 操作。

## Required Checks

- [ ] Fragmented input, multi-frame input, and partial-frame carry-over are tested or explicitly covered by existing tests.
- [ ] New command APIs submit through an owning command service instead of direct HAL transmit calls.
- [ ] TX-complete dispatch covers the affected link.
- [ ] DMA cache maintenance and buffer ownership are documented.
- [ ] Protocol changes update host tests, protocol docs, or `.trellis/spec/firmware/*` contracts.
