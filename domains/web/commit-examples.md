# Commit Message Examples (Front-End Site)

> **Domain appendix.** The rules above are language- and domain-independent; these are what they look
> like in a zero-build static site.

## Graded Entries: Symptom, Root Cause, Fix, Measured Evidence

```text
**[blocker] Decorative canvas renders nothing under file://.** Console reports SecurityError:
getImageData taints the canvas, and opening the HTML directly is this site's established usage.
Root cause: the mask was written as "reading pixels is the most direct way", without accounting
for the canvas being treated as cross-origin under the local file protocol.
After reimplementing the same mask with drawImage + globalCompositeOperation, measured:
identical result under file:// and http://, no console errors.
```

**Write the root cause down to why it was written that way in the first place** -- here that is not
"picked the wrong API", it is "assumed the page would always be served over HTTP".

## Verification As Deltas

```text
shared <head> compared across all 7 pages, identical; no mixed-language output after switching;
verified from both file:// and a static server
```

## The "Confirmed Correct" Section

```text
Confirmed correct during review: nav and footer structure identical across pages, new copy present
in both languages, all 3 newly referenced assets exist, animation degrades to static under reduced-motion.
```

## Naming Scopes

Besides artefact names such as `review`, `task`, `spec`, and `framework`, front-end projects commonly use
`page` (page structure), `style` (styles and tokens), `i18n` (bilingual), `assets`, and `fx` (decorative effects).
