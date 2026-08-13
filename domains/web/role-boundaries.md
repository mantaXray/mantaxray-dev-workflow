# Domain Boundaries (Front-End Site)

> **Domain layer.** The role table above says who writes the implementation and who writes the criteria;
> this section maps that onto concrete paths in a front-end project. Swapping domains swaps this section.

| | Criteria side (Claude) | Implementation side (Codex) |
|---|---|---|
| **May write** | `.trellis/tasks/**`, `doc/**`, `.trellis/spec/**`, `.trellis/workspace/**`; plus check scripts and gates under `tools/**` | All pages `*.html`, stylesheets, scripts, `assets/**`, and the archive directory |
| **Must not touch** | Any product file the browser loads (page, style, script, asset) | PRDs and design documents, check scripts and gates |

**Build verification in this domain**: none. A zero-build site **has no compiler as a backstop**, so the
checks in `verification.md` have to be run explicitly.

**Handoff document naming**: design baseline `doc/site-design_<scope>.md`, optimisation plan
`doc/optimisation-plan_<YYYY-MM-DD>_<scope>.md`.
