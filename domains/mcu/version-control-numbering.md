# Version Control — 版本号、触发词与协同（MCU 领域）

> **回到 MCU 领域层。** 上面两节是通用的分支纪律与它在 trellis 上的落点；
> 从这里开始又是 MCU 固件专属的内容（版本号、触发词、协同、回滚）。

---

## 3. 版本号管理

### 3.1 版本宏定义

新项目应当按项目惯例在 `User/App/System/define.h`、`User/App/Inc/define.h` 或等价版本头中定义以下版本宏：

| 宏 | 类型 | 含义 | 何时 bump |
|---|---|---|---|
| `SOFTWARE_VERSION` / `VERSION` | 字符串 `"vX.YY.ZZ"` | 整体固件版本号 | **每次改固件行为的 commit** |
| `SOFTWARE_VERSION_DATE` / `VERSION_DATE` | 字符串 `"YYYYMMDD"` | 当前版本的发布日期 | 跟版本号同步 bump |
| `ALGO_VERSION` *（可选）* | 字符串 `"vX.Y"` | 算法核心版本 | **仅算法核心变更**（拟合公式、阈值算法、核心处理算法） |

> 命名按项目惯例：常见 IAR-style 项目用 `SOFTWARE_VERSION` / `SOFTWARE_VERSION_DATE`，部分 STM32CubeIDE/GCC-style 项目用 `VERSION` / `VERSION_DATE`。**全项目内保持一致即可**，不要混用。

### 3.2 版本号语义层次

- **整体固件版本**：覆盖任何改变运行时行为的修改 —— 包括流程修改、bug 修复、refactor 引起的行为变化、寄存器映射变更
- **算法核心版本**（若项目有此区分）：只在算法核心（拟合公式、阈值算法、信号处理核心）发生变化时 bump；纯流程修改 / 状态机调整 / 寄存器映射变更**不动**
- **日期戳**：单纯记录当前版本对应的日历日期

### 3.3 同一日期多次 bump

如果一天里有多次"改固件行为"的 commit：

- 日期戳保持当天日期不变
- 整体版本递增小版本：`v1.00.06` → `v1.00.07` → `v1.00.08`（或采用项目既有语义版本格式）

### 3.4 仅文档 / Trellis / 重构（不改行为）的 commit

- 所有版本宏**不动**
- Commit 消息里明确写 `版本号：未变更` / `Version: unchanged` 并说明原因
- 例：`docs: 更新设计说明` / `chore: 调整 .gitignore` / `refactor: 重命名变量（无行为变化）`

### 3.5 文件头 Changelog 与版本号的关系

版本宏所在文件（如 `define.h`）的**文件头 `Changelog` 不是 commit-by-commit 流水账**。当 commit 只是 bump 版本号时，文件头 Changelog 只写一句简要概述。详细 commit 历史在 Git / SVN log 里。

文件头一般规则：
- 每个源文件最多一天一个 `Changelog` 条目
- 同一天多次改：合并到当天那条 Changelog 下
- 文件头 `Version`：每天至多 bump 一次（与全项目版本宏是不同概念）

---

## 4. 触发词约定（重要 —— 影响 AI 助手行为）

| 用户说的话 | AI 助手该做的事 |
|---|---|
| "提交 git" / "提交 Git" / "git 提交" | Git 端 commit + push 到 origin/main，按 [`version-control-git.md`](version-control-git.md) 模板 |
| "提交远程" | 同上（默认指 Git，因为 SVN 主线提交需要更显式） |
| "提交 SVN" / "上传 SVN" / "SVN 提交" | 走 [`version-control-svn.md`](version-control-svn.md) 流程（先打印 log → 等用户确认 → commit） |
| "本地 commit" / "commit 一下" | Git 端 commit，**不 push** |
| 没说提交两个字 | 不要主动 commit，等用户开口 |

---

## 5. AI 助手协同（与 `guides/claude-codex-collaboration.md` 配合）

- **Claude**（判据侧）不修改**产品** C/H 代码与单元测试，因此 Claude 的 commit 限于 `doc/`、`.trellis/`
  以及**判据侧产物**（`tools/` 下的门禁脚本、仿真平台模型、golden vector）。判据侧改动**不 bump 版本宏**——
  它不改变设备行为；但要在 commit 消息里写明改的是判据而非实现。
- **Codex**（实现侧）负责实际的固件行为变更 commit，必须先 bump 版本宏
- **Phase 3.4 commit（Trellis 工作流硬约束）**：实现验证完成后，由 main agent 驱动 `git commit`，**消息按 [`version-control-git.md`](version-control-git.md) §1/§2 写**——标题给结论，正文写清根因、实测证据、确认无误的部分与做不到的部分

---

## 6. 紧急回滚 / 历史改写

- Git 历史改写见 [`version-control-git.md`](version-control-git.md) §4
- SVN 历史改写见 [`version-control-svn.md`](version-control-svn.md) §6（SVN 不支持改写已有 commit，只能新 commit 撤销）
