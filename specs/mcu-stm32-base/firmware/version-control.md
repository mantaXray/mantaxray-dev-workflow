# Version Control And Submission Rules

> MCU 固件项目可使用 **Git + SVN 双轨**管理。本文件是入口，记录共享规则；Git 专属和 SVN 专属规则分别在两份可选包里。
>
> 工具链差异（IAR Embedded Workbench / STM32CubeIDE+GCC）由 bootstrap 阶段写入 AGENTS.md marker，构建命令见 [`verification.md`](verification.md)。

## 0. Package Selection

本目录有 3 份版本控制 spec：

| 文件 | 角色 | 何时安装 |
|---|---|---|
| `version-control.md`（本文件）| 入口、共享规则、版本号管理、触发词 | 必装 |
| [`version-control-git.md`](version-control-git.md) | Git commit 标题/正文模板、AI/Trellis 路径规则、Git 历史改写 | 项目用 Git 时装 |
| [`version-control-svn.md`](version-control-svn.md) | SVN 触发条件、log 模板、UTF-8 提交流程 | 项目用 SVN 主线时装 |

启用哪条轨道由项目实际配置决定。Git + SVN 双装时本入口的 §1 / §3 / §4 / §5 同时引用两份包。

---

## 1. Git / SVN 双轨原则

### 1.1 各自范围（通用规则）

| 路径 | Git | SVN | 说明 |
|---|---|---|---|
| `Core/` `User/App/` `User/Protocol/` `SYSTEM/` `BSP/` `Drivers/` `Middlewares/` 以及项目实际使用的 UI / storage 中间件源码 | ✅ | ✅ | 双轨同步跟踪 |
| `EWARM/*.ewp` `EWARM/*.ewd` `EWARM/*.ewt` `EWARM/*.eww` `*.icf` startup 文件 `.ioc` | ✅ | ✅ | IAR 工程 + CubeMX 模型 |
| `.cproject` `.project` `.settings/` `.mxproject` `*.code-workspace` *（少数项目）* | ✅ | ✅ | STM32CubeIDE 工程（仅例外项目使用） |
| `Bin/*.bin` `Bin/*.hex` `Bin/*.out` 已发布版本 | ✅ | ✅ | 双轨保留发布产物 |
| `.agents/` `.claude/` `.codex/` `.trellis/spec/` `.trellis/tasks/` | ✅ | ❌ | AI / Trellis 共享配置，**仅 Git**，SVN 不上传 |
| `AGENTS.md` `.gitignore` `.git/` | ✅ | ❌ | Git 工具链配置 |
| `doc/` 项目文档（设计说明、优化方案等） | ✅ | ❌ | 通用约定：只上 Git，不上 SVN |
| `ref_doc/` / `ref_docs/` 参考资料 | ❌ | ❌ | 本地引用，两侧都不上 |
| `EWARM/<target>/Obj/` `BrowseInfo/` `Exe/` `List/` `.pbi/.pbw/.pbd/.browse` IAR 中间产物 | ❌ | ❌ | IAR 重新生成；SVN 嵌套目录需在对应父目录设 ignore |
| `Debug/` `Release/` `*.o` `*.d` `*.su` `*.elf` `*.map` `*.list` *（STM32CubeIDE+GCC 项目）* | ❌ | ❌ | GCC 重新生成 |
| `.qoder/` `.lingma/` `.uv-cache/` `tmp/` `~$*` 本地噪音 | ❌ | ❌ | 工具临时状态 / Office 锁 |
| `.trellis/workspace/*/journal-*.md` `.trellis/.runtime/` `.trellis/.backup-*/` | ❌ | ❌ | 单开发者本地状态 |

### 1.2 配置文件

- 项目根的 `.gitignore` 必须声明上述 Git 端 ignore 规则
- 项目对应的 SVN 目录必须设 `svn:ignore` 属性，内容同步规则
- `.trellis/.gitignore` 已由 trellis init 默认声明 Trellis 内部 ignore
- SVN `svn:ignore` 按目录 basename 生效；根目录属性不能覆盖所有嵌套 IAR 产物，必要时在 `EWARM/<target>/` 等父目录单独设置

### 1.3 跨轨同步纪律

- **不要**在 `.gitignore` 里 ignore `.trellis/spec/`、`.trellis/tasks/` 等共享上下文；只 ignore `.trellis/workspace/*/journal-*.md`、`.trellis/.runtime/`、`.trellis/.backup-*/` 等本地状态
- **不要**在 SVN 端 add 任何 AI/Trellis 路径
- Git 和 SVN 提交节奏可以**有意不同步** —— Git 频繁、SVN 节制（按团队或项目里程碑）

---

## 2. 分支与合并：一个任务一个分支，任务归档即合并

**规则**

