# Git Commit Package

> 可选包。项目用 Git 时装；纯 SVN 项目可不装。
>
> 入口、双轨范围、版本号管理、触发词在 [`version-control.md`](version-control.md)。
> 编译验证命令（IAR / CubeIDE）见 [`verification.md`](verification.md)。

> **核心判据：一年后有人 `git bisect` 到这条 commit，光读消息能不能明白当时发生了什么、
> 为什么这么改、以及哪些事已经核过不用重核。** 下面所有规则都是这一条的展开。

## 1. 标题格式 (Conventional Commits)

```text
<type>(<scope>): <结论式主题>
```

`type`：`feat` `fix` `refactor` `chore` `docs` `test` `perf` `build` `style`
`tools`（**判据侧**：门禁脚本、仿真平台模型、导出/检查工具——它们不改变设备行为，单列一类）

`scope` 可选，且**不限于外设模块**。除 `uart` `dma` `i2c` `bsp` `flash` 这类模块名外，
按产出物取名同样合法：`review`（复核处置）、`task`（任务件）、`spec`（规范）、
`framework`（分工/流程）、`weekly`（周记录）、`tracker`（状态跟踪）、`renode`（平台模型）。

**主题写结论，不写"改了哪些文件"。**

| 不要 | 要 |
|---|---|
| `fix(renode): 修正串口中断号` | `fix(renode): 三路串口中断号照 STM32 抄错，GD32 是 27/28/61；交 Codex 复核` |
| `docs: 更新规范` | `docs(spec): 补「main 只接收合并」——task.py archive 会自动提交，踩过一次` |
| `feat(bsp): 添加串口驱动` | `feat(bsp): bsp_uart 三路 DMA 串口驱动（Codex 实现）+ 复核报告` |

四条具体要求：

- **能带正确答案就带上**（`GD32 是 27/28/61`）。bisect 停在这里的人正需要它。
- **标出执行方与所处环节**：`（Codex 实现）`、`（Codex 第二轮）`、`（判据侧）`、`待 Codex 复核`。
  分工是交叉复核的（见 [`../guides/claude-codex-collaboration.md`](../guides/claude-codex-collaboration.md)），
  历史里必须看得出这条是哪一侧出的、有没有过复核。
- **处置类量化**：`按 Codex 复核修 1 阻断 + 4 重要 + 2 一般；补端到端反向测试`。
- **否定性结论照样单独提交**：`docs(task): T5 纵向链取消——逻辑链 host 已验完，硬件路径 Renode 给不了`。
  "试过、做不到、原因是什么"和"做成了"一样值钱，**而且只有当时的人知道**。

**改固件行为的 commit** 在标题末尾或正文首行带版本号 `[vX.YY.ZZ]`，规则见
[`version-control.md`](version-control.md) §3。判据侧（`tools`）与纯文档不带。

## 2. 正文：写给一年后 bisect 到这里的人

正文不套固定表格，但**下面六件事有哪件写哪件，有而不写才是缺陷**。

### 2.1 第一行给结论

`复核不通过，7 条已修 7 条。` / `T1~T4 完成，T5 未完成——责任在我的执行计划，见下。`

**责任写清楚，包括自己的。** 归属靠回忆会往"符合预期"的方向偏（见
[`../guides/defect-log.md`](../guides/defect-log.md)），当场写下来才是准的。

### 2.2 分级列条目：`[阻断]` / `[重要]` / `[一般]`

每条按 **现象 → 根因 → 改法 → 实测证据** 走：

```text
**[阻断] UART 模型与 GD32 寄存器布局不兼容。** 而且复核方是实测出来的：
读 +0x00 得状态值 0xC0、向 GD32 的 TDATA(+0x28) 写数据报 Unhandled write。
根因：GD32L23x 是 CTL0@0x00/.../TDATA@0x28，那是新 STM32(F7/G0/L4) 的布局；
而我选的模型是 F1 布局(SR@0x00/DR@0x04)。驱动写 CTL0 会落到状态寄存器。
改用 ..._USART 后实测：写 TDATA 模型认得、读 STAT 得 0xC0、读 CTL0 得 0（复位值）。
旁证：仿真器自带的 stm32g0.repl 里外设地址与中断号与 GD32 完全一致。
```

- **根因写到"当初为什么会这么写"为止**，写到"改了哪一行"不够。
- **实测数字优先于断言**。"改好了"没有信息量，"读 STAT 得 0xC0（TBE/TC）"有。
- **有旁证就写旁证**——它让后来人能独立复验，而不是只能信你。

### 2.3 验证结果用变化量，不用形容词

`L1 114 → 123 全过；IAR 构建 0 错 0 警；既有 L2.5 调度基线仍 PASS`
`解析器 RAM 合同 280 → 282 B，静态断言同步；用例 18 → 23 条`

命令以 [`verification.md`](verification.md) 为准（`iarbuild <项目>.ewp -build Debug` 或 `make`，
按项目实际工具链）。**跳过了哪一层、为什么跳过，也写进去。**

### 2.4 写"确认无误的部分"

```text
复核确认无误的部分（逐条对照手册与头文件）：Flash/SRAM 容量与基址、
密度寄存器编码（手册 §1.7.1）、三路串口基址与中断号、SysTick 频率与配置一致。
```

不写的话，下一个人无从知道哪些已经核过，只能全部重核或干脆都不核。

### 2.5 写做不到的部分，并挂账

```text
（它证明不了"编译期改坏"的情形，那需要真的坏固件样本，已在报告里挂账）
```

**声明比判据大是假绿灯的一种：没人会去验一件文档说已经验过的事。**

顺带记下**埋着的坑**——现在成立、条件一变就不成立的那些：

```text
环形缓冲的绝对计数依赖容量为 2 的幂，但没写明。当前 512/512/256 满足，
但以后有人把 256 改成 300，代码照常编译、用例照常通过，因为要跑满 4 GB 才暴露。
```

### 2.6 关联缺陷编号与"同一类第几次"

`记 D-015` / `回填 D-008/D-009 的修复 commit` / `这是同一类计划缺陷第三次（D-010、D-012、本条）`

编号对应 [`../guides/defect-log.md`](../guides/defect-log.md)。
**"第三次"这三个字比那条缺陷本身更值钱**——它把单点问题变成了该上门禁的信号。

### 2.7 不要做的事

- **不要双语重复。** 团队语言写一遍即可；同一件事写两遍，改的时候必然只改一遍
  （`PIT-SYNC-001`）。
- **不要填固定空壳段落。** "摘要 / 关键变更 / 验证"三段里塞 `N/A`，读的人得先滤掉噪音
  才能找到那一句有用的。
- **不要只写"改了什么"。** diff 已经说了改了什么，commit 消息要说的是**为什么**、
  **凭什么认为它对**、**还有什么没解决**。

## 3. AI / Trellis 路径上 Git 的允许情况

`.agents/` `.claude/` `.codex/` `.trellis/` `AGENTS.md` `doc/` 都属于 Git 跟踪范围，正常 commit 即可。

## 4. 历史改写

- Git 改写历史（`filter-branch` / `filter-repo`）和 force push 是**高风险操作**，必须在用户明确要求且确认远端无协作者时才做
- 推荐用 `git-filter-repo` 替代已 deprecated 的 `filter-branch`：

  ```bash
  pip install git-filter-repo
  git filter-repo --path <要清的路径> --invert-paths
  git push --force-with-lease origin main
  ```
- 历史改写后必须通知所有同事重新 clone 或 rebase；不要单方面 force push 到共享分支
