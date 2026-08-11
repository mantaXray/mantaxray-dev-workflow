# Branch Protection 配置

> **2026-08-11 拓扑变更后重写。** 现在有三个远端，角色不同，保护规则也不同：
>
> | 远端 | 角色 | 保护目标 |
> |---|---|---|
> | `private`（GitHub 私有） | **开发主仓库**，所有分支 | 几乎不设——这是干活的地方，挡自己没意义 |
> | `origin`（GitHub 公开） | **发布镜像**，只收 `main` | 防意外：禁 force-push、禁删分支 |
> | `gitee`（Gitee 公开） | 发布镜像，国内 registry 入口 | 同上 |
>
> **不再强制 PR + CI 绿。** 原因：公开仓已经不是干活的地方，内容单向从私有仓推过去；
> 在一个只收发布结果的镜像上强制 PR，等于给自己加一圈没有审核者的仪式。
> 真正的门禁前移到了推送之前——`scripts/validate.py`（`push-all.sh` 第一步、pre-push
> hook、以及公开仓 CI 的事后校验三处都跑）。
>
> 服务端保护被绕过时，**本地 pre-push hook** 仍然是最后一道防线。

## 公开镜像（origin / gitee）要什么

| 规则 | 必要性 | 为什么 |
|---|---|---|
| 禁止 force push 到 `main` | **必须** | 下游按 registry URL clone，历史被改写会让他们的本地状态错乱 |
| 禁止删除 `main` | **必须** | 手滑代价太大，且没有任何正当场景 |
| 强制 PR / CI 绿 | 不要 | 发布是单向推送，PR 只会挡住发布本身 |

> **例外：真要改写公开历史时**（比如 2026-08-11 那次去敏），必须先去
> Settings → Rules 把规则临时停用，改完立刻恢复。这道摩擦是故意的——
> 改写公开历史应该是个需要动手关闸的动作，不是顺手就能干成的事。

### GitHub (origin)

Rulesets 对 public 仓库正常生效（限制只针对 free personal account 的 *private* 仓库）。

1. 仓库 → **Settings** → **Rules** → **Rulesets** → **New branch ruleset**
2. **Target**: Include default branch
3. 只勾这两条：
   - ✅ **Restrict deletions**
   - ✅ **Block force pushes**
4. **Enforcement status** 设为 **Active**（不是 Evaluate——Evaluate 只记录不拦截）
5. **Bypass list 留空。** 加了自己就等于没有这道规则。

用 API 一次配好（和网页操作等价）：

```bash
gh api -X POST repos/<owner>/<repo>/rulesets --input - <<'EOF'
{
  "name": "main protection (mirror)",
  "target": "branch",
  "enforcement": "active",
  "conditions": { "ref_name": { "include": ["~DEFAULT_BRANCH"], "exclude": [] } },
  "rules": [ { "type": "deletion" }, { "type": "non_fast_forward" } ],
  "bypass_actors": []
}
EOF
```

### Gitee

1. 仓库 → **管理** → **分支设置**
2. `main` 分支设为**保护分支**：
   - ✅ 仅 Owner / Admin 可推送
   - ✅ 不允许强推（force push）
   - ✅ 不允许删除

> Gitee Actions 的状态检查这里不配。CI 主战场在 GitHub Actions。

## 私有主仓库（private）要什么

**建议什么都不设。** 这是日常干活的仓库，`main` 直推、分支随便建删、需要时 force-push
整理历史，都是正常操作。给它加闸门只会让你养成 `--no-verify` 的习惯，那才是真的危险。

内容安全靠的是别处：pre-push hook 跑 `validate.py`，其中 §8b 会全树扫描已登记的私有
仓库名——**在推向公开镜像之前就拦住**，而不是指望某条分支规则。

## 验证配完没

```bash
# 1. 普通推送应该通（发布路径不能被自己挡住）
git push origin main
git push gitee main

# 2. 回退式 force push 应该被拒
git push --force origin main~1:main
git push --force gitee main~1:main
```

第 1 步不通 = 规则配错了，发布会被自己挡住；第 2 步通了 = 保护没生效。
本仓库 GitHub 侧实测输出：

```
! [remote rejected] main~1 -> main (push declined due to repository rule violations)
```

## 紧急绕过

- **GitHub**：Settings → Rules → Rulesets → 该 ruleset → Enforcement 改成 **Disabled**，
  处理完立刻改回 Active
- **Gitee**：管理 → 分支设置 → 取消保护，处理完恢复

**不要养成 `--no-verify` 习惯**——本地 pre-push hook 是内容门禁（`validate.py` 在里面跑），
跳过它就等于跳过了唯一一道会检查"有没有把私有仓库名带出去"的检查。

## 历史备注

2026-06 时本仓库还是 private + free personal，那种组合下 GitHub 两套机制都不强制：

| 机制 | private + free personal | public + free |
|---|---|---|
| Branch protection rules（老版） | ⚠️ 可创建但**不强制执行** | ✅ 强制 |
| Repository Rulesets（新版） | ❌ 完全不可用 | ✅ 强制 |

当时的结论是"靠本地 pre-push hook 兜底"。开源之后这条限制不存在了，
但**新建的 `private` 仓库正好落回这一格**——所以上面说"私有仓不设保护"不只是选择，
在 free personal + private 下本来也强制不了。再建私有个人仓库时记得这张表。
