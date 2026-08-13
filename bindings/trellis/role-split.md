# Claude / Codex 协同工作规则

> 本文档定义 AI 助手在本项目中的职责边界、交接物、和禁止越界的硬规则。**任何 AI 助手开始工作前必读**。
>
> 默认模型是 **Claude（task-side）+ Codex（code-side）双 agent 协同**；只用 Codex 或只用 Claude 的开发者请先阅读 §0 选择适用模式。

---

## 0. 适用模式（必先确认）

不同开发者使用 AI 工具的组合不一样，本文档按以下三种模式分别适用：

### 模式 A：Claude + Codex 双轨（推荐 —— 文档完整描述的模式）

- Claude 负责 task / docs 侧（PRD、brainstorm、Trellis 任务管理、文档维护）
- Codex 负责 code 侧（C/H 代码实现、编译验证、commit）
- 两个 agent 严格分工：**Claude 不写产品代码与单元测试，Codex 不写 PRD 与门禁/平台模型**
- 分界线是**实现侧 / 判据侧**，不是「代码 / 非代码」——判据侧的脚本也是代码，但归 Claude（理由见 §1）
- §1~§7 所有规则**直接适用**

### 模式 B：Codex-only（只用 Codex）

- 同一个 Codex agent **既做 task 又做 code**
- 但**仍然保留"任务相位 / 代码相位"的概念区分**：
  - 当用户跟 Codex 讨论需求、brainstorm、写 PRD 时，Codex 处于**任务相位**（按 Claude 的角色行事）
  - 当用户让 Codex 改代码时，Codex 处于**代码相位**（按 Codex 的角色行事）
- 切换相位的信号是 **Trellis 任务状态**：`planning` 状态下为任务相位、`in_progress` 状态下为代码相位
- 这种模式下：
  - 单 agent 没有"越界写代码"的硬禁止（同一个 agent 哪个相位都能做）
  - **但仍然禁止在 planning 阶段跳过 PRD 直接改代码** —— 必须先 brainstorm 收敛
  - PRD / 优化方案 / 设计文档**仍然是必要的交付物**，不能图省事跳过
- §2 工作流交接（Phase 1 → 2 → 3）仍然遵守，只是交接对象从"另一个 agent"变成"同一个 agent 的另一个相位"
- §3 硬禁止清单按角色读 —— task 相位时不可以"凭自己理解直接改代码"

### 模式 C：Claude-only（只用 Claude）

- 罕见，但部分场景下可能（如纯算法 / 设计型任务，代码改动量极小）
- 处理方式同模式 B —— 同一个 Claude agent 既做 task 相位又做 code 相位
- 编译验证可能需要用户手动跑或 Claude 通过 Bash 工具跑（Claude 一般避免，但单 agent 时这是允许的）

### 单 agent 模式（B / C）必须做的降级补偿

模式 A 靠**两方分立**来保证判据独立于实现（见 §1）。单 agent 模式下这个前提没了：
**同一个模型既写实现、又写判它的判据，相位切换补不上这个洞**——
相位管的是"现在该做哪类活"，管不了"这份判据的期望值是从哪来的"。

因此模式 B / C 下，下面三条**替代**交叉复核，不是可选项：

1. **判据的期望值必须来自实现之外**：文档 / 外部工具 / 性质判据三选一，
   三种来源的定义与取舍见 [`../firmware/verification.md`](../firmware/verification.md)。
   **严禁"跑一遍实现、把输出记下来当作期望值"**——那样测试只能证明实现自洽。
2. **不许在同一个相位里既改实现又改判它的判据。** 判据要改先停下，
   在任务件里写明"为什么判据本身错了"，再改；不能顺手把判据调成能过。
3. **明确写出这次没有交叉复核。** 在 `impl-report.md` 或收尾记录里写一句
   "本任务为单 agent 模式，判据与实现同源，未经跨模型复核"。
   缺陷记录里发现方一栏也照实填（见 [`defect-log.md`](defect-log.md)）。
   **不写就等于默认已经复核过了，那是假绿灯。**

