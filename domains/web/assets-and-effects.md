# Assets And Decorative Effects

## 1. Asset discipline

- Pages may only reference files that **actually exist**; confirm presence before referencing.
- Unused source variants, alternate crops, and drafts belong in the archive directory, not in the
  directory pages reference.
- **Self-host fonts**: local `@font-face` with `unicode-range` subsets. Regenerate the local files when
  changing fonts; do **not** point at a font CDN. Offline loading and privacy are each reason enough.

## 2. Decorative canvas and animation

Hard rules for the decorative layer. Breaking any one of them turns into a real failure on low-end
devices or under accessibility settings:

- `pointer-events: none` plus `aria-hidden`, and **always below the text**.
- **One** `requestAnimationFrame` loop for the whole page — not one per instance.
- Pause off-screen with `IntersectionObserver`.
- Cap device pixel ratio (2 is a reasonable cap) and throttle the frame rate.
- Under `prefers-reduced-motion`, degrade to a **static image** — not to slower motion.
- **Never use `getImageData`.** It taints the canvas under `file://` and throws, and "double-click to
  open" is the whole point of a zero-build site. Implement masking and dissolves with `drawImage` plus
  `globalCompositeOperation`.
- Hover and scan accents are CSS keyframes, covered by the global reduced-motion override.
  **Do not write JS-driven hover motion.**

> To reuse an existing effect, **mount the markup only**. Never fork the renderer: the fork will not
> follow the original's fixes.
