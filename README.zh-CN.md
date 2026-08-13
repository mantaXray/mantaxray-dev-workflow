[English](README.md) | 中文

---

# mantaxray-dev-workflow

> MCU 固件项目的 Trellis 通用模板 registry。给 `trellis init --template ... --registry ...` 使用。
>
> [Trellis](https://github.com/mindfold-ai/trellis) 是上游 CLI，负责任务相位管理和把 spec
> 装进项目的 `.trellis/`。**本仓库提供的是内容，不是那个工具。**
>
> 支持按项目实际选择 IAR Embedded Workbench for Arm、STM32CubeIDE+GCC 或其他 MCU 工具链；spec 内仅保留通用差异提示。
>
> 这套 spec **分两层**：**硅 / 工具链层**（内存拓扑、DMA 与 cache、Flash 粒度、IAR/CubeMX 工程结构）
> 换芯片时必须逐条重核；**跨厂商流程层**（角色分工与交叉复核、判据独立于实现、版本控制与提交规范、
> 缺陷记录）换芯片照样成立、直接可用。分层对照见
> [`domains/mcu/index.md`](domains/mcu/index.md)。
> 硅层是在 STM32 上验证的；GD32 等同构芯片流程层原样复用，
> 硅层则**必须逐条核对手册后再借用**——同构不等于处处同构。
>
> 源文件在 `principles/`、`domains/`、`bindings/` 下；`specs/` 全部由
> `scripts/compose.py` 生成。**改源，不要改产物。**

> **外部读者**：本仓库是 [mantaXray](https://github.com/mantaXray) 团队 MCU 固件实践沉淀出来的 Trellis 模板，开源（MIT）给同类需求的团队参考。示例工具链组合（IAR/CubeIDE 任选、Git+SVN 双轨、GitHub + Gitee 双镜像）按你实际情况调整；pitfall 知识库和 AI 协同规则可以直接复用。

> **谁应该读这个文档？**
> - 你要在**新 MCU 项目里用这个模板** → 看下面「使用方法」一节，跑两步命令就能用
> - 你要**接手维护本仓库** → 跳到 [`docs/MAINTENANCE.md`](docs/MAINTENANCE.md)，顶部"Supervisor 模式"是新人入门
> - 你想知道**这仓库要解决什么、现在做到哪、下一步做什么** → 看 [`docs/PRD.md`](docs/PRD.md)，一页

## 快速开始

复制粘贴,把 **`<...>`** 部分换成你自己的,就能用。每一步的详细说明见下面[使用方法](#使用方法)。

**Path A —— 每台机器一次性**(已装的跳过)

```bash
npm install -g @mindfoldhq/trellis @openai/codex   # Codex = 团队默认;Claude Code 单独装
```

> Codex 用户还需要一次性配个 hook 开关 —— 见下面 Path A 第 4 步。

**Path B —— 每个新 MCU 项目一次**

```bash
cd <你的项目目录>
trellis init -y -u <你的名字> --codex -t mcu-base -r gh:mantaXray/mantaxray-dev-workflow
```

> 把 `<你的项目目录>`、`<你的名字>` 换掉。团队默认 `--codex`;用 Claude 换成
> `--claude`,双轨用 `--claude --codex`。`mcu-bootstrap` 技能是选装的(Path B 的 B3 步)。

## 使用方法

> 两条路径，选你那条，另一条跳过：
> - **本机首次用 trellis** → 先走 Path A 一次性准备，再到 Path B
> - **已经在用 trellis**（CLI 装过、AI 工具配过）→ 直接跳到 Path B

### Path A — 本机一次性准备（已做过的项跳过）

1. **Node.js + npm**（任何 active LTS 版本均可）
2. **trellis CLI** —— [mindfold-ai/trellis](https://github.com/mindfold-ai/trellis)，
   npm 上的包名是 [`@mindfoldhq/trellis`](https://www.npmjs.com/package/@mindfoldhq/trellis)：
   ```bash
   npm install -g @mindfoldhq/trellis
   ```
   > npm 上不带 scope 的 `trellis` 是**另一个项目**，装了它没有本 registry 要用的
   > `init` 子命令。带 scope 的包同时提供 `trellis` 和 `tl` 两个命令。
3. **AI 工具 CLI** —— 按你团队实际用的装：
   ```bash
   # Codex（团队默认；包名以 OpenAI 当前官方文档为准）
   npm install -g @openai/codex

   # Claude Code 单独安装 —— 见 https://claude.ai/code
   ```
4. **Codex hooks 首次配置**（仅 Codex 用户）。编辑 `~/.codex/config.toml`，加：
   ```toml
   [features]
   hooks = true
   ```
   （codex < 0.129 用老 key `codex_hooks = true`。）这一项**跨所有项目复用**，新项目不用重做。

### Path B — 在新项目里接入本模板（每个新项目走一遍）

#### B1. `cd` 到新项目，选一个 registry URL

| 来源 | Registry 值 | 适用 |
|---|---|---|
| GitHub（公开） | `gh:mantaXray/mantaxray-dev-workflow` | 外部用户 / 公开镜像 |
| **Gitee（公开，国内）** | `https://gitee.com/manta-xray/mantaxray-dev-workflow` | 内容相同，**国内访问快得多**。必须写完整 HTTPS URL，没有 `gitee:` 简写 |
| 自建 GitLab | `https://<你的-gitlab-主机>/<org>/mantaxray-dev-workflow` | 团队内网服务器。任何未知 HTTPS 主机都会被当成 GitLab 解析;SSH(`git@host:org/repo`)也行 |

> Gitee 能用是因为 trellis 把未知主机解析成 `https://<host>/<repo>.git` 直接 clone，而不是调厂商 API
> ——Gitee 并不兼容 GitLab API。两个镜像都由 `python scripts/check_trellis_compat.py --with-template` 实测覆盖。

下文示例里 `<registry-url>` 就是你选的那个值的占位符。实际 URL 走团队通知，不写死在模板正文，避免服务迁移后所有示例批量失效。

#### B2. 选 AI 工具组合并跑 `trellis init`

| 模式 | 适用 |
|---|---|
| `--codex` | **团队默认**。Codex CLI 单 agent 跑任务+代码两个相位 |
| `--claude --codex` | 双轨。Claude 跑任务相位，Codex 跑代码相位 |
| `--claude` | Claude-only。同一个 Claude agent 跑两个相位 |

> **必填**：每次全新 `trellis init` 都必须显式传 `-u <你的名字>`，把开发人员身份
> 写进项目。不写的话 `-y` 会静默吞掉"开发人员名字"提示，用 `git config` 或
> 系统用户名拼出一个默认值填进去，后面就分不清"是谁初始化的这个项目"。
> 对已初始化项目跑 `--append` / `--overwrite` 不需要 `-u`（身份已经在盘上）。

> ⚠️ **这里只放一个模板:`-t mcu-base`。** 不要在这条命令里再加第二个
> `-t mcu-bootstrap`——有两个原因:
>
> 1. **`trellis init` 只认一个 `-t`。** 你传两个,它只保留最后一个、悄悄忽略前一个,
>    结果你真正要的 base spec 根本装不上。
> 2. **`mcu-bootstrap` 是「技能(skill)」,不是 spec**,而 trellis 至今仍不能从 registry 装技能,
>    加了也会被跳过。这条已对 trellis 0.6.14 复验,由 `scripts/check_trellis_compat.py --with-template`
>    断言「技能未被安装」;哪天这条断言开始失败,下面 B3 就可以删了。
>
> 所以:现在先用 `-t mcu-base` 把 spec 装好。技能 `mcu-bootstrap` 是**选装的**——
> 想要的话到下面 **B3 步骤**单独补。(等 trellis 以后能装技能了,B3 就可以删掉。)

> ⚠️ **`trellis init` 找不到模板时照样返回 0。** `-t` 打错字，它只在 stdout 上打一行
> `Template "<id>" not found`，然后**装上内置的 fullstack spec**——你的 MCU 项目里会出现
> `backend/` 和 `frontend/`，而退出码是 0。registry 连不上也一样：一行错误、退出码 0、
> `.trellis/spec/` 压根没建。**init 跑完请看一眼 `.trellis/spec/` 里有没有 `firmware/`，
> 不要信退出码**，更不要拿 `$?` 去写自动化脚本。

**跑之前要你自己填的两个东西:**

| 占位符 | 填什么 | 例子 |
|---|---|---|
| `<你的名字>` | 你的开发者身份(会写进项目) | 你的代号,如 `dev01` |
| `<registry-url>` | 你在 **B1** 选的那个值 | `gh:mantaXray/mantaxray-dev-workflow` |

选你的 AI 工具模式跑:

##### PowerShell

```powershell
cd <new-mcu-project>

# 团队默认（Codex-only）
trellis init -y -u <你的名字> --codex -t mcu-base -r <registry-url>

# 双轨（Claude planning + Codex codegen）
trellis init -y -u <你的名字> --claude --codex -t mcu-base -r <registry-url>

# Claude-only
trellis init -y -u <你的名字> --claude -t mcu-base -r <registry-url>
```

##### Bash

```bash
cd <new-mcu-project>

# 团队默认（Codex-only）
trellis init -y -u <你的名字> --codex \
  -t mcu-base \
  -r <registry-url>

# 双轨
trellis init -y -u <你的名字> --claude --codex \
  -t mcu-base \
  -r <registry-url>

# Claude-only
trellis init -y -u <你的名字> --claude \
  -t mcu-base \
  -r <registry-url>
```

完成后会出现：

```text
.trellis/spec/                              <- 来自 mcu-base (type:spec)，平台无关
├── guides/
│   ├── index.md                            # guide 总入口
│   ├── claude-codex-collaboration.md       # 双轨/单轨协同规则
│   ├── firmware-data-flow-guide.md         # ISR/queue/task/parser/display/storage 边界图
│   ├── firmware-reuse-guide.md             # 搜索优先与复用规则
│   ├── task-process.md                     # PRD/research/implement/check/finish 规则
│   └── debug-symptom-index.md              # 项目 debug 症状索引写法
└── firmware/
    ├── index.md                            # firmware spec 总入口
    ├── project-context.md                  # 项目上下文填空模板
    ├── directory-structure.md              # 目录/生成代码/IAR 工程同步
    ├── verification.md                     # 按变更类型选择验证
    ├── memory-placement.md                 # 内存放置、DMA/cache、map 检查
    ├── uart-dma-protocol.md                # UART DMA 与协议边界
    ├── freertos-task-ownership.md          # task/queue/watchdog/ISR 所有权
    ├── ui-display.md                       # 可选 UI/显示快照规则
    ├── storage-persistence.md              # 可选存储/持久化/append-only 记录
    ├── command-contracts.md                # 设备 command API 合同模板
    ├── pitfalls-index.md                   # 坑点快速索引
    ├── pitfalls.md                         # MCU 通用坑点知识库（章节 >10 条时拆到 pitfalls-<category>.md 同级文件）
    ├── version-control.md
    └── coding-standard.md

.claude/skills/mcu-bootstrap/SKILL.md       <- 手工 B3 copy（装了 --claude 时）
.codex/skills/mcu-bootstrap/SKILL.md        <- 手工 B3 copy（装了 --codex 时）
.agents/skills/mcu-bootstrap/SKILL.md       <- 手工 B3 copy（Codex 副产物目录）
```

#### B3. 手工补上 `mcu-bootstrap` 技能 *(选装)*

> **这步是必须的吗?不是,选装。** 真正重要的是 B2 装的那个 spec——它是 AI 干活时
> 读的知识库,单独装就能用。`mcu-bootstrap` 只是个**一次性的初始化助手**,帮你把
> `trellis init` 自己写不了的项目根文件配好:写 `AGENTS.md` 托管块(记下本项目的
> 协同模式 / MCU 系列 / 工具链)、合并 `.gitignore` 和 `svn:ignore`、建 `doc/`、
> 注入版本宏、可选绑定 Git remote。
>
> - **可以跳过**:如果这些你打算自己手动配,或者用不上。
> - **建议跑**:省事、配置统一,而且后续每个 AI agent 都能直接知道本项目的
>   模式/系列/工具链,不用靠猜。
>
> 这个技能是**跑完即弃**的:跑完一次(`AGENTS.md` 里出现 `MCU-BOOTSTRAP:DONE` 标记)
> 之后,日常开发就只靠 spec + 它生成的那些文件了,`SKILL.md` 这个文件本身后面用不到。

这一步用来补上 B2 里说的、`trellis init` 装不了的 `mcu-bootstrap` 技能。下面的脚本会下载它的 `SKILL.md`,放进你 AI 工具的技能目录——`.codex/skills/`、`.claude/skills/` 或 `.agents/skills/`。

按**你自己**的 shell 选一段:PowerShell **或** Bash,二选一,不要两段都跑。两段脚本都做到:

- **只往项目里已经有的目录写。** 比如你 init 时只用了 `--codex`,那它只写 `.codex/skills/`,其他目录不碰。
- **可以反复跑。** 再跑一次只是把同一个文件重新下载覆盖一遍,不会出错、不会重复堆叠。

##### PowerShell

```powershell
# 源：GitHub raw
$src = "https://raw.githubusercontent.com/mantaXray/mantaxray-dev-workflow/main/skills/mcu-bootstrap/SKILL.md"

foreach ($base in ".codex", ".claude", ".agents") {
  if (Test-Path $base) {
    New-Item -ItemType Directory -Force "$base\skills\mcu-bootstrap" | Out-Null
    Invoke-WebRequest $src -OutFile "$base\skills\mcu-bootstrap\SKILL.md"
  }
}
```

##### Bash

```bash
src="https://raw.githubusercontent.com/mantaXray/mantaxray-dev-workflow/main/skills/mcu-bootstrap/SKILL.md"

for base in .codex .claude .agents; do
  [ -d "$base" ] || continue
  mkdir -p "$base/skills/mcu-bootstrap"
  curl -fsSL "$src" -o "$base/skills/mcu-bootstrap/SKILL.md"
done
```

如果走内网 Git 服务或本地 clone，把 `$src` / `src` 换成对应 raw URL 或本地路径，并用 `Copy-Item` / `cp` 替换 `Invoke-WebRequest` / `curl`。

#### B4. 在本项目批准 Codex hooks（仅 Codex 用户）

在项目根目录打开 codex CLI，跑 `/hooks`，找到 Trellis `UserPromptSubmit` hook 批准。**每个新项目都要做一次**，即使 Path A4 已经做过——Codex 按项目维度审批 hook。不批的话 Trellis workflow breadcrumb 不会自动注入，`/mcu-bootstrap` 不会被 prompt 自动触发。

#### B5. 在 AI 工具里触发 `mcu-bootstrap`

- **Claude Code**：输入 `/mcu-bootstrap`
- **Codex CLI**：说"用 mcu-bootstrap skill"或"跑一下 mcu-bootstrap"
- **任何 AI 工具**：说"执行 MCU 项目引导"，AI 检测到本地 skill 后应调用

`mcu-bootstrap` 会：

1. 检测项目工具链（IAR / STM32CubeIDE+GCC / other）
2. 检测是否在 SVN 工作副本下
3. 询问项目代号、初始版本号、Git remote URL、是否需要 `ALGO_VERSION`
4. 自动完成：
   - 追加/修复 `AGENTS.md` managed block
   - 合并项目根 `.gitignore`
   - 创建 `doc/` + `doc/README.md`
   - 在 `User/App/System/define.h`（IAR）或 `User/App/Inc/define.h`（CubeIDE）写缺失版本宏
   - 合并 SVN `svn:ignore` 属性（不提交 SVN）
   - 绑定或修正 Git remote（不 push）
5. 用 `MCU-BOOTSTRAP:STARTED` / `MCU-BOOTSTRAP:DONE` 标记支持失败后重跑修复

#### B6. 验证 bootstrap 落地了（PowerShell）

```powershell
Select-String -Path AGENTS.md -Pattern "MCU-BOOTSTRAP:(STARTED|DONE|MODE|SERIES|TOOLCHAIN)"  # 5 个 marker
Get-Content .gitignore | Select-String -Pattern "trellis|^\*\.hex|Bin/\*\.hex"               # managed block + IAR 顺序
Test-Path doc\README.md                                                                      # doc/README 已写
Get-ChildItem -Recurse -Filter define.h | %{ Select-String -Path $_.FullName -Pattern "VERSION" }  # 版本宏
git remote -v                                                                                # remote 绑定
svn propget svn:ignore . 2>$null                                                             # SVN ignore（若适用）
```

任一行空 / 缺，重跑一次 `/mcu-bootstrap`——skill 的 `MCU-BOOTSTRAP:STARTED/DONE` marker 保证幂等（第二次只补缺的）。

## 已有项目更新

只补新增文件，不覆盖已有项目特化 spec：

```powershell
trellis init --append -t mcu-base -r <registry-url>
```

这适合把新增的 `firmware/pitfalls-index.md`、`firmware/pitfalls.md`、`firmware/index.md` 等文件补进已有 `.trellis`。

如果要同步模板里已有文件的新版本，例如 `version-control.md` 或 `coding-standard.md`，不要直接全量覆盖。先 diff 模板和项目本地文件，再手动 merge，避免覆盖项目特化规则。

强制覆盖只适合确认项目本地 spec 没有特化改动的情况：

```powershell
trellis init --overwrite -t mcu-base -r <registry-url>
```

## Pitfall 知识库共享方式

每个工程可以保留自己的 pitfall 文件；模板仓库维护通用知识库。

- 项目本地 pitfall：记录现场事实、项目特化约定、具体排查过程
- 模板 pitfall：只记录跨 MCU 项目可复用的规则和检查项，默认入口保持短小
- 大量长篇内容：单章节 >10 条时拆到 `firmware/pitfalls-<category>.md` 同级文件；再大就放外部知识库或独立仓库，由索引链接
- 反哺入口：模板仓库 `docs/pitfall-feedback-loop.md`（维护者文档，不随 trellis init 发到下游项目）
- 外部知识库搭建方式：模板仓库 `docs/external-knowledge-base.md`（维护者文档）
- mcu-bootstrap 手工 fallback：模板仓库 `docs/bootstrap-checklist.md`（AI 完全不可用时人工对照执行）

反哺原则：先在项目本地记录，确认能抽象掉项目代号、寄存器编号、客户信息和一次性路径后，再合并到本仓库 `domains/mcu/pitfalls.md`。

## Trellis 任务与会话约定

- 跨 ISR / queue / task / parser / display / storage / command 的任务，先按 `.trellis/spec/guides/firmware-data-flow-guide.md` 写清数据路径
- 新增 helper、常量、驱动、parser、command API 前，先按 `.trellis/spec/guides/firmware-reuse-guide.md` 搜索现有实现
- PRD、`research/`、`implement.jsonl`、`check.jsonl`、finish 阶段规则见 `.trellis/spec/guides/task-process.md`
- 项目可在 `.trellis/config.yaml` 明确 `session_auto_commit`、`max_journal_lines`、生命周期 hooks、package scope 和 Codex `dispatch_mode`

## 当前模板清单

见 `index.json`。

| ID | 类型 | 适用场景 |
|---|---|---|
| `mcu-base` | spec | 通用 MCU 固件 spec 套件（AI 协同 + 提交规范 + 编码规范 + pitfall 知识库） |
| `mcu-bootstrap` | skill | trellis init 之后一键收尾（AGENTS / .gitignore / doc / svn:ignore / 版本宏 / git remote） |

## 兼容性约束

- `mcu-bootstrap` 依赖 `mcu-base` 已安装
- 目标平台：Windows PowerShell 优先，同时给 Bash fallback
- 工具链：按项目实际选择 IAR Embedded Workbench for Arm、STM32CubeIDE+GCC 或其他构建方式
- Bootstrap 不执行 `git push` 或 `svn commit`

## 维护规则

> 完整维护 SOP（日常编辑、反哺、CI、变更记录、节奏建议、紧急情况）见 **[`docs/MAINTENANCE.md`](docs/MAINTENANCE.md)**。下面只列最关键的硬规则。

- 模板内容不许包含项目专属命名（如具体项目名、Modbus 寄存器编号、Gitea repo URL 等），用占位符或抽象描述
- 当前 registry 地址、内网 IP、账号等环境信息只放团队通知或本地脚本，不写死到模板正文
- 模板演进时遵循同 Trellis 主仓库的版本约定，在 commit message 里明确变更点
- 新增模板或新增 spec 文件时同步更新 `index.json`、README 和 `scripts/validate.py`
- `templates/` 目录存放跨文件复用的规范内容（gitignore block、svn:ignore 列表、AGENTS.md managed block、doc/README 模板）；改动后跑一次 `python scripts/validate.py` 确保 `SKILL.md` 与 `docs/bootstrap-checklist.md` 的内嵌副本仍然一致
- `docs/` 目录存放仅供模板维护者参考的文档（bootstrap 手工 fallback、坑点反哺规则、外部知识库搭建指南），不通过 `trellis init` 发到下游项目，保持下游 `.trellis/spec/` 精简
- 运行 validator：`python scripts/validate.py`（跨平台，Python 3.10+）。CI 会自动跑一次
- 模板内容学到新 lesson 时，从下游项目反哺回来（手动 diff + 合并），不要让模板长期落后