> 条件允许时，**判据侧与实现侧仍应尽量分给不同模型**——哪怕只在关键模块上做一次。
> 实测里这一步的产出比再加一轮自查高得多（见 §1 的对照）。

---

## 1. 角色分工（硬约束）

| 角色 | Claude（**判据侧** + task / 文档） | Codex（**实现侧**） |
|---|---|---|
| **主要职责** | 需求收敛、PRD 编写、方案设计、文档维护、Trellis 任务管理、**门禁脚本 / 仿真平台模型 / golden vector 取值** | C/H 代码实现、**单元测试编写**、编译验证、跑 host/仿真/目标编译 |
| **能写什么** | `.trellis/tasks/**`、`doc/**`、`.trellis/spec/**`、`.trellis/workspace/**`、纯文档；**以及 `tools/**` 下的门禁与判据脚本、仿真平台描述（`.repl` 等）** | `Core/**`、`User/**`、`Drivers/**`、`Middlewares/**` 等所有产品 C/H 代码；单元测试；CubeMX 的 `USER CODE` 块 |
| **不能写什么** | **绝对不能改产品 C/H 代码**（即使一行）；不能改单元测试；不能 `git commit` 代码改动 | 不能改 PRD / 方案文档；**不能改门禁脚本与平台模型**（发现问题写进报告，由 Claude 改） |
| **复核谁** | **复核 Codex 的实现** | **复核 Claude 的判据与平台模型** |
| **Trellis 阶段** | Phase 1（Plan）+ Phase 3（Finish 阶段文档与 spec 更新） | Phase 2（Execute），包括 implement + check |

### 分界线是「实现侧 / 判据侧」，不是「代码 / 非代码」

判据侧（门禁脚本、仿真平台模型、golden vector）**也是代码**，但它们是**用来判实现对不对的**，
必须与实现出自不同方。理由与「golden vector 的期望值要取自文档、而不是拿实现算出来」完全一致：

> 若同一方既写驱动、又建判它的外设模型，**模型会按驱动的假设来建**——
> 驱动以为某个中断是这么触发的，模型就照这个实现，两边一致，测试通过。
> 这和「测试盖不住实现」是同一回事，**但发生在验证层更难察觉**：
> 单元测试至少看得见，平台模型错了看起来就像"硬件本来如此"。

**因此复核是交叉的：谁都不复核自己那一侧。**

> **实测依据**（某项目同一周内的两次对照，**单项目样本，当例子看，不当统计结论**）——
> 模块 A 的测试判据全部来自实现，跨模型复核查出 **2 条**会真实影响设备行为的缺陷，
> **且都逃过了当时全绿的 38 条用例**（其中一条还被用例明确断言成了"正确"）；
> 模块 B 改为判据取自文档 + 外部工具 + 性质判据后，复核查出 **0 条**。
> 同期还发生过：仿真平台的串口模型选错型号（寄存器布局对不上），
> **因为当时没有任何驱动使用串口，改正前后判据输出一模一样、都是 PASS**——
> 判据侧交由另一方复核后，第一次用就抓到了这条阻断级问题。
> 两个模块的差异不止这一条规则，这组对照**分离不出它的单独效果**；
> 但有一件事是确凿的：**判据与实现同源时，"用例全绿"不构成证据。**

---

## 1.1 两条交接硬规则

### 只经 Trellis task 交接，两个模型不直接对话

| 方向 | 怎么传 |
|---|---|
| Claude → Codex | 要求写成任务目录下的文件（`implement.md`、`review-request.md` 等），Codex 读文件执行 |
| Codex → Claude | 产出写回任务目录（`impl-report.md`、`review-report.md`、测试与构建记录），Claude 读文件处置 |

