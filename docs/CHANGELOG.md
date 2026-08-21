# CHANGELOG

> 只记录**下游会感知到**的跨项目影响：`.trellis/spec/` 的内容变更、registry URL 与模板 id
> 变更、需要下游执行的迁移命令、以及用得到的 trellis 行为实测结论。
> 一行一条，按日期倒序，前缀 `BREAKING:` / `ADD:` / `DEL:` / `FIX:`。BREAKING 必须附下游迁移命令。
> 详细约定见 [`MAINTENANCE.md`](MAINTENANCE.md) §7.2。
>
> **维护侧的流水不写在这里**（CI、门禁脚本、分支保护、仓库拓扑、维护者文档的增删）——
> 那些下游感知不到，属于本仓库自己的运维史。

## 2026-08-14 · web 坑点库补两条

> `specs/web-base/web/` 的规则内容有变，`mcu-base` 不受影响。
> registry URL 与模板 id 不变。已装 `web-base` 的项目按 §4.2 同步 `pitfalls.md` 与 `pitfalls-index.md`。

- ADD: `web/pitfalls.md` 两条，均由下游一次真实提交的第三方评审复核得出——
  - `PIT-STYLE-002` **后代选择器捕获 JS 后插入的元素**：`.parent tag{}` 会匹配脚本运行时
    插入的同类元素；覆盖规则若只列动画属性，容器上的 `padding`/`letter-spacing` 会照常生效。
    样式表单看是对的，**只有脚本跑起来才崩**，定高 + `overflow:hidden` 还会把证据裁掉。
  - `PIT-STYLE-003` **新布局工具类自带断点**：断点值必须取自样式表里已有的那一组，
    并复刻邻近工具类塌缩时的收边处理。否则会留下一段窄视口区间两套网格列数打架，
    **而那段区间恰好不在任何人实际测的两个宽度上**。
- ADD: `web/pitfalls-index.md` 的 ID 表与症状表同步补两行。

## 2026-08-13 · 模板去个人化 + 判据侧规则回流

> `.trellis/spec/` 的**规则内容**有变（协同规则与编码规范各三条），
> registry URL 与模板 id 不变。已 init 的项目按 §4.2 同步即可。

- BREAKING(轻): **文件头模板的 `Author` 由真名改为 `{{AUTHOR}}` 占位符**。
  取值改在 `firmware/project-context.md` 新增的 "File Header Values" 一节里填，
  **每个项目填一次**（与 `{{ORGANIZATION}}` / `{{PROJECT_YEAR}}` 并列）。
  - 下游迁移：同步 `coding-standard.md` 与 `project-context.md` 后，在后者填上本项目的取值。
    **已有源文件里写好的文件头不用动。**
- ADD: `guides/claude-codex-collaboration.md` 三条——代码相位的禁止项从「改 PRD」扩到
  「写入任何判据侧文件」并给出唯一出口（`impl-report.md` 的「给判据侧的建议」）；
  交接前后各加一次 `git show --stat` 对账（报告以提交为准）。
- ADD: `firmware/coding-standard.md` §3.3 三条——所有函数（含 `static`）都要
  `@brief`/`@param`/`@return`；注释回答「为什么」；陈述硬件行为要写依据来源，
  单一来源且未验证的显式标注「未验证」。
