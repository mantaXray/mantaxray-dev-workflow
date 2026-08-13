# 分支纪律在 trellis 上的落点

> **绑定层。** 上一节的分支纪律与工具无关；这一节是它在 trellis 任务管理里的具体字段与命令。
> 换 harness 时替换的是这一节。

**分支信息记在 `task.json` 里，不要只存在脑子里**

Trellis 的 `task.json` 有 `branch`（本任务的工作分支）和 `base_branch`（PR 目标分支）两个字段，用对应命令写入：

```bash
python ./.trellis/scripts/task.py set-branch      <task-dir> feat/<task-slug>
python ./.trellis/scripts/task.py set-base-branch <task-dir> main
```

两个字段含义**不要搞反**：`branch` 是"我在哪条分支上干"，`base_branch` 是"合回哪里"。

任务拆分用 `task.py create --parent <parent-task-dir>`（或 `task.py add-subtask`）挂到父任务下，
这样"为什么拆成这几块"留在仓库里。

**两个易踩的坑**

1. **`base_branch` 是建任务时自动盖上去的，而且可能盖错。**
   `task.py create` 会去解析仓库的**默认分支**来填 `base_branch`；**解析不到 remote 时，它回退成当前检出的分支**，
   只打一行 warning 就继续。而 Git/SVN 双轨项目的 git 侧**经常没有配 remote**（见 §1），
   于是「在特性分支上建下一个任务」会把那条特性分支自己盖成 PR 目标。
   **对策**：建任务时站在 `main` 上；或建完立刻 `set-base-branch <task-dir> main` 显式覆盖；
   或建任务时直接传 `--base-branch main`。收尾前核一眼 `task.json` 的这两个字段。

2. **部分任务管理命令（如归档）会自动提交。** 停在 `main` 上跑就会直接写主干、绕过 PR 流程。
   它不报错也不问你，而归档是收尾动作，人在心理上已经"这件事结束了"，恰恰最容易忘记自己站在哪个分支。
   **凡是会自动提交的命令，跑之前先看一眼 `git branch --show-current`。**
   （是否自动提交由 `.trellis/config.yaml` 的 `session_auto_commit` 控制；
   想彻底关掉这个行为就设成 `false`，届时文件仍会写盘，只是不碰 git。）
