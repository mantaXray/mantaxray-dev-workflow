# Design Tokens And Bilingual Content

## 1. One stylesheet, tokens at the root

- Keep styling in a single stylesheet; define design tokens (font stacks, key colours, lines, spacing)
  in `:root`.
- Reuse them through `var(--x)`. **Never hardcode a colour or font stack a token already covers.**
- **Easing is a token too.** Entrance motion and UI micro-interaction each get one semantic curve; new
  `transition` rules use the token rather than a bespoke bezier per rule. Inconsistent curves make a
  page feel wrong in a way nobody can point at.
- Reuse a utility class before adding one — search the existing class names first.

> Hardcoding a value a token already covers looks harmless and **drifts without fail**: the token gets
> updated, the copy does not, and the copy was derived from the token in the first place.

## 2. One language visible at a time

- Bilingual content is driven by `data-*` attributes plus script; **exactly one language renders at a time**.
- Do **not** hardcode both languages into the DOM, and do **not** add a second i18n mechanism — extend
  the existing `data-*` pattern.
- Any new user-visible text ships **in both languages**. One language only is an unfinished change.

**Self-check**: switch languages and read the whole page. No paragraph should come out half-translated.
