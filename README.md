English | [中文](README.zh-CN.md)

---

# trellis-mcu-templates

> Trellis template registry for MCU firmware projects. Designed for
> `trellis init --template ... --registry ...`.
>
> Supports IAR Embedded Workbench for Arm, STM32CubeIDE+GCC, or any other
> MCU toolchain on a per-project basis; the spec only encodes the generic
> differences.

> **For external readers**: this repository is the Trellis template set
> distilled from [mantaXray](https://github.com/mantaXray)'s team MCU firmware
> practice, open-sourced under MIT for teams with similar needs. Adjust the
> example toolchain combinations (IAR/CubeIDE either way, Git+SVN dual-track,
> private Git mirror + GitHub/Gitee) to your situation; the pitfalls knowledge
> base and AI collaboration rules are directly reusable.

> **Who should read this?**
> - You want to **use this template in a new MCU project** → see "How to use"
>   below; two commands and you're set.
> - You want to **maintain this repository** → jump to
>   [`docs/MAINTENANCE.md`](docs/MAINTENANCE.md); the "Supervisor 模式"
>   section at the top is the onboarding path.

## Registry URL

Examples use `<registry-url>` as the placeholder. The actual registry URL
is communicated through team channels or script configuration, never
hard-coded in the template body — that way service migrations don't
break every example at once.

## How to use (new MCU project, two steps)

### Step 1: Run trellis init to pull both the spec and the bootstrap skill

Pick the command line that matches your AI tool combination. This
repository is designed primarily around Codex with Claude as the
secondary; the first row in the table is the team default.

| Mode | When to use |
|---|---|
| `--codex` | **Team default**. Codex CLI single agent drives both task and code phases |
| `--claude --codex` | Dual-track. Claude drives the task phase, Codex drives the code phase |
| `--claude` | Claude-only. The same Claude agent drives both phases |

#### PowerShell

```powershell
cd <new-mcu-project>

# Team default (Codex-only)
trellis init -y --codex -t mcu-stm32-base -t mcu-bootstrap -r <registry-url>

# Dual-track (Claude planning + Codex codegen)
trellis init -y --claude --codex -t mcu-stm32-base -t mcu-bootstrap -r <registry-url>

# Claude-only
trellis init -y --claude -t mcu-stm32-base -t mcu-bootstrap -r <registry-url>
```

#### Bash

```bash
cd <new-mcu-project>

# Team default (Codex-only)
trellis init -y --codex \
  -t mcu-stm32-base \
  -t mcu-bootstrap \
  -r <registry-url>

# Dual-track
trellis init -y --claude --codex \
  -t mcu-stm32-base \
  -t mcu-bootstrap \
  -r <registry-url>

# Claude-only
trellis init -y --claude \
  -t mcu-stm32-base \
  -t mcu-bootstrap \
  -r <registry-url>
```

Layout after install:

```text
.trellis/spec/                              <- from mcu-stm32-base (type:spec), platform-neutral
├── guides/
│   ├── index.md                            # guide entry point
│   ├── claude-codex-collaboration.md       # dual/single-track collaboration rules
│   ├── firmware-data-flow-guide.md         # ISR/queue/task/parser/display/storage boundary map
│   ├── firmware-reuse-guide.md             # search-first and reuse rules
│   ├── task-process.md                     # PRD/research/implement/check/finish rules
│   └── debug-symptom-index.md              # how to write the project debug symptom index
└── firmware/
    ├── index.md                            # firmware spec entry point
    ├── project-context.md                  # project context fill-in template
    ├── directory-structure.md              # directories, generated code, IAR project sync
    ├── verification.md                     # pick verification by change type
    ├── memory-placement.md                 # memory placement, DMA/cache, map review
    ├── uart-dma-protocol.md                # UART DMA and protocol boundaries
    ├── freertos-task-ownership.md          # task/queue/watchdog/ISR ownership
    ├── ui-display.md                       # optional UI/display snapshot rules
    ├── storage-persistence.md              # optional storage/persistence/append-only records
    ├── command-contracts.md                # device command API contract template
    ├── pitfalls-index.md                   # pitfall quick lookup
    ├── pitfalls.md                         # generic MCU pitfall knowledge base (split into pitfalls-<category>.md siblings when a chapter exceeds 10 entries)
    ├── version-control.md
    └── coding-standard.md

.claude/skills/mcu-bootstrap/SKILL.md       <- installed with --claude
.codex/skills/mcu-bootstrap/SKILL.md        <- installed with --codex
```

### Step 2: Trigger the mcu-bootstrap skill from your AI tool

- **Claude Code**: type `/mcu-bootstrap`
- **Codex CLI**: say "use the mcu-bootstrap skill" or "run mcu-bootstrap"
- **Any AI tool**: say "run MCU project bootstrap"; the AI should pick up
  the local skill and invoke it

`mcu-bootstrap` will:

1. Detect the project toolchain (IAR / STM32CubeIDE+GCC / other)
2. Detect whether the project sits inside an SVN working copy
3. Ask for project code, initial version, Git remote URL, and whether
   `ALGO_VERSION` is needed
4. Apply automatically:
   - Append/repair the `AGENTS.md` managed block
   - Merge the project root `.gitignore`
   - Create `doc/` + `doc/README.md`
   - Write missing version macros into `User/App/System/define.h`
     (IAR) or `User/App/Inc/define.h` (CubeIDE)
   - Merge the SVN `svn:ignore` property (does not commit to SVN)
   - Bind or fix the Git remote (does not push)
5. Use `MCU-BOOTSTRAP:STARTED` / `MCU-BOOTSTRAP:DONE` markers so a failed
   run can be safely re-attempted

## Updating an existing project

Add only new files; do not overwrite project-specific spec content:

```powershell
trellis init --append -t mcu-stm32-base -r <registry-url>
```

Good for adding new files such as `firmware/pitfalls-index.md`,
`firmware/pitfalls.md`, or `firmware/index.md` to an existing `.trellis`.

To sync newer versions of files that already exist in the template
(e.g. `version-control.md`, `coding-standard.md`), do **not** overwrite
in bulk. Diff the template against the project copy first, then merge
by hand, so project-specific rules are not lost.

Force overwrite is only appropriate when you are certain the local spec
has no project-specific edits:

```powershell
trellis init --overwrite -t mcu-stm32-base -r <registry-url>
```

## Pitfall knowledge base layout

Each project can keep its own pitfall files; the template repository
maintains the generic knowledge base.

- **Project-local pitfalls**: record site facts, project-specific
  conventions, concrete debugging traces.
- **Template pitfalls**: keep only rules and checks that are reusable
  across MCU projects; the default entry stays small.
- **Long-form content**: when a chapter exceeds 10 entries, split it
  into a `firmware/pitfalls-<category>.md` sibling file; for very large
  knowledge bases, host externally and reference from the index.
- **Feedback loop**: `docs/pitfall-feedback-loop.md` in this repo
  (maintainer doc; not published downstream via `trellis init`).
- **External knowledge base setup**: `docs/external-knowledge-base.md`
  in this repo (maintainer doc).
- **mcu-bootstrap manual fallback**: `docs/bootstrap-checklist.md`
  in this repo (use only when AI is fully unavailable).

Feedback-loop principle: record locally first, then promote a rule to
`specs/mcu-stm32-base/firmware/pitfalls.md` after stripping project
code, register numbers, customer info, and one-off paths.

## Trellis task and session conventions

- For tasks crossing ISR / queue / task / parser / display / storage /
  command, first map the data path per
  `.trellis/spec/guides/firmware-data-flow-guide.md`.
- Before adding helpers, constants, drivers, parsers, or command APIs,
  search for existing implementations per
  `.trellis/spec/guides/firmware-reuse-guide.md`.
- PRD, `research/`, `implement.jsonl`, `check.jsonl`, and finish-phase
  rules live in `.trellis/spec/guides/task-process.md`.
- Projects can pin `session_auto_commit`, `max_journal_lines`, lifecycle
  hooks, package scope, and the Codex `dispatch_mode` in
  `.trellis/config.yaml`.

## Current template list

See `index.json`.

| ID | Type | Scope |
|---|---|---|
| `mcu-stm32-base` | spec | Generic MCU firmware spec suite (AI collaboration + commit rules + coding standard + pitfalls knowledge base) |
| `mcu-bootstrap` | skill | One-shot post-`trellis init` wrap-up (AGENTS / .gitignore / doc / svn:ignore / version macros / git remote) |

## Compatibility constraints

- `mcu-bootstrap` requires `mcu-stm32-base` to be installed.
- Target platforms: Windows PowerShell first, with a Bash fallback.
- Toolchain: pick per project — IAR Embedded Workbench for Arm,
  STM32CubeIDE+GCC, or any other build system.
- Bootstrap never runs `git push` or `svn commit`.

## Maintenance rules

> The full maintenance SOP (daily edits, feedback loop, CI, change log,
> rhythm suggestions, emergencies) lives in
> **[`docs/MAINTENANCE.md`](docs/MAINTENANCE.md)**. Only the hard
> constraints are listed below.

- Template content must not contain project-specific names (project
  codes, Modbus register numbers, Gitea repo URLs, etc.); use
  placeholders or abstract descriptions.
- Current registry URLs, internal IP addresses, and account details
  belong in team announcements or local scripts, never the template
  body.
- Template evolution follows the same versioning convention as the
  main Trellis repository; spell out the change in the commit message.
- When adding a new template or new spec file, also update
  `index.json`, both README files, and `scripts/validate.py`.
- The `templates/` directory holds reusable canonical fragments
  (gitignore block, svn:ignore list, AGENTS.md managed block,
  doc/README template); after editing, run
  `python scripts/validate.py` to make sure the inline copies in
  `SKILL.md` and `docs/bootstrap-checklist.md` still match.
- The `docs/` directory holds maintainer-only documentation (bootstrap
  manual fallback, pitfall feedback loop, external knowledge base
  setup); these files are not published downstream via `trellis init`,
  keeping the downstream `.trellis/spec/` lean.
- Run the validator with `python scripts/validate.py` (cross-platform,
  Python 3.10+). CI runs this automatically.
- When new lessons land in the template, feed them back from downstream
  projects (manual diff + merge) so the template does not drift behind.