- 每个任务**单独开一个分支**，分支名与任务 slug 对应。
- 任务归档时**立即提 PR 合并回 `main`**，不攒。
- 合并用 `--ff-only`（历史保持线性），冲突时先 rebase 再合。
- **`main` 只接收合并，不直接提交。** 合并完成后**第一件事是切到新的工作分支**，不要停在 `main` 上继续干活。

**判据**：一个 PR 应当能在**一次专注时段内审完**。审不完说明该拆——拆的时机是任务规划时，不是提 PR 时。

**为什么**

某项目曾在一条分支上积了 137 个 commit，交织需求、设计、协议、工具、固件、流程文档六类改动，三个后果：

1. **二分定位失效。** `git bisect` 只能告诉你"是这 137 个里的某一个"，而它们跨越六个领域，定位到的 commit 很可能与症状毫无关系。
2. **回退粒度太粗。** 想只撤掉协议的某个改动做不到——它和固件改动在同一串历史里。
3. **审核成本非线性上升。** 大量 commit 是同一份文档的反复迭代，**中间态早被后续覆盖**，逐条审等于审已经不存在的内容；而按净差异审又丢掉了"为什么这么改"。**两头不讨好正是攒批量的代价。**

**一个易踩的坑**：部分任务管理命令（如归档）**会自动提交**。停在 `main` 上跑就会直接写主干、绕过 PR 流程。
它不报错也不问你，而归档是收尾动作，人在心理上已经"这件事结束了"，恰恰最容易忘记自己站在哪个分支。
**凡是会自动提交的命令，跑之前先看一眼 `git branch --show-current`。**

**例外**：探索性工作可以在一个分支里多次提交，但合并前要整理成能读的历史，或明确说明"本分支为一次性探索，不追求可二分"。

---

## 3. 版本号管理

### 2.1 版本宏定义

新项目应当按项目惯例在 `User/App/System/define.h`、`User/App/Inc/define.h` 或等价版本头中定义以下版本宏：

| 宏 | 类型 | 含义 | 何时 bump |
|---|---|---|---|
| `SOFTWARE_VERSION` / `VERSION` | 字符串 `"vX.YY.ZZ"` | 整体固件版本号 | **每次改固件行为的 commit** |
| `SOFTWARE_VERSION_DATE` / `VERSION_DATE` | 字符串 `"YYYYMMDD"` | 当前版本的发布日期 | 跟版本号同步 bump |
| `ALGO_VERSION` *（可选）* | 字符串 `"vX.Y"` | 算法核心版本 | **仅算法核心变更**（拟合公式、阈值算法、核心处理算法） |

> 命名按项目惯例：常见 IAR-style 项目用 `SOFTWARE_VERSION` / `SOFTWARE_VERSION_DATE`，部分 STM32CubeIDE/GCC-style 项目用 `VERSION` / `VERSION_DATE`。**全项目内保持一致即可**，不要混用。

### 2.2 版本号语义层次

- **整体固件版本**：覆盖任何改变运行时行为的修改 —— 包括流程修改、bug 修复、refactor 引起的行为变化、寄存器映射变更
- **算法核心版本**（若项目有此区分）：只在算法核心（拟合公式、阈值算法、信号处理核心）发生变化时 bump；纯流程修改 / 状态机调整 / 寄存器映射变更**不动**
- **日期戳**：单纯记录当前版本对应的日历日期

### 2.3 同一日期多次 bump

如果一天里有多次"改固件行为"的 commit：

- 日期戳保持当天日期不变
- 整体版本递增小版本：`v1.00.06` → `v1.00.07` → `v1.00.08`（或采用项目既有语义版本格式）

### 2.4 仅文档 / Trellis / 重构（不改行为）的 commit

- 所有版本宏**不动**
- Commit 消息里明确写 `版本号：未变更` / `Version: unchanged` 并说明原因
- 例：`docs: 更新设计说明` / `chore: 调整 .gitignore` / `refactor: 重命名变量（无行为变化）`

### 2.5 文件头 Changelog 与版本号的关系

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

- **Claude** 不修改 C/H 代码，因此 Claude 一般只做 `doc/` `.trellis/` 内文档 commit + push
- **Codex** 负责实际的固件行为变更 commit，必须先 bump 版本宏
- **Phase 3.4 commit（Trellis 工作流硬约束）**：实现验证完成后，由 main agent 驱动 `git commit`，**消息严格按 [`version-control-git.md`](version-control-git.md) §2 模板**

---

## 6. 紧急回滚 / 历史改写

- Git 历史改写见 [`version-control-git.md`](version-control-git.md) §4
- SVN 历史改写见 [`version-control-svn.md`](version-control-svn.md) §6（SVN 不支持改写已有 commit，只能新 commit 撤销）
