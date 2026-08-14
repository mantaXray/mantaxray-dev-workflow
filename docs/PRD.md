# PRD · mantaxray-dev-workflow

> 一页看清：**这个仓库要解决什么问题、现在做到哪一步、接下来做什么、什么明确不做。**
>
> 读者是维护者本人和接手的人。日常维护 SOP 在 [`MAINTENANCE.md`](MAINTENANCE.md)，
> 下游可感知的变更在 [`CHANGELOG.md`](CHANGELOG.md)，方法论论证在 [`principles.md`](principles.md)。
> **本文只写"做什么 / 到哪了 / 下一步"，不重复那三份的内容。**
>
> 更新节奏：每次动到"范围"或"下一步"时顺手改；至少每季度随 `MAINTENANCE.md` §10 复核一次。

## 1. 问题与目标

**问题**：同一套开发规范（提交规范、验证判据、复用与跨层思考、AI 角色分工）在每个项目的
`.trellis/spec/` 里被手抄一份，于是 4 个项目 = 4 份互相分叉的副本；MCU 领域知识
（内存/DMA/Flash/RTOS/坑点）也没有稳定归集处，每个新项目从零踩一遍。

**目标**：把规范收敛成**一个可安装的 registry**——

1. **单一数据源**：原则写一次（`principles/`），领域写一次（`domains/<x>/`），
   harness 绑定写一次（`bindings/<y>/`）；可安装模板由 `scripts/compose.py` **生成**，不手抄。
2. **一条命令接入**：新项目 `trellis init -t mcu-base -r <registry>` 即得全套 spec。
3. **知识回流闭环**：项目现场踩的坑 → 去敏抽象 → 回流模板 → 下一个项目开局就避开。
4. **不靠记忆守规矩**：一致性由 `scripts/validate.py` + CI 强制，不靠人自觉。

**成功判据**（可验证，不是感觉）：

| 判据 | 现状 |
|---|---|
| 新 MCU 项目从零到有完整 spec | ✅ 两条命令（`trellis init` + 可选 B3 装 skill） |
| 提交的 `specs/` == 重新合成的 | ✅ `validate.py` 断言，CI 强制 |
| 对 trellis 行为的断言可复验 | ✅ `check_trellis_compat.py` 实测（约 3 秒） |
| 同一条规则在仓库内只有一处源 | ⚠️ 仓库内已消除；**跨仓库分叉未收敛**（见 §4.1） |
| 下游能判断自己用的是哪版模板 | ❌ 无版本号，只能看内容/git 历史（见 §4.3） |

## 2. 范围

**做**：跨领域原则层、MCU 领域层、trellis 绑定层、可安装模板生成、bootstrap skill、
一致性门禁与 trellis 兼容性门禁、维护者文档。

**明确不做**（越界了就该拆出去，别往这里塞）：

- ❌ **具体项目的现场事实**——项目代号、客户信息、寄存器编号、内网 IP、一次性路径。
  留在项目 `doc/`，回流前必须去敏。
- ❌ **长篇复盘 / 截图 / 日志 / 协议附件**——放外部知识库（[`external-knowledge-base.md`](external-knowledge-base.md)），
  模板里只留短规则和索引链接。
- ❌ **替 trellis CLI 做事**——本仓库只是 registry 内容；CLI 的缺陷（只认一个 `-t`、
  装不了 skill、找不到模板仍返回 0）**登记为断言并绕开**，不 fork 不打补丁。
- ❌ **公司组织特化**——SVN 节奏之外的内网服务器、产品线架构、汇报口径属公司框架层。
- ❌ **把厂商工具写进 `principles/`**——原则层必须无厂商。任何具体工具（含 §4 的
  open-code-review）只能落在 `bindings/<工具>/`，换工具时原则层零改动。

## 3. 现状（已交付）

