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