> **`.md` 与 `.jsonl` 是两种东西，不要混。** `implement.md` / `design.md` 是**给执行方读的正文**
> （做什么、按什么顺序、边界在哪、已知未验证的地方）；`implement.jsonl` / `check.jsonl` 是
> **context 清单**（只填路径和一句用途，供 sub-agent 加载）。trellis 自己也是这么分的——
> `task.py create` 的提示原话是"复杂任务在 `task.py start` 前补 `design.md` 和 `implement.md`，
> 而 `implement.jsonl` / `check.jsonl` 作为 spec/research 清单"。
> 交接件清单见 §5。

**不许把要求直接塞进命令行提示词。** 那样提示词不落盘、输出进临时文件，
仓库里查不到"给它下了什么指令、它回了什么"。跨模型复核的价值一半在结论、
**一半在可核对**——证据链断了就等于没做，事后既无法复查复核深度，也无法在结论有争议时回到原话。

对应地，**复核方的报告原样入库，不许请求方转述后再存**——转述即二次加工。

### AI 不得调用 AI，模型切换由开发者发起

| | |
|---|---|
| Claude 做完计划 / 复核 | 停下，告诉开发者"下一步该 Codex 做什么、任务在哪" |
| 开发者 | 新开终端跑另一个 AI，指向那个任务 |
| Codex 做完 | 停下，产出留在任务目录 |
| 开发者 | 回到 Claude，让它读产出继续 |

三个理由，任一条都足够：

1. **交接点是开发者唯一能拦下来的地方。** 一个 AI 直接拉起另一个，一条指令就能跑完
   "计划→编码→复核→修复"整条链，人只在最后看到结果——那时错的方向已经写进代码了。
2. **谁发起，谁负责。** 由开发者发起才谈得上"开发者批准了这次执行"；
   AI 自己发起的，出了问题连"是谁决定要做这件事"都答不上来。
3. AI 链式自调用最容易在无人看管时空转，烧配额还得回滚。

#### 这条禁的是什么、不禁什么

被禁的是**跨越判据侧/实现侧分界线的自动接力**——Claude 自己把活交给 Codex、
或 Codex 自己叫 Claude 来复核自己。**分界线两侧之间的每一次交接，都必须由开发者发起。**

不在禁止范围内（但仍受下面两条约束）：

| 允许 | 约束 |
|---|---|
| 同一侧内部派 sub-agent（如 Claude 派 sub-agent 读一批文件、跑一个门禁） | 派出去的活**不能跨界**——不能让 sub-agent 去写产品代码或单元测试 |
| `trellis channel spawn` / `trellis channel run` 等编排能力 | 由**开发者**敲的命令才算；不能由 AI 在自己的回合里调起它来完成交接 |

判定标准只有一条：**这次交接是开发者按的，还是模型自己按的。**
不是"用没用工具"，也不是"跨没跨进程"。

> 附带说明：`.trellis/agents/` 里的 agent 定义与 channel runtime 是 trellis 自带的能力，
> **本规则不禁止使用它们**，禁止的是让它们替代开发者在分界线上按下那一次确认。
> 若某天真要放开自动接力，前提是**复核报告仍原样入库、且开发者能在事后逐条核对**——
> 那时改的是本节，不是悄悄绕过它。

---

## 2. 工作流交接

### 2.1 Claude → Codex 交接（Phase 1 → Phase 2）

Claude 完成 brainstorm 收敛后，**必须**在交付给 Codex 前完成以下产物：

1. `prd.md` —— 完整 PRD（含 Goal / Requirements / AC / Out of Scope / Technical Approach / Implementation Plan）
2. `design.md` —— 复杂任务的设计正文（简单任务可省）
3. `implement.md` —— **给 Codex 读的执行计划正文**：做什么、按什么顺序、
   **允许改哪些文件**、已经就绪的前置状态、以及**已知未验证的地方**
4. `implement.jsonl` —— spec/research 文件**清单**，只填路径与一句用途，**不写代码**
5. `check.jsonl` —— check 阶段同样的 spec 清单
6. 一份**优化方案文档**放在 `doc/` 下（命名建议：`优化方案_YYYY-MM-DD_<scope>.md`）
7. 一份**当前设计基线文档**（如果不存在）放在 `doc/` 下（命名建议：`软件设计说明_<scope>.md`）
8. 任务状态切到 `in_progress`（通过 `python ./.trellis/scripts/task.py start <task-dir>`）