| 能力 | 载体 | 状态 |
|---|---|---|
| 原则层（判据独立、提交规范、缺陷记录、复用/跨层思考） | `principles/` 5 个文件 | ✅ |
| MCU 领域层（内存/DMA/Flash/RTOS/UI/存储/命令契约/坑点库/编码与版本控制） | `domains/mcu/` 16 个文件 | ✅ |
| trellis 绑定层（角色分工与交叉复核、任务相位流程） | `bindings/trellis/` 2 个文件 | ✅ |
| 可安装 spec 模板 `mcu-base` | `compose.json` → `specs/mcu-base/`（生成物） | ✅ |
| 一次性收尾 skill `mcu-bootstrap` | `skills/mcu-bootstrap/SKILL.md` | ✅（trellis 装不了 skill，需手工 B3） |
| 一致性门禁（内嵌副本逐字节比对、生成物一致、黑名单） | `scripts/validate.py` + CI | ✅ |
| trellis 行为断言的唯一数据源 + 实测门禁 | `scripts/trellis-compat.json` + `check_trellis_compat.py` | ✅ 校准至 0.6.14 |
| 远端一致性检查（本地也算一个来源） | `scripts/check_remote_sync.py`、`push-all.sh` | ✅ |
| 双镜像分发（GitHub 主 + Gitee 国内） | README B1 表 | ✅ 两个镜像均被 `--with-template` 实测覆盖 |
| 私有开发仓 + 公开发布镜像的单向拓扑 | `private` / `origin` / `gitee`，`push-all.sh` | ✅ |
| 维护者文档（维护 SOP / 变更记录 / 坑点回流 / 原则论证） | `docs/` | ✅ 不随 `trellis init` 下发 |

变更历史与下游迁移命令见 [`CHANGELOG.md`](CHANGELOG.md)。

## 4. 下一步

> 优先级判据：**先断根（消除副本增殖），再扩面（加领域），最后加形式（版本号）。**
> 一次只推一项。

| 优先级 | 要做什么 | 完成判据 |
|---|---|---|
| P0 | **收敛跨仓库的重复规则**——仓库内的副本增殖已由 compose 断根，跨仓库那一半还没有 | 每条规则只有一个源，其余是引用或实例化 |
| P1 | **拆掉 `compose.json` 里登记的混层条目**——4 条已拆 3 条半，剩「绑定层分工表里的模型名参数化」 | `compose.json` 里不再有 `todo` |
| P2 | **新增 `domains/web/` 与 `domains/service/`** —— 第二、第三个领域落成可安装模板 | 两个模板可 `trellis init` 装上，且原则层零改动 |
| P3 | **上 semver**——方案已定（`MAINTENANCE.md` §7.3），触发条件是出现第一个"下游问我用的是哪版"的真实场景，不按日历 | 下游能一眼看出自己装的是哪版 |
| P4 | **把坑点库导出成机器可读的评审规则**——新增 `bindings/opencodereview/`，详见 §4.1 | 坑点条目能按 glob 注入到评审者眼前，不再依赖"希望 agent 读过" |

**先 P1 再 P2**：领域层拆干净之前抽第二个领域，会把混层一起复制过去。

### 4.1 P4 · 坑点库 → 机器可读评审规则（2026-08-14 定方案，未动手）

