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
| 同一条规则在仓库内只有一处源 | ⚠️ 仓库内已消除；**跨仓库 5 个分叉文件未收敛**（见 §4.1） |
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
| 私有开发仓 + 公开发布镜像的单向拓扑 | `private` / `origin` / `gitee`，`push-all.sh` | ✅ 2026-08-11 起 |
| 私有仓库名不外泄 | `validate.py` §8b 全树扫描 | ✅ 反向验证过 |
| 公开镜像 `main` 保护（禁 force-push + 禁删分支） | GitHub Rulesets / Gitee 分支设置 | ✅ 双向反向验证过 |
| 维护者文档（维护 SOP / 变更记录 / 坑点回流 / 外部知识库 / 手工 fallback / 原则论证） | `docs/` | ✅ 不随 `trellis init` 下发 |

**最近一轮大重组**（2026-08-10）：仓库更名 `trellis-mcu-templates` → `mantaxray-dev-workflow`，
模板 id `mcu-stm32-base` → `mcu-base`，源按层重组且 `specs/` 改为生成物。
细节与下游迁移命令见 CHANGELOG 同日条目。

## 4. 下一步（按优先级）

> 优先级判据：**先断根（消除副本增殖），再扩面（加领域），最后加形式（版本号）。**
> 一次只推一项，遵循 `principles.md` P-12 的 WIP 上限。

### 4.1 P0 · 收敛跨仓库的 5 个分叉文件

同一件事（提交规范）在 4 处各写一份，且已独立演化：

| 位置 | 行数 |
|---|---|
| 某 MCU 框架仓库的 `.trellis/spec/firmware/version-control.md` | 364 |
| 本仓库 `specs/mcu-base/firmware/version-control-git.md` | 135 |
| 某前端站点仓库的 `.trellis/spec/frontend/commit-convention.md` | 102 |
| 某服务端仓库的 `.trellis/spec/` | 待核 |

> 具体仓库与路径清单在 `docs/PRD.local.md`（本地文件，`.gitignore` 已排除）。
> **本仓库开源，公开文档里不写下游私有仓库名。**

处理规则：对得上原则 → 改成"原则 + 实例化"；产品特化 → 留在公司框架层；
还没验证过的 → 退回个人层继续试。`verification.md`（417 行 vs 141 行）等 5 个同名分叉同理。

**完成判据**：每条规则在跨仓库范围内只有一个源，其余是引用或实例化。

### 4.2 P1 · 拆掉 `compose.json` 里 4 条已登记的混层 `todo`

| 文件 | 待拆内容 |
|---|---|
| `principles/verification.md` | 构建命令那节属领域层 → `domains/mcu/` |
| `bindings/trellis/role-split.md` | §1 分工原则属原则层；模型名应参数化 |
| `domains/mcu/version-control.md` | §2 分支纪律属原则层，§1/§3 属领域层 |
| `domains/mcu/pitfalls.md` | `PIT-SYNC` / `PIT-DOC` 属原则层 |

现在整文件归位、拆分挂 `todo`，是**刻意不让它变成沉默的技术债**——但拆分本身没做。
**先做 4.2 再做 4.3**：领域层拆干净之前抽第二个领域，会把混层复制过去。

### 4.3 P2 · 抽 `domains/web/` 与 `domains/service/`

素材已存在于已有的前端站点 / 服务端项目 spec 里，不用凭空造。
这是对"原则层真的通用"的第一次真实检验——`principles.md` §7 的判定法（往博客领域映射一次）
到时候要落成可安装模板，而不是停在论证里。

### 4.4 P2 · GD32 三周产出去敏后归集进知识库

公司层的准入门槛靠证据撑着；这批实践目前只有部分回流成 pitfall 条目。

### 4.5 P3 · 上 semver

团队规模上来后再做，方案已定（`MAINTENANCE.md` §7.3）：`index.json` 每个 template 加
`version`，核心文件头加 `<!-- SPEC-VERSION: x.y.z -->`，CHANGELOG 按 version 分段。
**触发条件**：出现第一个"下游问我用的是哪版"的真实场景，而不是按日历。

### 4.6 待上游解锁（不是我们能推的）

- **trellis 支持从 registry 装 skill** → 删掉 README 的 B3 步骤。
  已由 `check_trellis_compat.py` 断言"技能未被安装"覆盖：**哪天这条断言开始失败，就是该删 B3 的信号。**
- **`trellis init` 找不到模板时返回非 0** → 删掉 README 里"不要信退出码"的那段警告。

## 5. 依赖与风险

| 项 | 风险 | 缓解 |
|---|---|---|
| trellis CLI（当前 0.6.14） | 上游破坏性变更让文档静默过期 | `trellis-compat.json` 集中断言 + 实测门禁；升级流程见 `MAINTENANCE.md` §2.6 |
| `trellis init` 静默失败 | 打错 `-t` 会装上 fullstack spec 且退出码 0 | README 显式警告 + 门禁识别 fallback；**不要拿 `$?` 写自动化** |
| GitHub / Gitee 双镜像漂移 | 下游按镜像 clone 到旧内容 | `check_remote_sync.py` 断言两个镜像互相一致、且都是私有仓的祖先；接在 `push-all.sh` 之后 |
| 公开仓不再强制 PR + CI 绿 | 没跑 `validate.py` 就发布出去 | 门禁前移：`push-all.sh` 第一步 + pre-push hook + 公开仓 CI 事后校验，三处都跑 |
| 论证要引用下游私有项目 | 仓库开源，写着写着就把私有仓库名带出去了 | 泛称 + `docs/PRD.local.md` + `validate.py` §8b。**2026-08-11 之前漏过一次，已改写历史清除** |
| 改名重定向 | GitHub/Gitee 的旧名重定向暂时有效但会失效 | 下游尽快改 registry URL，**不要依赖重定向** |
| 单人维护 | 长期不动 → 模板落后于下游实践 | `MAINTENANCE.md` §10 的节奏表；每完成一个下游项目走一次回流 |
| 生成物与源漂移 | 有人直接改 `specs/` | `validate.py` 断言"提交的 == 重新合成的"，CI 强制。**改源，不要改产物。** |
