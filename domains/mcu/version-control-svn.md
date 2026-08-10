# SVN Commit Package

> 可选包。项目用 SVN 主线时装；纯 Git 项目可不装。
>
> 入口、双轨范围、版本号管理、触发词在 [`version-control.md`](version-control.md)。
> 编译验证命令（IAR / CubeIDE）见 [`verification.md`](verification.md)。

## 1. 触发条件

**只在用户明确说出 "提交 SVN" / "上传 SVN" / "SVN 提交"** 才动 SVN。SVN 提交通常是团队或项目主线记录，submitted 后不易编辑，因此不可隐式触发。

## 2. 提交前必做事项

1. **比较 SVN 基线 vs 本地基线**（Git 和 SVN 可能有意不同步，SVN 落后多个版本是常态）：

   Windows PowerShell:

   ```powershell
   # SVN 端基线
   svn cat -r HEAD User/App/System/define.h | Select-String -Pattern "SOFTWARE_VERSION|VERSION_DATE"

   # 本地基线
   Select-String -Path User/App/System/define.h -Pattern "SOFTWARE_VERSION|VERSION_DATE"

   # Git 端基线（如果有 git tag 对应每个 SVN release）
   git log --oneline --reverse <svn-baseline>..HEAD
   git diff --name-status <svn-baseline>..HEAD
   ```

   Bash:

   ```bash
   # SVN 端基线
   svn cat -r HEAD User/App/System/define.h | grep -E "SOFTWARE_VERSION|VERSION_DATE"

   # 本地基线
   grep -E "SOFTWARE_VERSION|VERSION_DATE" User/App/System/define.h

   # Git 端基线（如果有 git tag 对应每个 SVN release）
   git log --oneline --reverse <svn-baseline>..HEAD
   git diff --name-status <svn-baseline>..HEAD
   ```

2. **SVN log 要写完整版本跨度**（不是只写最近一次 commit）：
   - 若 SVN 落后到 v1.00.13，本地已到 v1.00.18，SVN log 必须涵盖 `v1.00.13 → v1.00.18` 全部行为变更
   - 中间各小版本的关键变更要逐条列出

3. **检查 svn:add 是否齐全**：

   ```bash
   svn status   # 关注 ? 标记的新源文件
   ```

   新增的 `.c` `.h` `.ewp` `.icf` 等源文件 / 工程文件需要 `svn add` 后再 commit。**不要**`svn add` AI/Trellis 路径。

4. **IAR `.ewp` 同步**：新增的 `.c` 或 include 路径需要在 `EWARM/<项目>.ewp` 里也加上，**SVN 提交时确保 `.ewp` 一起带**。

## 3. SVN log 模板（**中文 + 版本前缀**，不含英文）

```text
版本：<项目代号>:v1.00.18_{{TODAY_YYYYMMDD}}
简述：xxx 功能完成 / xxx 问题修复
1. 增加 xxx 模块
2. 修复 xxx bug
3. 优化 xxx 性能
```

- **不要**包含 `Verification`、`English`、`Summary`、`Key Changes` 等 Git 专用字段
- `版本：` 行必须含产品名前缀（`<项目代号>` 替换成本项目 SVN 标识），格式严格为 `<项目代号>:vX.YY.ZZ_YYYYMMDD`
- `简述：` 一句话整体描述
- 编号变更项使用阿拉伯数字 + 中文

## 4. 提交执行流程（**强制**）

1. **写完 SVN log 后，先把完整内容打印给用户，等待显式确认**
2. 用 UTF-8 no-BOM 临时文件保存 log：

   Windows PowerShell:

   ```powershell
   $logPath = Join-Path $env:TEMP "svn_log.txt"
   Set-Content -LiteralPath $logPath -Value $svnLogText -Encoding utf8NoBOM
   svn commit <paths> --file $logPath --encoding UTF-8
   ```

   Bash:

   ```bash
   # 例：写到 /tmp/svn_log.txt（UTF-8 no-BOM）
   svn commit <paths> --file /tmp/svn_log.txt --encoding UTF-8
   ```
3. **不要**用 `svn commit -m "..."` 命令行直接传中文（容易乱码）
4. commit 后立即验证 log 不乱码：

   Windows PowerShell:

   ```powershell
   svn log -r <REV> --xml | Select-String -Pattern "<msg>" -Context 0,20
   ```

   Bash:

   ```bash
   svn log -r <REV> --xml | grep -A 20 "<msg>"
   ```
5. 显式列出要提交的路径（**避免目录级 commit**），防止误传 docs、tmp、生成产物、AI/Trellis 路径

## 5. SVN 不应包含的路径

`.agents/` `.claude/` `.codex/` `.trellis/` `AGENTS.md` `.gitignore` `.git/` `doc/` `ref_doc/` / `ref_docs/` `EWARM/*/Obj/` `EWARM/*/Exe/` `EWARM/*/List/` `EWARM/*/BrowseInfo/` `Debug/` `Release/` `tmp/` `*.swp` `Thumbs.db` —— 这些都应在 `svn:ignore` 属性里。

例外：用户明确要求提交某 AI 配置时（如更新 Trellis spec 后需要同步给同事 SVN 副本），可以临时 `svn add` 该路径 + 显式提交 + commit 消息里说明。

## 6. 历史改写

SVN 端**无法**改写已 commit 的历史。错误 commit 只能通过新 commit 撤销 + 在 commit log 中说明，例如：

```text
版本：<项目代号>:v1.00.19_20260603
简述：撤销 r1234 误提交的 doc/ 目录
1. 删除 doc/ 内意外提交的文件
2. 提醒同事 svn:ignore 已更新到根目录
```
