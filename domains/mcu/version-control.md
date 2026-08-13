# Version Control And Submission Rules

> MCU 固件项目可使用 **Git + SVN 双轨**管理。本文件是入口，记录共享规则；Git 专属和 SVN 专属规则分别在两份可选包里。
>
> 工具链差异（IAR Embedded Workbench / STM32CubeIDE+GCC）由 bootstrap 阶段写入 AGENTS.md marker，构建命令见 [`verification.md`](verification.md)。

## 0. Package Selection

本目录有 3 份版本控制 spec：

| 文件 | 角色 | 何时安装 |
|---|---|---|
| `version-control.md`（本文件）| 入口、共享规则、分支纪律、版本号管理、触发词 | 必装 |
| [`version-control-git.md`](version-control-git.md) | Git commit 标题/正文模板、AI/Trellis 路径规则、Git 历史改写 | 项目用 Git 时装 |
| [`version-control-svn.md`](version-control-svn.md) | SVN 触发条件、log 模板、UTF-8 提交流程 | 项目用 SVN 主线时装 |

启用哪条轨道由项目实际配置决定。Git + SVN 双装时本入口的 §1 / §4 / §5 / §6 同时引用两份包。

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

