# Front-End Site Spec Index

> Domain layer for **zero-build static front-end** projects. Read this before touching any page,
> style, script, or asset.
>
> Two layers, kept apart on purpose: the **process layer** (`guides/`) is domain-independent and
> applies as-is to any stack; the **stack layer** (this directory) assumes a zero-build multi-page
> static site and must be re-checked item by item if you move to a framework project.

## Tier 1 — always read

| File | Covers |
|---|---|
| [`project-context.md`](project-context.md) | This project's facts: page list, shared files, deployment, file-header values |
| [`static-site.md`](static-site.md) | The no-build boundary, multi-page parity, publishing boundary, deployment |

## Tier 2 — read when the change touches it

| What you are changing | Read first |
|---|---|
| Colour, font, spacing, easing | [`styling-and-i18n.md`](styling-and-i18n.md) §1 |
| Any text that appears on a page | [`styling-and-i18n.md`](styling-and-i18n.md) §2 (bilingual) |
| Images, icons, font files | [`assets-and-effects.md`](assets-and-effects.md) §1 |
| Decorative animation or canvas effects | [`assets-and-effects.md`](assets-and-effects.md) §2 |
| Shared `<head>`, nav, or footer | [`static-site.md`](static-site.md) §2 |
| Pre-commit self-check | [`verification.md`](verification.md) |
| Something behaves strangely | [`pitfalls-index.md`](pitfalls-index.md) |

## The one fixed habit

Before changing **any shared value** — a colour, a class name, a text key, an asset path — search first:

```bash
grep -rn "value_to_change" *.html *.css *.js
```

This single habit prevents the most common defect class in a multi-page site:
**one page updated, the others silently left behind.**
