# Front-End Pitfalls

> Usage: look up the symptom in [`pitfalls-index.md`](pitfalls-index.md) before starting. Record new
> pitfalls in the project first; promote one to the template only once it is reusable across projects.

## Structure And Shared Blocks

### PIT-PAGE-001 - Shared structure diverges between pages
- **Rule**: `<head>`, nav, and footer must be identical on every page; copy the block wholesale for a new page.
- **Triggers**: adding a page, editing nav, changing font or icon links.
- **Failure mode**: only the page in front of you gets updated, and **nobody notices until the next change**.
- **Check**: after editing, grep for a marker in the shared block and confirm the hit count equals the page count.

### PIT-PAGE-002 - Copy added in one language only
- **Rule**: any user-visible text ships in both languages.
- **Failure mode**: switching language makes the paragraph disappear or fall back to the source language.
- **Check**: switch language and read the whole page.

## Styling

### PIT-STYLE-001 - Hardcoding a value a token already covers
- **Rule**: colours, font stacks, and easing curves go through `:root` tokens.
- **Failure mode**: the token is updated, the hardcoded copy is not, and **the page ends up with two
  slightly different versions of the same colour**.
- **Check**: search for the old literal and confirm no leftovers.

### PIT-STYLE-002 - Descendant selector captures the elements JS injects later
- **Rule**: a container rule written as `.parent tag { }` matches **every** `tag` beneath it, including
  ones script inserts at runtime. Where JS wraps content into new elements, scope the container rule to
  direct children (`.parent > tag`) or reset the inherited box model on the injected unit.
- **Triggers**: adding a per-word or per-character reveal, or any `createElement` inserted into a
  container that already has styles.
- **Failure mode**: the override rule for the new unit lists only the animation properties
  (`opacity`, `transform`, `transition`), so spacing set on the container -- `padding`,
  `letter-spacing` -- silently applies to every unit as well. **The CSS reads correctly on its own;
  the layout only breaks once the script runs**, and a fixed-height container with `overflow:hidden`
  clips the evidence. Sibling elements matched by a different selector are untouched, so the result
  looks like a partial glitch rather than a systematic one.
- **Check**: for each `.parent tag { }` rule, ask whether script ever inserts that tag underneath;
  view the effect after it has run, not just the stylesheet.

### PIT-STYLE-003 - New layout utility brings its own breakpoint
- **Rule**: breakpoint values come from the set already in the stylesheet. A new layout utility joins
  an existing `@media` block, and replicates the edge treatment the neighbouring utilities apply when
  they collapse (dropping the trailing border, and so on).
- **Triggers**: adding a grid or layout helper; migrating a section from an old helper to a new one.
- **Failure mode**: a narrow band of viewport widths where the new utility and the established grids
  disagree -- one already single-column, the other still multi-column on the same page.
  **Neither of the two widths anyone actually tests falls inside the band**.
- **Check**: grep `@media(max-width:` and confirm the number of distinct values did not grow; resize
  through the full range rather than sampling desktop and phone.

## Assets And Effects

### PIT-ASSET-001 - Referencing an asset that does not exist
- **Rule**: confirm the file is present before referencing it; keep unused material in the archive directory.
- **Failure mode**: a local cache hides it, and **it shows up as a broken image on another machine**.

### PIT-FX-001 - Canvas effect throws under `file://`
- **Rule**: no `getImageData` in decorative canvases; do masking with `drawImage` plus composite operations.
- **Failure mode**: fine over a local HTTP server, **the effect collapses on double-click** -- which is
  the common way these sites get opened.

### PIT-FX-002 - One animation loop per effect
- **Rule**: share one rAF loop per page; pause off-screen with `IntersectionObserver`.
- **Failure mode**: the page looks fine and **degrades sharply on low-end devices and on battery**,
  with no single effect obviously to blame.
