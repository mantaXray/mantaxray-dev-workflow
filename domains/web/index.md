# 前端站点 spec 索引

> 本目录是**静态站点 / 零构建前端**的领域层。改任何页面、样式、脚本、资源之前先读本文。
>
> 两层要分清：**流程层**（`guides/` 目录，与领域无关）换技术栈直接适用；
> **技术栈层**（本目录）绑定「零构建多页静态站」这一形态，换成框架型项目要逐条重核。

## 必读（Tier 1）

| 文件 | 管什么 |
|---|---|
| [`project-context.md`](project-context.md) | 本项目的事实：页面清单、共享文件、部署方式、文件头取值 |
| [`static-site.md`](static-site.md) | 零构建边界、多页一致性、发布边界、部署 |

## 按改动触发（Tier 2）

| 你要改的东西 | 先读 |
|---|---|
| 颜色 / 字体 / 间距 / 动效曲线 | [`styling-and-i18n.md`](styling-and-i18n.md) §1 |
| 任何会出现在页面上的文案 | [`styling-and-i18n.md`](styling-and-i18n.md) §2（双语） |
| 图片 / 图标 / 字体文件 | [`assets-and-effects.md`](assets-and-effects.md) §1 |
| 装饰性动画 / canvas 效果 | [`assets-and-effects.md`](assets-and-effects.md) §2 |
| 共享的 `<head>` / 导航 / 页脚 | [`static-site.md`](static-site.md) §2 |
| 提交前的自检 | [`verification.md`](verification.md) |
| 遇到反常现象 | [`pitfalls-index.md`](pitfalls-index.md) |

## 动手前的固定动作

改**任何共享值**（颜色、类名、文案键、资源路径）之前先全文搜一遍：

```bash
grep -rn "要改的值" *.html *.css *.js
```

这一个习惯挡掉的是最常见的一类缺陷：**改了一处，另外几页没跟上。**
