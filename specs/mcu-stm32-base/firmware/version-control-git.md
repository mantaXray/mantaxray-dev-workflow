# Git Commit Package

> 可选包。项目用 Git 时装；纯 SVN 项目可不装。
>
> 入口、双轨范围、版本号管理、触发词在 [`version-control.md`](version-control.md)。
> 编译验证命令（IAR / CubeIDE）见 [`verification.md`](verification.md)。

## 1. 标题格式 (Conventional Commits)

```text
<type>(<scope>): <短描述> [vX.YY.ZZ]

例：
feat: add app tasks and thin host protocol v1.00.02
fix(uart): handle fragmented DMA frames v1.00.07
chore: gitignore Office lock files
docs: update design baseline doc
refactor: extract distance helper （行为不变）
```

`type` 取值：`feat` `fix` `refactor` `chore` `docs` `test` `perf` `build` `style`

`scope` 可选，按模块：`uart` `dma` `i2c` `ui` `storage` `bsp` `bootloader` `flash` `trellis` `doc`

## 2. 正文模板（双语结构化）

```text
版本号：v1.00.02

摘要
- <中文摘要 1>
- <中文摘要 2>

关键变更
- <中文关键变更 1>
- <中文关键变更 2>

验证
- iarbuild <项目>.ewp -build Debug：PASS / 编译输出无新增 warning
- <其他验证项>：<PASS / 阻塞说明>

English

Version: v1.00.02

Summary
- <English summary 1>
- <English summary 2>

Verification
- iarbuild <project>.ewp -build Debug: PASS
- <other check>: <PASS / blocked note>
```

### 2.1 注意事项

- 每个段落都不能省略 —— 若该段无内容，写"无运行时变更"或"N/A"，**不能直接缺段**
- `版本号：` 必须与代码中的版本宏完全一致；纯文档/Trellis/重构则写 `未变更` / `unchanged` 并说明原因
- 不要把模板替换为单行 `Verification:` `Version:` 这种简化版
- commit 前自检：暂存的 commit 消息要满足上述完整模板
- 验证段使用的命令以 [`verification.md`](verification.md) 为准（按项目实际工具链选 `iarbuild` 或 `make`）

## 3. AI / Trellis 路径上 Git 的允许情况

`.agents/` `.claude/` `.codex/` `.trellis/` `AGENTS.md` `doc/` 都属于 Git 跟踪范围，正常 commit 即可。

## 4. 历史改写

- Git 改写历史（`filter-branch` / `filter-repo`）和 force push 是**高风险操作**，必须在用户明确要求且确认远端无协作者时才做
- 推荐用 `git-filter-repo` 替代已 deprecated 的 `filter-branch`：

  ```bash
  pip install git-filter-repo
  git filter-repo --path <要清的路径> --invert-paths
  git push --force-with-lease origin main
  ```
- 历史改写后必须通知所有同事重新 clone 或 rebase；不要单方面 force push 到共享分支
