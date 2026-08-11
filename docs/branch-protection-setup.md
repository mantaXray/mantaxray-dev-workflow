# Branch Protection 配置

> 给希望"接手维护本仓库"的人保留一道审核闸门。Owner（你自己）也建议走 PR 流程，避免直接推 main 时绕过 CI。
>
> 优先级：**GitHub (origin) > Gitee**。
>
> **这个优先级在 2026-08 反过来了。** 原先内网 Gitea 是主战场、GitHub 因为
> free personal + private 而没有服务端保护；现在仓库已开源为 public，
> **Rulesets 对 public 仓库正常生效**，GitHub 成了唯一真正强制的那道闸门。
> 同时内网 Gitea 已从本仓库移除——这是个人仓库，没有理由备份到公司服务器。
>
> 注意服务端保护被绕过时，**本地 pre-push hook + 个人讨厌 force push 的习惯**仍然是有效的最后一道防线。

## 推荐的保护规则

| 规则 | 必要性 |
|---|---|
| 直接 push 到 `main` 被拦截（包括 owner） | 强烈推荐 |
| 必须经过 PR 才能合并 | 强烈推荐 |
| Validator CI 必须绿才能合并 | 强烈推荐 |
| 至少 1 个 reviewer approve 才能合并 | 推荐（仅你 owner 时可选） |
| 禁止 force push 到 `main` | 必须 |
| 禁止删除 `main` | 必须 |

---

## Gitee  —— 可选，镜像保护

1. 打开仓库 → **管理** → **分支管理**
2. 找到 `main` 分支，点击 **保护**
3. 设置：
   - ✅ **仅 Owner / Admin 可推送**
   - ✅ **不允许强推（force push）**
   - ✅ **不允许删除**
4. 如果团队加了协作者，再去「PR 设置」要求 N 个 approve

> Gitee Actions 的状态检查可能需要单独配置。本仓库 CI 主战场在 GitHub Actions，这里跳过 status check，靠人工 review 即可。

---

## GitHub (origin)  —— 唯一强制生效的闸门

仓库开源为 **public** 之后，**Repository Rulesets 正常生效**（限制只针对 free personal
account 的 *private* 仓库）。本仓库的 Rulesets 已启用，实测有效：强制 PR、`validate` CI
绿才能合并、禁止直推与删除 `main`。

1. 仓库 → **Settings** → **Rules** → **Rulesets** → **New branch ruleset**
2. **Target**: `main`（Include default branch）
3. 勾选：
   - ✅ **Restrict deletions**
   - ✅ **Block force pushes**
   - ✅ **Require a pull request before merging**
   - ✅ **Require status checks to pass** → 加 `validate`
4. **Enforcement status** 设为 **Active**（不是 Evaluate）

> **Bypass list 留空还是加自己？** 加了自己就能 `gh pr merge --admin` 自助合并
> （`scripts/push-all.sh` 的自动流程依赖这条）。单人维护时这是合理的：
> 闸门的作用是**逼你走 PR 让 CI 跑一遍**，不是防你自己。

### 历史备注

2026-06 时本仓库还是 private + free personal，那种组合下 GitHub 两套机制都不强制：

| 机制 | private + free personal | public + free |
|---|---|---|
| Branch protection rules（老版） | ⚠️ 可创建但**不强制执行** | ✅ 强制 |
| Repository Rulesets（新版） | ❌ 完全不可用 | ✅ 强制 |

当时的结论是"靠本地 pre-push hook 兜底"。**开源之后这条限制就不存在了**，
但如果你以后再建 private 个人仓库，上表仍然适用。

---

## 验证配完没

最简单的方式：

```bash
# 1. 在本地 main 上做个无意义的小改动
echo "" >> README.md
git add README.md && git commit -m "test: verify branch protection"

# 2. 试着直接推
git push origin main         # GitHub 应该被拒绝（Rulesets）
git push gitee main          # Gitee 应该被拒绝

# 3. 撤销刚才的 test commit
git reset --hard HEAD~1
```

两个都该被拒。**哪个推上去了，就是哪个的保护没生效**，回去检查规则——注意 Rulesets 的 Enforcement status 必须是 Active 而不是 Evaluate，Evaluate 只记录不拦截。

---

## 紧急绕过

如果出现真正的紧急情况（CI 跑不通且必须立刻 push），可以临时关掉 branch protection：
- Gitea: Settings → Branches → 该规则旁边 **Disable** / 删除，处理完立刻恢复
- Gitee: 类似操作
- GitHub: 它本来就不强制，不用处理

**不要养成 `--no-verify` 习惯**——本地 pre-push hook 可以跳过，但服务端 branch protection 是最后一道防线（在它真能强制的 remote 上）。
