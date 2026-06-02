# Firmware Verification

> Run the narrowest reliable check that proves the changed behavior. Do not claim completion without fresh output.

## General Rule

Use the project's normal build first when available. 项目实际使用的工具链由 bootstrap 阶段（`MCU-BOOTSTRAP:TOOLCHAIN` marker 或工程文件存在性）决定 —— 通常是 IAR Embedded Workbench 或 STM32CubeIDE+GCC。若编译器不可在 shell 中调用，用 focused host tests、parser tests、static searches、map-file checks、`git diff --check`，并明确写出 skipped-build 原因。

## Build Commands By Toolchain

### IAR Embedded Workbench

`iarbuild.exe` 通常在 IAR 安装目录 `common/bin/` 下，需先加入 PATH 或用绝对路径调用。

Windows PowerShell:

```powershell
# 在 EWARM/ 目录下
$iarbuild = "C:\Program Files\IAR Systems\Embedded Workbench 9.x\common\bin\IarBuild.exe"
& $iarbuild <项目>.ewp -build Debug    # 完整 build
& $iarbuild <项目>.ewp -make  Debug    # 增量编译
& $iarbuild <项目>.ewp -clean Debug    # 清理

# 多 configuration 一次编：
& $iarbuild <项目>.ewp -build "*"
```

Bash（Git Bash / WSL，注意路径转义）:

```bash
iarbuild='/c/Program Files/IAR Systems/Embedded Workbench 9.x/common/bin/IarBuild.exe'
"$iarbuild" <项目>.ewp -build Debug
"$iarbuild" <项目>.ewp -make  Debug
"$iarbuild" <项目>.ewp -clean Debug
```

构建产物位于 `EWARM/<config>/Exe/`；map 文件在 `EWARM/<config>/List/<项目>.map`。

### STM32CubeIDE + GCC

CubeIDE 通过自带的 `arm-none-eabi-gcc` + 项目生成的 Makefile 编译。命令行调用需把 GCC 路径加进 PATH。

Windows PowerShell:

```powershell
# CubeIDE 安装目录下的 GCC 工具链
$env:PATH = "C:\ST\STM32CubeIDE_1.x\STM32CubeIDE\plugins\com.st.stm32cube.ide.mcu.externaltools.gnu-tools-for-stm32.<ver>\tools\bin;$env:PATH"
# 在 Debug/ 目录下
make -j8 all
make clean
```

Bash:

```bash
export PATH="/c/ST/STM32CubeIDE_1.x/STM32CubeIDE/plugins/com.st.stm32cube.ide.mcu.externaltools.gnu-tools-for-stm32.<ver>/tools/bin:$PATH"
cd Debug
make -j8 all
make clean
```

构建产物位于 `Debug/<项目>.elf`、`Debug/<项目>.bin`；map 文件 `Debug/<项目>.map`。

### 命令行不可用时的退路

- focused host-side parser / protocol tests
- PowerShell / Bash 检查脚本
- `grep` / `git diff --check` 静态校验
- `.ewp` 或 `.cproject` 工程成员校验（确认新增 `.c` 已加入工程）
- 在 commit message / 任务 check 记录里**明确写出**"跳过编译验证的原因"

## Required Checks By Change Type

| Change type | Verification |
|---|---|
| Parser or protocol logic | Focused parser regression covering good, bad, boundary, and resync cases |
| UART DMA handling | Fragmented input, multiple frames in one callback, and partial-frame carry-over |
| New source files | Active IAR `.ewp` or CubeIDE `.cproject` membership check |
| CubeMX generated files | User logic remains in `USER CODE BEGIN/END`, or `.ioc` change is intentional |
| Memory/linker/buffer changes | Map-file or build-memory output review |
| FreeRTOS/ISR changes | Context, timeout, queue lifetime, and watchdog impact review |
| Storage/persistence changes | Mount or ownership boundary, failure path, and persistence smoke checks |
| Docs-only Trellis changes | `git diff --check`, `git status`, and relevant reference search |
| Git/SVN policy changes | `git status --porcelain=v1`, `git check-ignore`, and `svn status` if SVN exists |

## Markdown Sync Check

Every source-code change needs a documentation sync decision. Update Markdown in the same change set when paths, behavior, architecture, style rules, build commands, version rules, or repeatable pitfalls change.

Common targets:

- `doc/软件设计说明_*.md`
- `doc/优化方案_*.md`
- `.trellis/spec/firmware/`
- `.trellis/spec/guides/`
- project protocol documents
- source comments

## Cleanup

- Run cleanup scripts in dry-run mode first.
- Keep generated build output out of Git unless the project explicitly versions release artifacts.
- Read and write Markdown and source files as UTF-8 when Chinese text is involved.
