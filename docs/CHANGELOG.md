# CHANGELOG

> 只记录**下游会感知到**的跨项目影响。一行一条，按日期倒序，前缀 `BREAKING:` / `ADD:` / `DEL:` / `FIX:`。BREAKING 必须附下游迁移命令。详细约定见 [`MAINTENANCE.md`](MAINTENANCE.md) §7.2。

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
- FIX: 模板与维护者文档里的现场事实、真人姓名、本机代理参数一律移出公开树，
  只留可迁移的规则与结论。
- FIX: **README 的安装命令一直是错的**——`npm install -g trellis` 装到的是 npm 上
  不带 scope 的同名包（另一个项目，当前 4.x），本 registry 要的是
  [`@mindfoldhq/trellis`](https://www.npmjs.com/package/@mindfoldhq/trellis)。
  维护者文档里一直写的是对的（`npm i -g @mindfoldhq/trellis@latest`），只有面向
  新用户的 README 错，**照 README 走的人第一步就装错**。两个语言版都已改，
  并链上上游仓库 [mindfold-ai/trellis](https://github.com/mindfold-ai/trellis)。

## 2026-08-11 · 公开仓库历史改写 + 开发/发布分离

> **registry URL、模板 id、`.trellis/spec/` 内容全部不变。** 用 `trellis init` 的下游项目
> 不需要做任何事——它每次都重新 clone。**只有 clone 过本仓库本身的人受影响。**

- BREAKING: **公开仓库的 git 历史被改写**（删库重建）。`docs/principles.md` 的两个 commit
  里点名了三个**私有**下游仓库（连同 spec 路径和行数），用来论证副本增殖；仓库开源后
  这属于泄漏。现已替换为 `<downstream-mcu-framework-repo>` 这类占位符，旧 commit 不再存在
  （实测 `164bfd2` 返回 `422 No commit found`）。**全部 commit hash 因此改变。**
  - 下游迁移（**只针对 clone 过本仓库的人**）：
    ```bash
    git fetch origin && git reset --hard origin/main   # 不要 merge，会把旧历史又拉回来
    ```
    本地有未推送的改动就先 `git format-patch` 存出来，reset 后再 apply。
  - 用 `trellis init -r <registry-url>` 的项目：**无需任何操作**。
- ADD: **开发仓与发布镜像分离**。日常开发在一个**私有**仓库进行，GitHub / Gitee 两个公开
  仓库变成单向发布镜像，只接收 `main`。对下游没有影响，但意味着**公开仓的提交是批次到达的**，
  不再是每次改动都实时可见。
  - 外部 issue / PR 仍然走公开的 GitHub 仓库，照常提，只是合并后会从私有仓发布回来。
- DEL: 公开仓 `main` 的 **Ruleset 不再强制 PR 和 CI 绿**，只保留「禁 force-push + 禁删分支」。
  内容门禁前移到推送之前（`scripts/validate.py`，`push-all.sh` 第一步 + pre-push hook 都跑），
  公开仓 CI 变为事后校验。
- ADD: `scripts/validate.py` §8b —— 全树扫描已登记的私有仓库名，命中即红。名字 base64
  存放，脚本本身不明文泄漏也不会自己触发自己。这类论证今后写泛称，真名放 `docs/PRD.local.md`
  （`*.local.md` 已 gitignore）。
- ADD: `docs/PRD.md` —— 一页看清目标 / 范围 / 现状 / 下一步（维护者文档，不下发）。

## 2026-08-10 · 重组（第二批）

> 仓库更名并按层重组：`trellis-mcu-templates` → **`mantaxray-dev-workflow`**。
> MCU 从「整个仓库」降级为「一个领域」，原则层独立出来，可安装模板改为生成而非手写。

- BREAKING: **仓库改名**。三处远端都已改名，registry URL 随之变化：
  | 来源 | 新值 |
  |---|---|
  | GitHub | `gh:mantaXray/mantaxray-dev-workflow` |
  | Gitee（国内快） | `https://gitee.com/manta-xray/mantaxray-dev-workflow` |
  - 下游迁移：新项目直接用新 URL。**已 init 的项目**若 `.trellis/config.yaml` 里有 `registry:` 段
    （trellis ≥ 0.6.14 才有），把 `source` 改成新值；0.6.5/0.6.7 建的项目没有这一段，不受影响。
  - GitHub/Gitee 的改名重定向暂时有效，但**不要依赖它**。
- BREAKING: **模板 id `mcu-stm32-base` → `mcu-base`**。理由：硅层确实在 STM32 上验证，
  但整个 bundle 里约一半内容从不依赖芯片系列，而这批 GD32 回流几乎全落在那一半里；
  名字把不该锁的东西锁住了。
  - 下游迁移：`trellis init` 命令里 `-t mcu-stm32-base` 改成 `-t mcu-base`；
    有 `registry:` 段的项目同步改 `template:` 字段。
  - ⚠️ **不改会静默出错**：见下面那条 `trellis init` 的退出码问题。
- BREAKING: **`.trellis/spec/` 的内容布局不变**（仍是 `firmware/` + `guides/`，文件名全部不变）。
  这是刻意的——spec 之间的相对链接和已安装项目都不会断。**只有 registry URL 和模板 id 变了。**
- ADD: **源按层重组，`specs/` 改为生成物**：
  - `principles/` —— 与领域/模型/harness 无关的原则（判据独立性、提交规范、缺陷记录、复用与跨层思考）
  - `domains/mcu/` —— 硅层与工具链
  - `bindings/trellis/` —— 任务与阶段机制
  - `compose.json` 是唯一映射表，`scripts/compose.py` 生成 `specs/`，
    `scripts/validate.py` 断言「提交的 == 重新合成的」。**改源，不要改产物。**
  - 为什么要生成：`trellis init` 只认一个 `-t`，每个可安装模板必须自包含原则+领域；
    手工复制就是在仓库内部重造副本增殖。
- ADD: **实测发现并记录了一个静默失败**——**`trellis init` 找不到模板时仍返回 0**，
  只在 stdout 打一行 `Template "<id>" not found`，然后**装上内置的 fullstack spec**
  （MCU 项目里会出现 `backend/` `frontend/`）。registry 连不上同样返回 0 且不建 spec 目录。
  **init 后请核 `.trellis/spec/` 里有没有 `firmware/`，不要信退出码。**
  已登记为断言并由门禁覆盖（门禁现在会显式识别这种 fallback，而不是只看「有没有生成 spec」）。
- BREAKING: **移除公司内网 Gitea 镜像**（原 `origin`）。这是个人仓库，没有理由把它备份到公司服务器上；
  异地备份由 GitHub + Gitee 两处承担。`origin` 现在指向 GitHub（原 `github` remote 改名）。
  - 本地迁移：`git remote remove origin && git remote rename github origin`
  - `push-all.sh` 相应改为「gitee 直推 + origin(GitHub) 走 PR」。
- FIX: `docs/branch-protection-setup.md` **优先级整个反过来了**。原文写「内网 Gitea 优先级最高，
  GitHub 在 free personal + private 下服务端保护基本不可用」——**仓库开源为 public 之后这条限制不存在了**，
  Rulesets 正常强制生效（本仓库实测：强制 PR + `validate` CI 绿才能合并 + 禁止直推 main）。
  现在 **GitHub 是唯一真正强制的闸门**，Gitee 是镜像。private + free personal 的那张限制表
  作为历史备注保留，因为再建私有个人仓库时仍然适用。
- ADD: `scripts/check_remote_sync.py` —— 比对本地与各远端的 `main`。
  **本地也算一个来源**：促成它的那次事故是三个远端彼此一致、而全部落后于本地。
  已接进 `push-all.sh` 推送之后。
- ADD: `docs/principles.md` —— 15 条原则分六组，每条带失败模式、MCU 实例化与博客实例化。
  含新增的**节奏与承诺组**（P-11~P-15：上层只写判断数字聚合生成、WIP 上限与「本周不碰」清单、
  时间盒总量封顶、隐形工作可见、顺延计次）。
- FIX: README 里「trellis ≤ v0.5.19 装不了 skill」的版本说法过期。已对 0.6.14 复验：
  **仍然装不了**，`mcu-bootstrap` 依旧需要手工装（B3 步骤），并由门禁断言覆盖——
  哪天断言开始失败，B3 就能删了。

## 2026-08-10

> 来源：一个 GD32L23x 项目的三周实践回流，外加 trellis 0.6.7 → 0.6.14 升级校准。
> **本节含 `cd1f188` 的补记** —— 那次回流当时漏了 CHANGELOG。

**下游需要知道的行为变化**

- BREAKING: `firmware/version-control-git.md` §1/§2 的**双语提交模板已删除**（`摘要 / 关键变更 / 验证` + English 对照），换成结论式规范：标题写结论并带正确答案、标出执行方与环节、处置量化；正文按 `[阻断]/[重要]/[一般]` 分级写现象→根因→改法→实测证据，并要求写"确认无误的部分"与"做不到的部分"。新增 `tools` type（判据侧产物），`scope` 放开到 `review`/`task`/`spec`/`framework` 等。
  - 依据：原模板在一个真实项目的 154 个 commit 里**使用次数为 0**，只有 5 条提到版本号。
  - 下游迁移：**不改历史、不 amend**。已推的 commit 保持原样，下一条按新规范写即可。若项目在自己的 spec 里复制过旧模板，删掉那份改为引用 `version-control-git.md`。
- BREAKING: 角色分界线由「代码 / 非代码」改为「**实现侧 / 判据侧**」，且**复核交叉、谁都不复核自己那一侧**（`cd1f188` 定的原则，本批补齐执行清单）。Claude 现在拥有 `tools/**` 门禁脚本与仿真平台模型且**不能改单元测试**；Codex 拥有产品代码与单元测试且**不能改门禁脚本与平台模型**，也**不得因为判据跑不通就改实现去迁就它**。
  - 下游迁移：无需改文件。但 `.trellis/spec/` 里若有项目本地的分工描述，按新分界线核一遍；AI 会话里旧的"Claude 不写代码"口径需要更正。
- ADD: 工作流新增 **Phase 2.5 交叉复核**，配套交接件 `implement.md`（执行计划正文）、`review-request.md`、`impl-report.md`、`review-report.md`（**复核方原文入库，请求方不许转述**）。同时明确 `.md` 是正文、`.jsonl` 是 context 清单，两者不可互替（对齐 trellis 0.6.14 自身约定）。
- ADD: **单 agent 模式（Codex-only / Claude-only）的降级补偿**三条硬规则 —— 判据期望值必须来自实现之外、不许同相位既改实现又改判据、必须明写"本任务未经跨模型复核"。此前这两种模式对"判据独立于实现"没有任何交代。
- ADD: 「AI 不得调用 AI」明确了边界 —— 禁的是**跨判据侧/实现侧的自动接力**，不禁同侧 sub-agent，也不禁 `trellis channel`。判定标准：这次交接是开发者按的，还是模型自己按的。
- ADD: `guides/defect-log.md`（`cd1f188` 新增，本批补记）—— 缺陷记录的建法、字段、两条纪律（**修之前记**、**归属不能靠回忆**）与汇报口径。已挂进 `guides/index.md` 与 `task-process.md` 的 Finish Phase。
- ADD: `firmware/version-control.md` 新增 §2 分支纪律（一任务一分支、归档即合并、`main` 只接收合并、`--ff-only`），并接到 trellis 原生字段 `task.py set-branch` / `set-base-branch`。**附一个静默坑**：`base_branch` 在建任务时自动盖章，解析不到 remote 时回退成当前分支——Git/SVN 双轨项目的 git 侧常无 remote，于是 PR 目标会被盖成特性分支自己。
- ADD: `firmware/pitfalls.md` 新增 `PIT-SYNC-001/002/003`（改契约要同步核查代码 / 契约自相矛盾时不许动代码 / 交接件里对工具行为的断言必须核对过再写），并已登记进 `pitfalls-index.md` 的快速索引与症状入口。
- ADD: `firmware/verification.md` 补两节（英文）—— 判据必须独立于实现（文档 / 外部工具 / 性质判据三种来源），以及**先证明门禁会失败、而且要走完整条链**（纯判据函数自检不够；样本要同时放违规、边界、合规）。
- FIX: `firmware/version-control.md` 章节顺延后的编号断链 —— 子标题 `2.1~2.5` → `3.1~3.5`，§0 的包引用 `§1/§3/§4/§5` → `§1/§4/§5/§6`，`docs/bootstrap-checklist.md` 里 bump 规则的指向 `§2` → `§3`。**下游若在项目文档里引用过这些章节号，需同步更新。**
- DOCS: spec 现在**明确标注两层** —— 硅/工具链层（换芯片必须逐条重核）与跨厂商流程层（换芯片直接适用）。分层对照见 `firmware/index.md`；`guides/` 整个目录属于流程层。模板 id 仍是 `mcu-stm32-base`（未改名、未拆分），但 `index.json` 的 name/description/tags 已改为反映两层结构并加 `gd32`。
- DOCS: 现场实测数据（38 条用例漏 2 条 / 0 条、15 条缺陷分布）保留，但**前置说明局限**：单项目样本、对照组差异不止一条规则、只覆盖已跑起来的验证层。同时剥掉了现场日期。

**registry / 维护侧**

- ADD: **Gitee 镜像可作为 registry 使用** —— `-r https://gitee.com/manta-xray/trellis-mcu-templates`，国内访问显著快于 GitHub。必须完整 HTTPS URL，**没有 `gitee:` 简写**。（原理：trellis 把未知域名当自建实例，解析成 `https://<host>/<repo>.git` 直接 clone，不调厂商 API，所以 Gitee 不兼容 GitLab API 也能用。）
- ADD: `scripts/trellis-compat.json` + `scripts/check_trellis_compat.py` —— 把本仓库对 trellis 行为的全部断言集中成唯一数据源，用真实 CLI 实测（约 3 秒、不联网；`--with-template` 会遍历 README 列出的每个镜像各装一遍）。**新增任何面向用户的、关于 trellis 行为的断言前，先在 JSON 里登记。** 流程见 `docs/trellis-compat.md`，维护步骤见 `MAINTENANCE.md` §2.6。
- FIX: `scripts/push-all.sh` 里 gitee 的 SSH 回退地址跟上仓库改名（`trellis-templates` → `trellis-mcu-templates`）。
- DOCS: 校准到 **trellis 0.6.14**（0.6.7 → 0.6.14 全部非破坏性，唯一 migration 属于 Pi Agent，与本模板无关）。README 的两条 caveat 复验仍成立：`trellis init` 只认一个 `-t`；registry 装不了 skill，`mcu-bootstrap` 仍需手工装。

## 2026-06-03

- DOCS: 大重写 README.md / README.zh-CN.md「使用方法」一节，按用户身份分两条路径，把所有首次用户痛点一次性 spell out 在文档里，避免下游照旧 README 跑完一堆 silent 降级 / silent default：
  - 删除独立的 `## Registry URL` 节，其内容并入 Path B1（registry URL 来源表：GitHub 公开 / 私有 Git 镜像 / 本地 clone 三种，配选用场景说明）。
  - **Path A — 本机一次性准备**：列出 (1) Node + npm；(2) `npm install -g trellis`；(3) AI 工具 CLI 安装命令（Codex 用 `npm install -g @openai/codex`，Claude Code 走 claude.ai/code 单独装）；(4) Codex 用户首次编辑 `~/.codex/config.toml` 加 `[features] / hooks = true`（codex < 0.129 用 `codex_hooks = true`），跨项目复用。
  - **Path B — 每个新项目走一遍**：B1 选 registry URL；B2 跑 trellis init（保留必填 `-u` callout + skill 类型限制 callout，但原"Codex hooks"独立 callout 拆掉，移到 A4 + B4）；B3 手工 copy `mcu-bootstrap/SKILL.md`（保留原 Step 1.5 命令，PowerShell + Bash + 私有镜像 / 本地路径替换说明）；**B4 新增** —— 在 codex CLI 跑 `/hooks` 批准 Trellis `UserPromptSubmit`（每项目独立，A4 做过也要再做）；B5 触发 `/mcu-bootstrap`（保留原 Step 2）；**B6 新增** —— PowerShell 验证清单（一次跑 6 条命令逐项核对 AGENTS.md marker、`.gitignore` 顺序、`doc/README.md`、`define.h` 版本宏、git remote、svn:ignore）。
  - 把今天早些 commit 里 3 条独立 callout（`-u` 必填 / skill 类型限制 / Codex hooks）的内容整合进新结构，避免下游用户在 README 里到处找。
  - 下游已 init 项目无需重跑：按新 README B6 验证清单核对一遍即可；若发现 SKILL.md 缺失或 Codex hooks 没批，照 B3 / B4 补做。

## 2026-05-29

- ADD: `scripts/push-all.sh` 升级到自动 PR 流程：
  - origin / gitee 保持直推
  - github main 分支自动建 `auto/<sha>` feature branch → `gh pr create --fill` → `gh pr checks --watch` 等 CI → `gh pr merge --admin --delete-branch` → 自动 fetch + reset + sync origin/gitee
  - gh CLI 未认证时回退到推 branch + 打印 PR URL 让用户手动 merge
  - github 非 main 分支直接 push（Rulesets 只拦 main）
  - MAINTENANCE.md §2.1 更新对应流程说明
- ADD: **GitHub 仓库正式开源**（mantaXray/trellis-templates，MIT License）：
  - 内网 IP 全历史已清（`git filter-repo` 替换 + force push 三 remote）
  - Commit 作者邮箱全历史替换为 `mantaXray@users.noreply.github.com`（PII 脱敏，未来定了正式邮箱可再替换）
  - 仓库可见性切为 public
  - Repository Rulesets 已启用：强制 PR + `validate` CI 绿才能合并 main，禁止 force push 和删除分支
  - GitHub About 加 Description + 10 个 Topics（mcu/stm32/firmware/embedded/trellis/claude-code/codex/ai-coding/iar/freertos），提高发现率
- ADD: 仓库开源准备（Phase 1）：
  - 新增 `LICENSE` (MIT)，2026 © mantaXray
  - README.md 加「外部读者」简介块，说明本仓库定位 + 默认设定可调整
  - 各处「公司 Gitea」等措辞统一改为「私有 Git 镜像」，避免假设外部读者也是公司团队
  - `scripts/validate.py` 新增 LICENSE 存在性断言
  - Phase 2（commit 历史 email 脱敏）将在下一个 commit 后用 `git filter-repo --email-callback` 处理，再 force push 三个 remote
- FIX: `docs/branch-protection-setup.md` 大幅重排：实测 GitHub 在 free personal + private 仓库下**两套机制都封了**——Rulesets 完全不可用，Branch protection rules 可创建但不强制执行（"won't be enforced... until you move to a GitHub Team or Enterprise organization account"）。文档优先级改为 **私有 Git 镜像 (主战场) > Gitee > GitHub (实质无服务端保护)**。给出 3 个对应选项：接受现状（推荐，靠 pre-push hook + 私有 Git 镜像保护）、付费、改 public。
- FIX: `docs/branch-protection-setup.md` GitHub 章节再次调整：实测 GitHub 限制 Rulesets 在 free personal + private 仓库里不可用（必须 Pro 付费或 Team Organization）。当前推荐路径改回 Branch protection rules（老版，free 可用）；Rulesets 降为"仓库 public 或账户升级后的迁移路径"。
- FIX: `docs/branch-protection-setup.md` GitHub 章节改以 **Repository Rulesets**（2023 新版）为推荐路径，旧版 Branch protection rules 降为"兼容路径"。Rulesets 颗粒度更细、跨分支可复用、bypass 控制更精细，是 GitHub 当前演进方向。
- ADD: README.md 顶部加「谁应该读这个文档？」3 行分流块，把下游用户和接手维护者分开引导。下游用户继续看「使用方法」，新维护者直接跳到 `docs/MAINTENANCE.md`。
- ADD: `docs/branch-protection-setup.md` 详细说明 GitHub / Gitee / 私有 Git 镜像三个 remote 各自怎么配 branch protection（强制 PR + CI 绿才能合并）。MAINTENANCE.md S.6 新增一行指向。
- FIX: `scripts/push-all.sh` origin 失败提示里去掉硬编码内网 IP，改为运行时从 `git remote get-url origin` 读取。仓库现在是 private 没影响；如果未来开源能避免内网信息泄漏（注意 git 历史里旧 IP 仍在，开源前需用 `git filter-repo` 清理）。
- ADD: `docs/MAINTENANCE.md` 顶部加 Supervisor 模式专节（S.1~S.6），明确"人 supervisor + AI 执行"的分工。原 §0~§10 详细 SOP 降级为 AI 自己执行时查阅的参考，人类不必逐行学。新增"spec/pitfall 内容也是 AI 写，人只口述需求 + review"的关键认知。
- ADD: `scripts/push-all.sh` 一键推送三个 remote（origin / gitee / github）。单个 remote 失败不中断，按 remote 类型给针对性修复建议（VPN / SSH / HTTP 代理）。
- ADD: `docs/MAINTENANCE.md` 维护手册（10 章 + 2 附录），覆盖日常编辑、反哺、CI、变更记录、节奏、紧急情况。
- ADD: pre-push hook 模板（见 `MAINTENANCE.md` §6.3），每次 `git push` 自动跑 `validate.py`。维护者本地安装一次。
- ADD: `docs/CHANGELOG.md` 起步（本文件）。
- BREAKING: 把 `specs/mcu-stm32-base/guides/bootstrap-checklist.md`、`external-knowledge-base.md`、`pitfall-feedback-loop.md` 移到 `docs/`，不再随 `trellis init` 发到下游项目。下游 `.trellis/spec/` 文件数从 23 降到 20。
  - 下游迁移：
    ```bash
    cd <下游项目>
    rm -f .trellis/spec/guides/bootstrap-checklist.md \
          .trellis/spec/guides/external-knowledge-base.md \
          .trellis/spec/guides/pitfall-feedback-loop.md
    git commit -am "chore(spec): drop maintainer-only docs from local spec"
    ```
  - 这些文档现在只存在于模板仓库 `docs/`，由维护者参考；AI agent 不读它们。
- ADD: AGENTS.md managed block 新增 `<!-- MCU-BOOTSTRAP:MODE <codex-only|dual-track|claude-only> -->` 标记。`mcu-bootstrap` skill Step 4 现在会询问协同模式并写入。
  - 下游已 bootstrap 的项目升级方式：手工编辑 `AGENTS.md` 的 managed block，在 `STARTED`/`DONE` 行后加一行 `<!-- MCU-BOOTSTRAP:MODE codex-only -->`（按团队实际填）；或重跑 mcu-bootstrap skill 让它补。
- ADD: `specs/mcu-stm32-base/firmware/index.md` 改为 Tier 1（必读）+ Tier 2（按变更触发）分层。默认任务时读量从 7 个文件 (~700 行) 降到 2 个文件 + index 本身 (~70 行)。
  - 下游无破坏：所有 Tier 2 文件原位不动，只是触发条件更明确。

## 2026-05-28

- ADD: `templates/` 目录存放 4 份"规范源"内容（`agents-bootstrap-block.md` / `gitignore-block.txt` / `svn-ignore.list` / `doc-readme.md`），是 SKILL.md 和 bootstrap-checklist.md 内嵌副本的标准答案。
- ADD: `scripts/validate.py` Python 版验证器（替代 `validate.ps1`），跨平台。新增字节级 drift 检测：内嵌副本必须与 `templates/` 一致。
- ADD: `.github/workflows/validate.yml` GitHub Actions CI，push/PR 自动跑 validator。
- DEL: `scripts/validate.ps1`（被 `validate.py` 替代）。下游不受影响（脚本只在模板仓库内部用）。
- DEL: `specs/mcu-stm32-base/firmware/pitfalls/` 空目录及其 `README.md`。
  - 拆分约定改为：单分类 >10 条时拆到 `firmware/pitfalls-<category>.md` 同级文件（不再用子目录）。
  - 下游迁移（如果之前从模板拿到了这个目录）：
    ```bash
    cd <下游项目>
    rm -rf .trellis/spec/firmware/pitfalls/
    git commit -am "chore(spec): drop unused pitfalls/ subdirectory"
    ```
- ADD: README 命令示例重排，Codex-only 提到第一位并标注"团队默认"，反映团队实际工具栈。
