# Trellis 兼容性：这套模板对 trellis 行为做了哪些断言

> 维护者文档，不随 spec 发到下游项目。
>
> **数据在 [`../scripts/trellis-compat.json`](../scripts/trellis-compat.json)，不在本文。**
> 本文只讲**为什么这么做**和**升级时怎么走**。任何具体的版本号、命令名、字段名都以 JSON 为准 ——
> 两处各写一份，迟早会有一处没跟着改。

当前状态见 JSON 的 `tested_against` 字段；跑一次门禁即可确认。

---

## 1. 为什么需要这个

这套模板里散落着大量对 trellis 行为的断言：README 的 copy-paste 命令行、
spec 里出现的 `task.py` 子命令、`.trellis/` 目录结构、`task.json` 字段。
**这些断言不是我们能控制的 —— trellis 每发一版都可能让其中某条变成错的**，
而错了不会有任何提示：下游用户照着 README 敲，命令报错，我们最后一个知道。

`firmware/pitfalls.md` 的 `PIT-SYNC-003` 正是这条规矩的通用版：
**交接件里对工具行为与能力的断言，必须核对过再写。**
散在六个文件里就没法核对，集中成一份清单才可能。

所以规则是：

> **先在 `trellis-compat.json` 里登记断言，再把这条断言写进任何面向用户的文档。**

JSON 里每条都带 `used_by` —— 断言一旦破了，那就是需要修改的文件清单，不用再翻。

## 2. 门禁

```bash
python scripts/check_trellis_compat.py                 # 默认：临时目录 scaffold 一个项目来验（约 3 秒，不联网）
python scripts/check_trellis_compat.py --with-template # 加验 registry 装 spec 的行为（联网）
python scripts/check_trellis_compat.py --project DIR   # 验一个已存在的项目（只读，跳过会改动仓库的检查）
python scripts/check_trellis_compat.py --negative      # 反向测试：证明门禁真的会失败
```

退出码：`0` 通过（允许有 WARN），`1` 有断言破了，`2` 跑不起来（比如 trellis 不在 PATH）。

**判据来自 `trellis-compat.json`，不来自读 trellis 的源码。**
这是 `firmware/verification.md` 那条「判据必须独立于实现」的直接应用 ——
若门禁是照着 trellis 当前实现写的，它只能证明 trellis 自洽，证明不了模板的断言还成立。

**失败与漂移是两回事**：

- **FAIL** —— `required` 里的东西没了。模板在说假话，必须改文档。
- **WARN** —— trellis 长出了 `known` 之外的新能力，或者装的版本与 `tested_against` 不一致。
  不是错误，但值得看一眼是不是该用起来。

### 反向测试

`--negative` 会用三份样本**完整重跑本脚本**（子进程），而不是只测里面的纯函数 ——
参数解析、scaffold、CLI 调用、输出解析全都在覆盖范围内，这几步任何一步读错东西，
纯函数自检照样通过。三份样本分别是**违规 / 边界 / 合规**：
只放违规样本能证明门禁会响，但证明不了它不误报。

## 3. 升级 trellis 时的流程

```bash
npm i -g @mindfoldhq/trellis@latest
```

> **不要跟 `0.7.0-beta`。** 0.6.11 有一条 `revert: keep per-task workflow selection on beta`，
> 说明 0.7 线的接口还在动，模板跟 beta 会白改。

1. **读 migration manifest，别读 commit log。** upstream 每个版本都有一份：
   `packages/cli/src/migrations/manifests/<version>.json`，字段 `breaking` / `recommendMigrate` /
   `migrations` / `changelog` / `notes`。把 `tested_against` 到新版之间的**每一份**都过一遍 ——
   只看 `breaking`、`migrations`、`notes` 三项，`changelog` 是给用户看的。
2. **跑门禁。** 绿的话，这一轮一行文档都不用改，直接跳到第 4 步。
3. **红的话按 `used_by` 改文档**，改完再跑一次。注意 `PIT-SYNC-001`：
   主表述改了之后要回头搜被取代的旧表述，光搜新术语搜不全。
4. **更新 `tested_against`**，连同文档改动一起提交。

## 4. 已知的、门禁盖不住的部分

门禁验的是 **trellis 的行为**，验不了**模板文档是否用对了这些行为**。
下面这些只能靠人核：

- 面向用户的**叙述**是否还准确（例如 README 里"这版 trellis 装不了 skill 所以要手动装"——
  `expect_skill_installed` 能验事实，验不了那段解释文字是否还通顺）。
- spec 里描述的**工作流**是否还是 trellis 推荐的形态（`.trellis/workflow.md` 的模板会随版本变，
  `trellis workflow` 现在还能切 `native` / `tdd` / `channel-driven-subagent-dispatch`）。
- `trellis channel` 的能力面（`spawn` / `run` / `forum` 等）与 spec 里协同规则的关系。

这三条在下一次改文档时会各自落到具体条目上；在那之前，它们就是本节列出来的已知缺口 ——
**写在这里，而不是让它们默默存在。**