**交出去之前，`implement.md` 必须自查两件事**（两件都栽过，见 `PIT-SYNC-003`）：

- **范围与目标对照一遍**："达成这些目标需要动哪些文件"与"允许改哪些文件"**必须相容**。
  互斥的计划会逼执行方要么违约、要么做不完，而这两种他都只能猜你想要哪个。
- **对工具行为的断言先核实再写**。凡写"某工具会自动做什么 / 支持什么 / 不用管什么"，
  打开那个文件或跑一条命令确认过再落笔。**半对半错的断言最危险**——前半句成立会让整句读起来完全可信。

> 交接信号：在主会话里明确告诉用户"PRD 完成，等 Codex 接手实现"，并停止任何代码改动尝试。

PRD 建议结构见 [`task-process.md`](task-process.md)：Goal、Current State、Requirements、Acceptance Criteria、Definition of Done、Out of Scope、Technical Approach、Implementation Plan、Research References。需要调研的内容写入 `.trellis/tasks/<task>/research/<topic>.md`，不要只留在聊天记录里。

### 2.2 Codex 接手时的 entry 点

Codex 启动时必须读取（按重要性排序）：

1. PRD 与执行计划：`.trellis/tasks/<active-task>/prd.md`、`design.md`、`implement.md`
2. 优化方案：`doc/优化方案_*.md`（本次任务的）
3. 当前设计基线：`doc/软件设计说明_*.md`
4. `implement.jsonl` 列出的所有 spec / 参考文档
5. 坑点索引：`.trellis/spec/firmware/pitfalls-index.md`，并按任务类型打开 `.trellis/spec/firmware/pitfalls.md` 对应章节
6. 跨模块任务还要读 `.trellis/spec/guides/firmware-data-flow-guide.md`，新增 helper/复用路径时读 `.trellis/spec/guides/firmware-reuse-guide.md`
7. 实际 C/H 代码（按 PRD Implementation Plan 中列出的文件清单）

`implement.jsonl` 只放实现所需路径和简短用途说明；`check.jsonl` 放验证阶段要读的 spec、AC、测试文档、坑点和待检查文件。不要把大段代码粘进这两个文件。

### 2.3 Codex → Claude 反馈（Phase 2 → Phase 2.5）

Codex 改完代码、编译通过、check 通过后，产出 `impl-report.md`，内容包括：

- 列出实际改了哪些文件、相对 PRD Implementation Plan 是否有偏差
- 编译输出（make / IAR / CubeIDE 完整 log 的关键行）、测试与门禁结果（用变化量：`114 → 123 全过`）
- 任何在实现过程中发现的、PRD 没覆盖的边缘情况（让 Claude 决定补 PRD 还是单独跟进）
- **判据侧的问题**（门禁脚本 / 平台模型 / golden vector 对不上手册或行为不合理）——
  照实写，**不要为了让它变绿而改实现**
- **做不到的部分与原因**。计划自相矛盾、目标超出工具能力时**停下来写清楚**，
  这比自行挑一种绕法有价值得多——绕过去，那个计划缺陷就永远不会被发现
- **给判据侧的建议**：本轮发现的新需求、判据文件的错误或缺口、需要追加的计划。
  **写在这里，不要直接改判据侧文件**——交接件的作者身份必须与判据侧一致。
  **没有出口的禁止等于诱导越界。**

> **报告以提交为准**：commit 之后必须回读一遍报告里
> 「改了什么 / 没改什么」的陈述，与 `git show --stat` 对得上再交接。

### 2.4 交叉复核（Phase 2.5）

**谁都不复核自己那一侧**（理由见 §1）：Claude 复核 Codex 的实现，Codex 复核 Claude 的判据与平台模型。

