# Front-End Pitfalls Index

## By ID

| ID | One line |
|---|---|
| `PIT-PAGE-001` | Shared `<head>` / nav / footer diverges between pages |
| `PIT-PAGE-002` | Copy added in one language only |
| `PIT-STYLE-001` | Hardcoded a value a `:root` token already covers |
| `PIT-ASSET-001` | Referenced an asset file that does not exist |
| `PIT-FX-001` | Canvas effect uses `getImageData` and throws under `file://` |
| `PIT-FX-002` | Each effect starts its own rAF loop |
| `PIT-SYNC-*` `PIT-DOC-*` | Contract and documentation sync (principle layer, end of [`pitfalls.md`](pitfalls.md)) |

## By Symptom

| What you see | Check |
|---|---|
| One page's nav or footer differs from the others | `PIT-PAGE-001` |
| Text disappears or stays untranslated after switching language | `PIT-PAGE-002` |
| The same colour looks slightly different in two places | `PIT-STYLE-001` |
| Broken image after opening on another machine | `PIT-ASSET-001` |
| Animation missing and console errors when opening the HTML directly | `PIT-FX-001` |
| Page heats up the laptop or drops frames | `PIT-FX-002` |
