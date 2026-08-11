# FreeRTOS Task And Ownership Rules

> Use this guide when changing tasks, queues, shared buffers, watchdog heartbeats, blocking calls, app services, storage calls, or ISR/task handoff.

## Task Boundaries

- Name the owning task for each UART parser, command service, storage path, display snapshot, and shared state object.
- Bootstrap/default tasks should not become long-lived hidden owners unless documented.
- Application services called from task context should not silently become task entry points.
- Public APIs should state whether they are task-context only, ISR-safe, or forbidden from ISR.

## Queue And Buffer Ownership

- Queues should move bounded descriptors, not large arrays.
- A descriptor should identify source, command, length, buffer ID, and backing pointer when lifetime matters.
- The consumer releases or recycles owned buffers after processing.
- Do not store parser output pointers or queue buffer pointers beyond their documented lifetime.
- Avoid copying large display snapshots, spectra, logs, or file buffers onto task stacks.

## Blocking And Context Rules

- File-system calls, protocol parsing, logging, UART reconfiguration, and retry loops run in task context.
- ISR code must not wait, lock, print, parse large frames, call storage APIs, or call blocking RTOS APIs.
- Blocking waits need bounded timeouts and must not stall unrelated UART, UI, watchdog, or storage paths.
- Shared state needs a single writer, lock, critical section, or snapshot boundary.

## Watchdog Rules

- Do not mask or disable hardware watchdog long term to hide bring-up problems.
- Adding a required heartbeat source requires updating source IDs, config, heartbeat calls, diagnostics, and documentation together.
- Hardware watchdog refresh should confirm the handle/instance is initialized before use.
- Before diagnosing a missing response as RX loss, check whether watchdog reset or heartbeat masking explains the symptom.

## Storage Ownership

- File-system work stays out of ISR context.
- Multiple services on the same logical drive should share the project-owned mount object.
- Services should not mount private objects for a shared drive or unmount shared volumes from service deinit.
- File rotation must close/sync the current file before opening the next one when filesystem lock limits are tight.

## Heap And Stack Placement (Series-Specific)

FreeRTOS heap、task stack 与队列 payload 的内存域选择按目标系列处理，详见 `PIT-RTOS-004` 与 [`memory-placement.md`](memory-placement.md)：

- **F1**：单 SRAM，无需区分；只关心 heap 大小与栈深度
- **F4**：
  - heap 放 CCM 能省 SRAM1，但 `pvPortMalloc` 出来的对象都不能给 DMA
  - 团队约定：DMA buffer 用 `__attribute__((section(".sram1")))` 静态分区放非 CCM SRAM；heap 留给纯 CPU 对象
  - task stack 可以放 CCM；队列 payload 若被 DMA 访问则不行
- **H7**：
  - task stack、heap 进 DTCM 性能最好，但只能装纯 CPU 对象
  - 任务间通信 buffer（队列 payload、协议帧、IPC 区）若会被 DMA 访问，必须放 AXI SRAM 或 SRAM1~3
  - 与 D-Cache 配合：communication buffer 每次切 owner 都要按 `PIT-DMA-003` 维护，或整段放 noncacheable MPU 区
- **通用**：不要在栈上临时声明数组当 DMA buffer，函数返回后内存复用会撕碎 DMA 事务

## Review Checklist

- [ ] Every blocking call has an owning task and timeout.
- [ ] Every queue payload has producer, consumer, and buffer lifetime rules.
- [ ] Required watchdog-source changes update code and docs together.
- [ ] Storage calls run in task context and use shared mount ownership.
- [ ] ISR paths remain lightweight and only hand off descriptors or flags.