- 请求方写 `review-request.md`：复核什么、按什么判、哪些是已知未验证的
- 复核方产出 `review-report.md`，**原文入库，请求方不许转述后再存**
- 处置按 `[阻断] / [重要] / [一般]` 分级；每条**在动手修之前**先记进
  [`defect-log.md`](defect-log.md) 定义的缺陷记录（引入方 / 发现方按当场事实填，
  **不要事后回忆**——回忆会往"人把关"的方向偏）
- **判据侧产物在被真实驱动过之前，复核只能是纸面核对**。
  没被用过的模型改对改错输出都一样（都是 PASS），要在它第一次真正被驱动之后再复核一轮

> **复核方接手第一件事是跑一次 `git show --stat` 对账，不以报告自述为准。**
> 报告可能写在提交之前、之后又补做了活，而作者不会回头更新它——
> 「报告说没改、实际改了」这类偏差不会自己暴露，只在事故后回溯时才被发现。
>
> 实测里这个机械动作的性价比最高：某项目 8 条缺陷有 3 条是靠对账抓到的
> （`git show --stat` 对报告自述、代码常量对文档说法）。
> **可复制的不是「让 AI 去找漏洞」，而是「每次交接都把两边的具体数字 / 清单对一遍」。**

### 2.5 收尾（Phase 3）

Claude 收到反馈后：
- 更新设计基线文档 `doc/软件设计说明_*.md` 到与新代码一致
- 必要时通过 `trellis-update-spec` 把新约定沉淀到 `.trellis/spec/`
- 若实现中发现可复发坑点，先写项目本地 pitfall；可泛化的条目按模板仓库 `docs/pitfall-feedback-loop.md` 反哺上游模板
- 回头核一遍缺陷记录：**归属对不对、固化去向填了没**（见 [`defect-log.md`](defect-log.md)）
- 不主动 commit **产品**代码（实现侧的 commit 归 Codex；判据侧产物由 Claude 自己 commit）
- finish 前按 [`task-process.md`](task-process.md) 判断是否需要 session notes、research 归档、spec 更新和 pitfall 反哺；若 `.trellis/config.yaml` 设置 `session_auto_commit: false`，不要假设会话记录已自动提交

---

## 3. 硬禁止清单

> 在**双轨模式 A** 下，下列禁止规则按 agent 直接套用。
> 在**Codex-only 模式 B** / **Claude-only 模式 C** 下，规则**按相位读取** —— "Claude 严禁"列对应任务相位（planning），"Codex 严禁"列对应代码相位（in_progress）；同一 agent 在两个相位之间切换时严格遵守对应一侧。

### 3.1 Claude 严禁 / 任务相位严禁

| ❌ 禁止行为 | 为什么 |
|---|---|
| 修改**产品** `.c` / `.h` 文件 | 越界；Codex 是实现侧 owner。判据侧的 `tools/**` 脚本与平台模型**不在此列**，那是 Claude 的活 |
| 修改 `Drivers/` `Middlewares/` 等 vendor / 生成代码 | 同上 |
| **修改单元测试** | 单测归实现侧。判据侧改测试 = 把判据调成能过自己写的门禁，等于自己复核自己 |
| 执行 `iarbuild` / `make` 等编译命令 | 编译验证归 Codex；Claude 的编译输出会污染上下文（按项目实际工具链选择命令） |
| 在 brainstorm 阶段就跳到"我来写代码" | 违反协同流程 |
| 在 PRD / 方案文档里嵌入大段可直接 copy-paste 的 C 代码片段 | 这是 Codex 的工作；Claude 应描述设计意图，不应预写实现 |
| `git commit` 产品代码改动 | 实现侧的 commit 归 Codex；判据侧产物由 Claude 自己 commit（见 [`../firmware/version-control.md`](../firmware/version-control.md) §5） |
| 复核自己写的判据 / 平台模型 | 复核是交叉的，谁都不复核自己那一侧 |

### 3.2 Codex 严禁 / 代码相位严禁

