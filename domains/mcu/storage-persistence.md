# Optional Storage And Persistence Contracts

> Use this guide only when the project has filesystem, flash, EEPROM, SD/eMMC/SPI flash, file logs, append-only records, timestamps, or other persistence services. Projects without persistent storage can skip it.

## Mount Ownership

- Define one owner for each logical drive.
- Application services on the same logical drive should share the project-owned filesystem or mount object.
- Do not create service-private mounts for the same logical drive unless the architecture explicitly allows it.
- Service deinit should not unmount a shared volume that other services may still use.

## Disk I/O Contracts

- Validate physical drive, buffer pointer, sector/count range, and command before touching hardware.
- Chunk transfers when the lower driver has count or size limits.
- Initialization failure should return a clear not-ready/error state without hardfault, hang, or hidden retry loop.
- Timestamp code should define its RTC/fallback behavior.
- Storage APIs should return explicit error codes instead of blocking indefinitely.

## Memory And Context

- Storage state is usually non-DMA application state unless the driver says otherwise.
- Keep file buffers, filesystem objects, and log state out of scarce stack/default RAM when large.
- File-system calls run in task context, not ISR context.
- Multiple writers need serialization, a single owner, or a documented queue.

## Series Constraints (F1 / F4 / H7)

### 片内 Flash 写入

设计参数区、日志区、OTA 备份区前必须确认目标系列的擦除/写入粒度（详见 `PIT-PERIPH-003`、`PIT-PERIPH-004`）：

| 系列 | 擦除单位 | 写粒度 | 重写限制 |
|---|---|---|---|
| F1 | 1 KB 或 2 KB page | half-word (16-bit)，半字对齐 | 整 page 擦除后可重写 |
| F4 | 不均 sector（16K × 4 + 64K + 128K × N）| byte / half-word / word（受 VDD）| 整 sector 擦除后可重写 |
| H7 | 固定 128 KB sector | flash word = 256-bit / 32 字节，整组一次写 | **同一 flash word 仅可写一次**（除非保持 0xFF），由 ECC 锁定 |

设计影响：

- H7 上 append-only 日志的"递增计数器、in-place 状态翻转"必须改成"整 word 写满后跳下一 word"
- F4 上 128 KB sector 不适合做小参数区；可以划一个 16 KB 头部 sector 给参数，避免擦写时全清
- 跨系列复用同一字节级 Flash API 在 H7 上会直接挂；保持系列特化的 driver 层

### SD / SDMMC + 文件系统 Buffer

详见 `PIT-UIFS-002`：

- F4：buffer **不放 CCM**；文件系统驱动的 work buffer 和扇区缓存都要在 SRAM1/2/3
- H7：buffer **不放 DTCM**；SDMMC1 在 D1 域、SDMMC2 在 D2 域，buffer 放 AXI SRAM 或对应域 SRAM；按 32 字节对齐 + cache 维护（见 `PIT-DMA-003`）
- 不要在栈上声明临时数组作为 DMA buffer；文件系统高层 API 的用户 buffer 也满足同样约束

## Append-Only Records

For event history, logs, and fault records:

- Use fixed-size records or an explicit header with length and checksum.
- On boot, recover from damaged tails by truncating partial records and scanning valid IDs.
- Do not reuse old monotonic IDs after damaged-tail recovery.
- Skip bad records during query instead of copying corrupt data to callers.
- Pair optional blob files with record IDs and remove orphans during cleanup.

## Tests Required

- Mount failure and missing-media paths return errors without watchdog reset.
- Read/write smoke checks compare data after close/reopen.
- Append-only recovery handles partial tail, bad checksum, and orphan blobs.
- New `0:` or default-drive users share the mount owner.
- Map-file or memory report is checked when large storage objects are added.
