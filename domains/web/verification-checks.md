# Front-End Verification Checks

> **Domain continuation.** The principle layer above states that judgment criteria must be independent
> of the implementation and that a gate must be shown to fail; this half is what those principles mean
> for a zero-build static site. **Swapping domains swaps this half; the principle layer stays.**

## How To Run Checks

A zero-build project has no compiler acting as a free gate. That is both the convenience and the risk:
a broken page will not stop your commit, it will show up when someone opens it. So the checks below
have to be performed explicitly.

```bash
# Does the page still open directly over file:// -- the premise of a zero-build site?
# After changing a shared value, search for leftovers:
grep -rn "changed_value" *.html *.css *.js
```

## Required Checks By Change Type

| Change type | Verification |
|---|---|
| Shared `<head>` / nav / footer | Compare structure across every page; missing one page means the change is unfinished |
| New or edited copy | Both languages present; switch language and read the page for mixed output |
| Colour / font / spacing | Uses a `:root` token, not a literal; search for leftovers of the old value |
| New asset reference | File exists, relative path correct, loads under `file://` too |
| Decorative animation | Pauses off-screen, single rAF loop, static under reduced-motion, no throw under `file://` |
| New page | Shared block copied wholesale rather than retyped; `data-*` metadata complete |
| Deployment config | Verified from both a bare static server and `file://` |

## Fallbacks When Tooling Is Unavailable

- Open each page in a browser and check the affected items by eye.
- Use `grep` to confirm a shared value was replaced everywhere.
- State in the commit message or task record **which check was skipped and why**.