| ❌ 禁止行为 | 为什么 |
|---|---|
| 在没有 PRD 的情况下凭"自己理解"开始改代码 | 流程绕过 brainstorm，会偏离用户意图 |
| **写入任何判据侧文件** | 包括 `prd.md`、`design.md`、`implement.md`、`review-request.md`、`doc/**`、`.trellis/spec/**`。判据由实现方撰写 = 判据与实现同源，正是 §1 要防的。<br>**出口**：代码相位发现新需求、需要追加一轮计划、或认为判据文件有错时，一律写进 `impl-report.md` 的「给判据侧的建议」一节，由判据侧决定是否采纳并落笔 |
| **改门禁脚本、仿真平台模型、golden vector** | 那是判它的判据。发现判据有错**写进报告**交 Claude 改，不能自己调 |
| **因为判据（仿真/门禁）跑不通就改实现去迁就它** | 为迁就判据而改实现，比判据本身有错更难发现——判据错了会红，实现被扭曲了却是绿的。撞上就停下写报告 |
| 实现 PRD 明确标记为 "Out of Scope" 的功能 | 范围蔓延 |
| 跳过 check 阶段直接 commit | 流程不完整 |
| 目标与允许改动范围互斥时自行挑一种绕法 | 那是交接件的缺陷。停下来写进报告，缺陷才会被发现；随手绕开就变成"越界但没人提"的既成事实 |

---

## 4. 例外条款

### 4.1 用户显式 inline 改动（仅适用模式 A 双轨）

如果用户在**当前消息**里明确说出以下任一短语，**Claude 可以临时跨界改代码一次**（仅当前轮）：

- `"do it inline"` / `"no sub-agent"`
- `"你直接改"` / `"别派 sub-agent"` / `"main session 写就行"` / `"不用 sub-agent"`

未见用户说出上述短语时，**严禁自行越界**。

> 这些短语讲的是**在哪儿干**（main session 直接改，还是派 sub-agent 去做），
> 与 §1.1「AI 不得调用 AI」不冲突：后者禁的是**跨判据侧/实现侧分界线的自动接力**，
> 不是禁止同一侧内部派 sub-agent。两条一起看就是：
> **同侧内部怎么派都行，跨界那一步永远要开发者按。**

> **模式 B Codex-only / 模式 C Claude-only 下**本条不适用 —— 单 agent 下不存在 sub-agent 派发概念，agent 自身按当前相位行事即可，相位切换由 Trellis 任务状态驱动。

### 4.2 紧急小修

修一个 typo / 注释错别字 / 文档里嵌的过时代码示例 —— 这类**纯文档性**的小修，Claude 可以做。但**只要涉及编译产物**，立刻收手。

---

## 5. 文档命名约定

| 类型 | 命名 | 路径 |
|---|---|---|
| 当前设计基线 | `软件设计说明_<scope>.md` | `doc/` |
| 优化方案 | `优化方案_<YYYY-MM-DD>_<scope>.md` | `doc/` |
| 项目坑点记录 | `pitfalls.md` / `坑点记录.md` | `doc/` 或 `.trellis/spec/firmware/` |
| 项目缺陷记录 | `defect_log.md` | `doc/`（见 [`defect-log.md`](defect-log.md)） |
| 任务 PRD | `prd.md` | `.trellis/tasks/<MM-DD-slug>/` |
| 任务设计 *（复杂任务）* | `design.md` | `.trellis/tasks/<MM-DD-slug>/` |
| **执行计划**（Claude → Codex，正文） | `implement.md` | `.trellis/tasks/<MM-DD-slug>/` |
| **复核请求**（Claude → Codex，正文） | `review-request.md` | `.trellis/tasks/<MM-DD-slug>/` |
| **实现报告**（Codex → Claude） | `impl-report.md` | `.trellis/tasks/<MM-DD-slug>/` |
| **复核报告**（任一方 → 对方，**原样入库**） | `review-report.md` | `.trellis/tasks/<MM-DD-slug>/` |
| 任务 spec 上下文（**清单，非正文**） | `implement.jsonl` / `check.jsonl` | `.trellis/tasks/<MM-DD-slug>/` |
| 协同规则（本文件） | `claude-codex-collaboration.md` | `.trellis/spec/guides/` |