- FIX: **README 的安装命令一直是错的**——`npm install -g trellis` 装到的是 npm 上
  不带 scope 的同名包（另一个项目，当前 4.x），本 registry 要的是
  [`@mindfoldhq/trellis`](https://www.npmjs.com/package/@mindfoldhq/trellis)。
  两个语言版都已改，并链上上游仓库 [mindfold-ai/trellis](https://github.com/mindfold-ai/trellis)。
- FIX: 模板里的现场事实与真人姓名换成可迁移的表述，规则本身不变。

## 2026-08-13 · 源按层拆干净（产物不变）

> **`.trellis/spec/` 的规则内容没有变化**，文件名、章节编号、`PIT-*` ID 全部照旧。
> 下游**不需要做任何事**。这条记在这里只是因为合成产物里多了几行「本节属哪一层」的标注。

- DOCS: `verification.md` / `version-control.md` / `pitfalls.md` / `claude-codex-collaboration.md`
  四份文件在模板仓库内部按层拆开了源（通用规则 → `principles/`，工具链与芯片相关 → `domains/mcu/`，
  trellis 任务字段 → `bindings/trellis/`），由 `compose.json` 按顺序拼回同一个产物。
  **产物的章节编号刻意保持不变**——下游文档里引用过 `version-control.md §2` 这类编号的不受影响。

## 2026-08-11 · 公开仓库历史改写 + 开发/发布分离

> **registry URL、模板 id、`.trellis/spec/` 内容全部不变。** 用 `trellis init` 的下游项目
> 不需要做任何事——它每次都重新 clone。**只有 clone 过本仓库本身的人受影响。**

- BREAKING: **公开仓库的 git 历史被改写**（删库重建），**全部 commit hash 因此改变**。
  - 下游迁移（**只针对 clone 过本仓库的人**）：
    ```bash
    git fetch origin && git reset --hard origin/main   # 不要 merge，会把旧历史又拉回来
    ```
    本地有未推送的改动就先 `git format-patch` 存出来，reset 后再 apply。
  - 用 `trellis init -r <registry-url>` 的项目：**无需任何操作**。
- ADD: **开发仓与发布镜像分离**。日常开发在一个私有仓库进行，GitHub / Gitee 两个公开
  仓库变成单向发布镜像，只接收 `main`。对下游没有影响，但意味着**公开仓的提交是批次到达的**，
  不再是每次改动都实时可见。
  - 外部 issue / PR 仍然走公开的 GitHub 仓库，照常提，只是合并后会从私有仓发布回来。

## 2026-08-10 · 重组（第二批）

> 仓库更名并按层重组：`trellis-mcu-templates` → **`mantaxray-dev-workflow`**。
> MCU 从「整个仓库」降级为「一个领域」，原则层独立出来，可安装模板改为生成而非手写。

- BREAKING: **仓库改名**。registry URL 随之变化：
  | 来源 | 新值 |
  |---|---|
  | GitHub | `gh:mantaXray/mantaxray-dev-workflow` |
  | Gitee（国内快） | `https://gitee.com/manta-xray/mantaxray-dev-workflow` |
  - 下游迁移：新项目直接用新 URL。**已 init 的项目**若 `.trellis/config.yaml` 里有 `registry:` 段
    （trellis ≥ 0.6.14 才有），把 `source` 改成新值；0.6.5/0.6.7 建的项目没有这一段，不受影响。
  - GitHub/Gitee 的改名重定向暂时有效，但**不要依赖它**。
- BREAKING: **模板 id `mcu-stm32-base` → `mcu-base`**。理由：硅层确实在 STM32 上验证，
  但整个 bundle 里约一半内容从不依赖芯片系列，名字把不该锁的东西锁住了。
  - 下游迁移：`trellis init` 命令里 `-t mcu-stm32-base` 改成 `-t mcu-base`；
    有 `registry:` 段的项目同步改 `template:` 字段。
  - ⚠️ **不改会静默出错**：见下面那条 `trellis init` 的退出码问题。
- **`.trellis/spec/` 的内容布局不变**（仍是 `firmware/` + `guides/`，文件名全部不变）。
  这是刻意的——spec 之间的相对链接和已安装项目都不会断。**只有 registry URL 和模板 id 变了。**
- ADD: **源按层重组，`specs/` 改为生成物**（`principles/` + `domains/<x>/` + `bindings/<y>/`
  → `compose.json` → `specs/`）。给要提 PR 的人：**改源，不要改产物**，
  `validate.py` 断言「提交的 == 重新合成的」。
- ADD: **实测发现并记录了一个静默失败**——**`trellis init` 找不到模板时仍返回 0**，
  只在 stdout 打一行 `Template "<id>" not found`，然后**装上内置的 fullstack spec**
  （MCU 项目里会出现 `backend/` `frontend/`）。registry 连不上同样返回 0 且不建 spec 目录。
  **init 后请核 `.trellis/spec/` 里有没有 `firmware/`，不要信退出码。**

## 2026-08-10

> 来源：一个 GD32L23x 项目的三周实践回流，外加 trellis 0.6.7 → 0.6.14 升级校准。

- BREAKING: `firmware/version-control-git.md` §1/§2 的**双语提交模板已删除**（`摘要 / 关键变更 / 验证` + English 对照），换成结论式规范：标题写结论并带正确答案、标出执行方与环节、处置量化；正文按 `[阻断]/[重要]/[一般]` 分级写现象→根因→改法→实测证据，并要求写"确认无误的部分"与"做不到的部分"。新增 `tools` type（判据侧产物），`scope` 放开到 `review`/`task`/`spec`/`framework` 等。
  - 依据：原模板在一个真实项目的 154 个 commit 里**使用次数为 0**，只有 5 条提到版本号。
  - 下游迁移：**不改历史、不 amend**。已推的 commit 保持原样，下一条按新规范写即可。若项目在自己的 spec 里复制过旧模板，删掉那份改为引用 `version-control-git.md`。
- BREAKING: 角色分界线由「代码 / 非代码」改为「**实现侧 / 判据侧**」，且**复核交叉、谁都不复核自己那一侧**。Claude 现在拥有 `tools/**` 门禁脚本与仿真平台模型且**不能改单元测试**；Codex 拥有产品代码与单元测试且**不能改门禁脚本与平台模型**，也**不得因为判据跑不通就改实现去迁就它**。
  - 下游迁移：无需改文件。但 `.trellis/spec/` 里若有项目本地的分工描述，按新分界线核一遍；AI 会话里旧的"Claude 不写代码"口径需要更正。
- ADD: 工作流新增 **Phase 2.5 交叉复核**，配套交接件 `implement.md`（执行计划正文）、`review-request.md`、`impl-report.md`、`review-report.md`（**复核方原文入库，请求方不许转述**）。同时明确 `.md` 是正文、`.jsonl` 是 context 清单，两者不可互替（对齐 trellis 0.6.14 自身约定）。
- ADD: **单 agent 模式（Codex-only / Claude-only）的降级补偿**三条硬规则 —— 判据期望值必须来自实现之外、不许同相位既改实现又改判据、必须明写"本任务未经跨模型复核"。此前这两种模式对"判据独立于实现"没有任何交代。
- ADD: 「AI 不得调用 AI」明确了边界 —— 禁的是**跨判据侧/实现侧的自动接力**，不禁同侧 sub-agent，也不禁 `trellis channel`。判定标准：这次交接是开发者按的，还是模型自己按的。
- ADD: `guides/defect-log.md` —— 缺陷记录的建法、字段、两条纪律（**修之前记**、**归属不能靠回忆**）与汇报口径。已挂进 `guides/index.md` 与 `task-process.md` 的 Finish Phase。
- ADD: `firmware/version-control.md` 新增 §2 分支纪律（一任务一分支、归档即合并、`main` 只接收合并、`--ff-only`），并接到 trellis 原生字段 `task.py set-branch` / `set-base-branch`。**附一个静默坑**：`base_branch` 在建任务时自动盖章，解析不到 remote 时回退成当前分支——Git/SVN 双轨项目的 git 侧常无 remote，于是 PR 目标会被盖成特性分支自己。
- ADD: `firmware/pitfalls.md` 新增 `PIT-SYNC-001/002/003`（改契约要同步核查代码 / 契约自相矛盾时不许动代码 / 交接件里对工具行为的断言必须核对过再写），并已登记进 `pitfalls-index.md` 的快速索引与症状入口。
- ADD: `firmware/verification.md` 补两节（英文）—— 判据必须独立于实现（文档 / 外部工具 / 性质判据三种来源），以及**先证明门禁会失败、而且要走完整条链**（纯判据函数自检不够；样本要同时放违规、边界、合规）。
- ADD: **Gitee 镜像可作为 registry 使用** —— 必须完整 HTTPS URL，**没有 `gitee:` 简写**。
  （原理：trellis 把未知域名当自建实例，解析成 `https://<host>/<repo>.git` 直接 clone，不调厂商 API。）
- FIX: `firmware/version-control.md` 章节顺延后的编号断链 —— 子标题 `2.1~2.5` → `3.1~3.5`，§0 的包引用 `§1/§3/§4/§5` → `§1/§4/§5/§6`。**下游若在项目文档里引用过这些章节号，需同步更新。**
- DOCS: spec 现在**明确标注两层** —— 硅/工具链层（换芯片必须逐条重核）与跨厂商流程层（换芯片直接适用）。分层对照见 `firmware/index.md`；`guides/` 整个目录属于流程层。
- DOCS: 现场实测数据（38 条用例漏 2 条 / 0 条、15 条缺陷分布）保留，但**前置说明局限**：单项目样本、对照组差异不止一条规则、只覆盖已跑起来的验证层。
- DOCS: 校准到 **trellis 0.6.14**（0.6.7 → 0.6.14 全部非破坏性）。README 的两条 caveat 复验仍成立：`trellis init` 只认一个 `-t`；registry 装不了 skill，`mcu-bootstrap` 仍需手工装。

## 2026-06-03

- DOCS: README 的「使用方法」按用户身份重排为 Path A（本机一次性准备）+ Path B（每个新项目走一遍），
  并新增 B6 验证清单（一次跑 6 条命令核对 AGENTS.md marker、`.gitignore` 顺序、`doc/README.md`、
  版本宏、git remote、`svn:ignore`）。
  - 下游已 init 项目无需重跑：按 B6 清单核对一遍即可；缺 SKILL.md 或 Codex hooks 没批就照 B3 / B4 补做。

## 2026-05-29

- BREAKING: 把 `bootstrap-checklist.md`、`external-knowledge-base.md`、`pitfall-feedback-loop.md`
  移到模板仓库的 `docs/`，**不再随 `trellis init` 发到下游项目**。下游 `.trellis/spec/` 文件数 23 → 20。
  - 下游迁移：
    ```bash
    cd <下游项目>
    rm -f .trellis/spec/guides/bootstrap-checklist.md \
          .trellis/spec/guides/external-knowledge-base.md \
          .trellis/spec/guides/pitfall-feedback-loop.md
    git commit -am "chore(spec): drop maintainer-only docs from local spec"
    ```
  - 这些文档现在只由维护者参考；AI agent 不读它们。
- ADD: AGENTS.md managed block 新增 `<!-- MCU-BOOTSTRAP:MODE <codex-only|dual-track|claude-only> -->` 标记。
  `mcu-bootstrap` skill Step 4 现在会询问协同模式并写入。
  - 下游已 bootstrap 的项目升级方式：手工在 managed block 的 `STARTED`/`DONE` 行后加一行
    `<!-- MCU-BOOTSTRAP:MODE codex-only -->`（按团队实际填）；或重跑 skill 让它补。
- ADD: `firmware/index.md` 改为 Tier 1（必读）+ Tier 2（按变更触发）分层。默认任务读量从
  7 个文件 (~700 行) 降到 2 个文件 + index 本身 (~70 行)。
  - 下游无破坏：所有 Tier 2 文件原位不动，只是触发条件更明确。

## 2026-05-28

- DEL: `firmware/pitfalls/` 空目录及其 `README.md`。拆分约定改为：单分类 >10 条时拆到
  `firmware/pitfalls-<category>.md` 同级文件（不再用子目录）。
  - 下游迁移（如果之前从模板拿到了这个目录）：
    ```bash
    cd <下游项目>
    rm -rf .trellis/spec/firmware/pitfalls/
    git commit -am "chore(spec): drop unused pitfalls/ subdirectory"
    ```