**动机不是"多接一个评审工具"**，是坑点库现在只能被动生效——它进了 spec，但是否被读、是否被想起来，全看 agent 当时的注意力。
[open-code-review](https://github.com/alibaba/open-code-review)（Apache-2.0）的项目级规则文件
`<repo>/.opencodereview/rule.json` 提供了一个**按 glob 逐文件强制注入 prompt** 的接口：
四层优先级（CLI 参数 > 项目 > 全局 > 内置），项目那层可提交进仓库。
于是 `PIT-STYLE-002` 挂 `**/*.css`、`PIT-FX-001` 挂 `**/*.js`、MCU 的 DMA/cache 条目挂 `**/*.c`——
**规则内容我们已经有了，缺的只是让工具吃进去的格式**。

**分层归属**（这是采纳的前提，不是实现细节）：

- 规则内容 = `domains/<x>/pitfalls.md` + coding-standard，**已存在，不新写**
- `rule.json` 格式 = 工具特定 → 新增 `bindings/opencodereview/`，产物由 `compose.py` 生成
- 原则层零改动（见 §2 明确不做的最后一条）
- 落地位置在**项目根**而非 `.trellis/`，`trellis init` 管不着 → 归 `skills/mcu-bootstrap`，
  与它已负责的 AGENTS.md 托管块 / `.gitignore` 合并 / `svn:ignore` 是同类动作

**挂在流程哪一步**：trellis 的 Phase 3 check，**不做 pre-commit**。价值在于它是**没看过实现推理的第三方**，
补上角色分工里"判据独立于实现"缺的那一环；代价是一次评审数分钟量级，挡不住提交节奏。

**先用 delegate 模式**（`ocr delegate`，不需要 API key）：ocr 只做规则匹配与文件筛选，LLM 由已有的
Codex/Claude 出。这样规则文件的价值立刻兑现，不引入第二份模型账单，也避开"它的修复建议质量明显低于它的发现"
这个坑——药方由自己的 agent 开，遵守自己的 spec。

**分期**：P4a 先做 web 域（素材现成：`PIT-STYLE-002/003` 即由此产生）；P4b 再做 MCU 域，
重点是**覆盖内置的 C 规则**——上游 `c.md` 是桌面/POSIX 取向（malloc/free 配对、Valgrind），
对禁用动态分配的固件部分是反的，且完全不覆盖 DMA cache 一致性、ISR 共享变量的 `volatile`、链接段放置、Flash 粒度。

**已实测确认**（2026-08-14，在一个下游静态站仓库上试跑了一次真实提交的评审；
明细见 [`PRD.local.md`](PRD.local.md)）：

- 项目级 `rule.json` 生效，`ocr rules check` 可验证某个文件命中的规则来源与 pattern
- 一次评审报 6 条，人工复核 3 条为真（含 1 条当时线上活着的视觉缺陷），已在下游建任务修复；
  3 条真缺陷全是**跨文件的级联 / 断点一致性问题**——正是写实现的人最看不见的那一类，
  与"第三方评审"的定位吻合
- 副产物：`PIT-STYLE-002`（后代选择器捕获 JS 动态插入的元素）、
  `PIT-STYLE-003`（新布局工具类自带断点）已入 `domains/web/pitfalls.md`

**已知限制**（写进 binding，不要让下游自己踩）：

- 只读 git diff → **MCU 双轨里的 SVN 轨用不了**，只覆盖 Git 轨
- `.md` 默认按 `unsupported_ext` 排除；要评审规范文档须用 `include` 字段显式绕过。
  对**本仓库自身**（提交几乎全是 `.md`）意味着默认配置下它等于不存在
- 一次评审耗时数分钟、请求数上百，会撞中转限流

**待上游解锁**（不是本仓库能推的）：trellis 支持从 registry 装 skill → 可删掉 README 的
B3 手工步骤；`trellis init` 找不到模板时返回非 0 → 可删掉 README 里"不要信退出码"的警告。
两条都已登记为 `check_trellis_compat.py` 的断言——**断言哪天开始失败，就是可以动手的信号。**

## 5. 依赖与风险

| 项 | 风险 | 缓解 |
|---|---|---|
| trellis CLI（当前 0.6.14） | 上游破坏性变更让文档静默过期 | `trellis-compat.json` 集中断言 + 实测门禁；升级流程见 `MAINTENANCE.md` §2.6 |
| `trellis init` 静默失败 | 打错 `-t` 会装上 fullstack spec 且退出码 0 | README 显式警告 + 门禁识别 fallback；**不要拿 `$?` 写自动化** |
| GitHub / Gitee 双镜像漂移 | 下游按镜像 clone 到旧内容 | `check_remote_sync.py` 断言两个镜像一致，接在发布之后 |
| 生成物与源漂移 | 有人直接改 `specs/` | `validate.py` 断言"提交的 == 重新合成的"，CI 强制。**改源，不要改产物。** |
| 论证要引用下游私有项目 | 仓库开源 | 明细只进本地附录，公开文档只留结论。**泛称不等于脱敏**——名字换掉，路径、行数、目录结构还在 |
| open-code-review（§4.1 P4，尚未采纳） | 引入第三方工具依赖：其内置规则可能与本仓库判据冲突，且需要一份模型凭证 | 规则只落 `bindings/`，原则层不受影响，撤回成本 = 删一个目录；优先 delegate 模式，不额外配凭证 |

> 维护侧的风险与节奏（发布门禁、单人维护、镜像认证等）属于 SOP，见 [`MAINTENANCE.md`](MAINTENANCE.md)。