> 加粗那四份是**跨模型交接的证据链**。少了它们，复核就只剩一个结论、无从核对（见 §1.1）。
> `.md` 是正文、`.jsonl` 是 context 清单，两者不可互相替代。

---

## 6. Trellis 阶段对照

> 下面用括号标注**双轨模式 A** 时的 agent 分工；**模式 B/C** 单 agent 时换成同一 agent 在不同相位行事，括号忽略即可。

```
Phase 1 (Plan)          任务相位 [模式 A: Claude 主导 —— 判据侧]
  ├─ task.py create                 ← 站在 main 上建，核对 base_branch
  ├─ task.py set-branch <dir> feat/<slug>
  ├─ trellis-brainstorm
  ├─ prd.md（+ 复杂任务补 design.md）
  ├─ implement.md                   ← 给 Codex 读的执行计划正文
  ├─ implement.jsonl / check.jsonl  ← context 清单
  ├─ 判据侧产物（门禁脚本 / 平台模型 / golden vector）
  └─ task.py start                  ← 任务相位在这里收手
                                       ⇅ 开发者手动切换模型（§1.1）
Phase 2 (Execute)       代码相位 [模式 A: Codex 主导 —— 实现侧]
  ├─ 读 PRD + design.md + implement.md + spec
  ├─ 读 pitfalls-index.md + 相关 pitfalls 条目
  ├─ 改产品代码 + 写单元测试
  ├─ 编译验证（例如 iarbuild 或 make）
  ├─ trellis-check
  └─ impl-report.md                 ← 含"判据侧有问题"的条目，不自行绕开
                                       ⇅ 开发者手动切换模型
Phase 2.5 (Cross-review) 交叉复核 [模式 A: 双向，谁都不复核自己那一侧]
  ├─ review-request.md              ← 请求方写：复核什么、按什么判
  ├─ Codex 复核 Claude 的判据与平台模型
  ├─ Claude 复核 Codex 的实现
  ├─ review-report.md               ← 复核方原文入库，请求方不许转述
  └─ 处置：分级修复 + 记缺陷（引入方/发现方按当场事实填）
                                       ⇅ 开发者手动切换模型
Phase 3 (Finish)        相位接力 [模式 A: Claude + Codex 接力]
  ├─ 代码相位: git commit 代码改动（先 bump 版本宏）
  ├─ 判据侧: commit 判据产物（不 bump 版本宏）
  ├─ 任务相位: 更新 doc/软件设计说明_*.md 到与新代码一致
  ├─ 任务相位: 缺陷记录回头核一遍——归属对不对、固化去向填了没
  ├─ 任务相位: 判断新坑点是否写入项目 pitfall / 反哺模板
  ├─ 任务相位: 可能通过 trellis-update-spec 沉淀新约定
  ├─ task.py archive                ← 跑之前先看 git branch --show-current
  └─ 提 PR 合回 main（--ff-only）
```

> **Phase 2.5 不是可选步骤**，它是 §1「判据独立于实现」在流程上的落点。
> 单 agent 模式（B / C）没有这一相，改走 §0 的降级补偿三条。

---

## 7. 如何让用户判断当前是哪个阶段

- **任务状态 `planning`** → Phase 1，任务相位（模式 A: Claude 当家；模式 B/C: 同一 agent 按任务相位行事）
- **任务状态 `in_progress`** → Phase 2，代码相位（模式 A: Codex 当家，Claude 只读不写代码；模式 B/C: 同一 agent 按代码相位行事）
- **任务状态 `complete` 前的收尾** → Phase 3，相位接力（模式 A: Claude 更新文档 + spec、Codex 收尾 commit；模式 B/C: 同一 agent 完成两件事）

用 `python ./.trellis/scripts/task.py current` 或 `task.py list` 随时查看。
