# Zero-Build Static Site Conventions

## 1. No build step, no dependencies, no CDN

Plain static files: open the entry HTML and it runs, and it loads completely from a bare file server.

- Do **not** introduce a framework, bundler, runtime npm dependency, or external CDN (fonts, scripts,
  styles) without an explicit decision and a recorded reason.
- Introducing any one of them ends the "clone it and double-click" property — usually the exact
  property that made this shape the right choice in the first place.
- The test is not "is this library good". The test is **does it still work offline, from `file://`**.

## 2. Multi-page parity

When several pages share one stylesheet and one script, the shared parts must be **identical, character
for character**:

- `<head>`: icon links, font links, stylesheet order
- nav and footer structure
- the `data-*` attributes on `<body>` that drive script behaviour

**Structure diverging between pages is a defect**, even when it looks fine — it surfaces later as
"the shared block was only half updated".

> When adding a page, **copy the shared block wholesale**. Do not retype it from memory.

## 3. Publishing boundary

Shipped pages contain publicly shareable content and local assets only: no internal PRDs, design
records, task history, or unreleased commercial detail.

Task management and specs are repository state, not site content — **their appearance in a page is a leak**.

## 4. Archive directory

Design mockups, image-processing scripts, and source artwork that are **not shipped** live in a separate
archive directory, apart from the assets the pages actually reference.
**Shipped pages must never link into the archive.**

## 5. Deployment

Any static host works; no build or CI step is required. Record host-specific requirements (for example
disabling a platform's default processing) in `project-context.md`.
