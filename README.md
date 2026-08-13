English | [中文](README.zh-CN.md)

---

# mantaxray-dev-workflow

> Trellis template registry for MCU firmware projects. Designed for
> `trellis init --template ... --registry ...`.
>
> [Trellis](https://github.com/mindfold-ai/trellis) is the upstream CLI this
> registry plugs into — it manages task phases and installs spec bundles into
> `.trellis/`. This repo ships the bundles, not the tool.
>
> Supports IAR Embedded Workbench for Arm, STM32CubeIDE+GCC, or any other
> MCU toolchain on a per-project basis; the spec only encodes the generic
> differences.
>
> The spec set has **two layers**: a silicon/toolchain layer (memory topology,
> DMA and cache, Flash granularity, IAR/CubeMX project structure) that must be
> rechecked when the part changes, and a **vendor-neutral process layer**
> (role split and cross-review, criteria independent of implementation,
> version control and commit rules, defect logging) that carries over
> unchanged. The split is mapped in
> [`domains/mcu/index.md`](domains/mcu/index.md).
> The silicon layer is validated on STM32; GD32 and other STM32-alike parts
> reuse the process layer as is, and the silicon layer **only after checking
> the reference manual per item** — alike is not identical.
>
> Sources live in `principles/`, `domains/` and `bindings/`; everything under
> `specs/` is generated from them by `scripts/compose.py`. Edit the source,
> not the artefact.

> **For external readers**: this repository is the Trellis template set
> distilled from [mantaXray](https://github.com/mantaXray)'s team MCU firmware
> practice, open-sourced under MIT for teams with similar needs. Adjust the
> example toolchain combinations (IAR/CubeIDE either way, Git+SVN dual-track,
> GitHub + Gitee mirrors) to your situation; the pitfalls knowledge
> base and AI collaboration rules are directly reusable.

> **Who should read this?**
> - You want to **use this template in a new MCU project** → see "How to use"
>   below; two commands and you're set.
> - You want to **maintain this repository** → jump to
>   [`docs/MAINTENANCE.md`](docs/MAINTENANCE.md); the "Supervisor 模式"
>   section at the top is the onboarding path.
> - You want to know **what this repo is for, what is done and what is next**
>   → [`docs/PRD.md`](docs/PRD.md), one page.

## Quick start

Copy-paste, swap the **`<...>`** bits, done. Each step is explained in full under [How to use](#how-to-use).

**Path A — once per machine** (skip anything already installed)

```bash
npm install -g @mindfoldhq/trellis @openai/codex   # Codex = team default; Claude Code installs separately
```

> Codex users also need a one-time hook setting — see Path A step 4 below.

**Path B — once per new MCU project**

```bash
cd <your-mcu-project>
trellis init -y -u <your-name> --codex -t mcu-base -r gh:mantaXray/mantaxray-dev-workflow
```

> Swap `<your-mcu-project>` and `<your-name>`. Team default is `--codex`; use
> `--claude` for Claude, or `--claude --codex` for dual-track. The
> `mcu-bootstrap` skill is optional (Path B step B3).

## How to use

> Two paths through this section. Pick yours and skip the other.
> - **First time using trellis on this machine** → run through Path A once, then continue with Path B.
> - **Already using trellis** (CLI installed, AI tool configured) → jump straight to Path B.

### Path A — One-time machine setup

Skip any item that's already done on this machine.

1. **Node.js + npm** (any active LTS version).
2. **trellis CLI** — [mindfold-ai/trellis](https://github.com/mindfold-ai/trellis),
   published as [`@mindfoldhq/trellis`](https://www.npmjs.com/package/@mindfoldhq/trellis):
   ```bash
   npm install -g @mindfoldhq/trellis
   ```
   > The unscoped `trellis` on npm is **a different project**. Installing it
   > gives you a CLI that has no `init` subcommand for this registry.
   > The scoped package provides both `trellis` and `tl` as commands.
3. **AI tool CLI** — install the ones your team actually uses:
   ```bash
   # Codex (team default; verify package name with OpenAI's current docs)
   npm install -g @openai/codex

   # Claude Code is a separate install — see https://claude.ai/code
   ```
4. **Codex hooks first-time config** (Codex users only). Edit `~/.codex/config.toml` and add:
   ```toml
   [features]
   hooks = true
   ```
   (For codex < 0.129, use the legacy `codex_hooks = true` key instead.) This persists across every future project on this machine; you do not redo it per project.

### Path B — Initialize the template in a new project

Walk through this every time you start a new MCU project.

#### B1. `cd` into the project and pick a registry URL

| Source | Registry value | When to use |
|---|---|---|
| GitHub (public) | `gh:mantaXray/mantaxray-dev-workflow` | External users / public mirror. |
| Gitee (public, China) | `https://gitee.com/manta-xray/mantaxray-dev-workflow` | Same content, much faster from mainland China. Full HTTPS URL — there is no `gitee:` shorthand. |
| Self-hosted GitLab | `https://<your-gitlab-host>/<org>/mantaxray-dev-workflow` | Internal team server. Any unknown HTTPS host is parsed as GitLab; SSH (`git@host:org/repo`) also works. |

> Gitee works because trellis resolves an unknown host to `https://<host>/<repo>.git` and clones it,
> rather than calling a provider API — Gitee is not GitLab-API-compatible. Both mirrors are exercised
> by `python scripts/check_trellis_compat.py --with-template`.

Below, `<registry-url>` is the placeholder for whichever value you picked. The actual URL is communicated through team channels rather than hard-coded in the template body, so service migrations don't break every example at once.

#### B2. Pick AI tool combination and run `trellis init`

| Mode | When to use |
|---|---|
| `--codex` | **Team default**. Codex CLI single agent drives both task and code phases |
| `--claude --codex` | Dual-track. Claude drives the task phase, Codex drives the code phase |
| `--claude` | Claude-only. The same Claude agent drives both phases |

> **Required**: every fresh `trellis init` must pass `-u <your-name>` explicitly
> so the developer identity is recorded against this project. Without it, `-y`
> silently consumes the developer-name prompt and writes a fallback derived
> from `git config` or the system user, which makes "who initialized this"
> ambiguous later. `--append` / `--overwrite` against an already-initialized
> project do not need `-u` (identity is already on disk).

> ⚠️ **Use only one template here: `-t mcu-base`.** Do **not** add a second
> `-t mcu-bootstrap` to this command — for two reasons:
>
> 1. **`trellis init` accepts only one `-t`.** If you pass two, it keeps just the
>    last one and silently ignores the first — so the base spec would never get
>    installed.
> 2. **`mcu-bootstrap` is a *skill*, not a spec**, and trellis still cannot install
>    skills from a registry — it would just be skipped. Re-verified against
>    trellis 0.6.14 by `scripts/check_trellis_compat.py --with-template`, which
>    asserts the skill is *not* installed; when that assertion starts failing,
>    B3 below can go away.
>
> So install the spec now with `-t mcu-base`. The `mcu-bootstrap` skill is
> **optional** — add it separately in **step B3** below if you want it. (Once
> trellis can install skills, B3 goes away.)

> ⚠️ **`trellis init` exits 0 even when the template is not found.** A typo in `-t`
> prints `Template "<id>" not found` on stdout and then installs the built-in
> **fullstack** spec instead — you end up with `backend/` and `frontend/` in an MCU
> project and a zero exit code. A registry that cannot be reached behaves the same
> way: an error line, exit 0, and no `.trellis/spec/` at all. **After init, look at
> `.trellis/spec/` and confirm you see `firmware/` — do not trust the exit code**,
> and do not script `trellis init` on `$?` alone.

**Two things to fill in before you run:**

| Placeholder | What to put | Example |
|---|---|---|
| `<your-name>` | your developer identity (recorded in the project) | your handle, e.g. `dev01` |
| `<registry-url>` | the value you picked in **B1** | `gh:mantaXray/mantaxray-dev-workflow` |

Pick your AI-tool mode and run:

##### PowerShell

```powershell
cd <new-mcu-project>

# Team default (Codex-only)
trellis init -y -u <your-name> --codex -t mcu-base -r <registry-url>

# Dual-track (Claude planning + Codex codegen)
trellis init -y -u <your-name> --claude --codex -t mcu-base -r <registry-url>

# Claude-only
trellis init -y -u <your-name> --claude -t mcu-base -r <registry-url>
```

##### Bash

```bash
cd <new-mcu-project>

# Team default (Codex-only)
trellis init -y -u <your-name> --codex \
  -t mcu-base \
  -r <registry-url>

# Dual-track
trellis init -y -u <your-name> --claude --codex \
  -t mcu-base \
  -r <registry-url>

# Claude-only
trellis init -y -u <your-name> --claude \
  -t mcu-base \
  -r <registry-url>
```

Layout after install:

```text
.trellis/spec/                              <- from mcu-base (type:spec), platform-neutral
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

.claude/skills/mcu-bootstrap/SKILL.md       <- copied manually in B3 (if --claude was used)
.codex/skills/mcu-bootstrap/SKILL.md        <- copied manually in B3 (if --codex was used)
.agents/skills/mcu-bootstrap/SKILL.md       <- copied manually in B3 (Codex side-effect dir)
```

#### B3. Add the `mcu-bootstrap` skill manually *(optional)*

> **Is this step required? No — it's optional.** The spec from B2 is the part that
> matters: it's the knowledge base your AI reads while working, and it's fully
> usable on its own. `mcu-bootstrap` is just a **one-time setup helper** that
> finishes project-root files `trellis init` can't write itself — it adds an
> `AGENTS.md` block (recording this project's collaboration mode / MCU series /
> toolchain), merges `.gitignore` and `svn:ignore`, creates `doc/`, injects
> version macros, and optionally binds a Git remote.
>
> - **Skip it** if you'd rather set those up by hand, or don't need them.
> - **Run it** (recommended) to get a consistent setup and so every future AI
>   agent knows this project's mode/series/toolchain instead of guessing.
>
> The skill is *run-once*: after it finishes (an `MCU-BOOTSTRAP:DONE` marker
> lands in `AGENTS.md`), day-to-day work runs off the spec and the files it
> generated — the `SKILL.md` itself isn't needed again.

This adds the `mcu-bootstrap` skill that `trellis init` couldn't install (see the note in B2). The script below downloads its `SKILL.md` and puts it into your AI tool's skills folder — `.codex/skills/`, `.claude/skills/`, or `.agents/skills/`.

Pick the version for **your** shell — PowerShell *or* Bash, not both. Either one:

- **only touches folders that already exist** in your project. For example, if you ran init with `--codex` only, it writes to `.codex/skills/` and leaves the others alone.
- **is safe to run again.** Re-running just re-downloads the same file over itself; nothing breaks or duplicates.

##### PowerShell

```powershell
# Source: GitHub raw
$src = "https://raw.githubusercontent.com/mantaXray/mantaxray-dev-workflow/main/skills/mcu-bootstrap/SKILL.md"

foreach ($base in ".codex", ".claude", ".agents") {
  if (Test-Path $base) {
    New-Item -ItemType Directory -Force "$base\skills\mcu-bootstrap" | Out-Null
    Invoke-WebRequest $src -OutFile "$base\skills\mcu-bootstrap\SKILL.md"
  }
}
```

##### Bash

```bash
src="https://raw.githubusercontent.com/mantaXray/mantaxray-dev-workflow/main/skills/mcu-bootstrap/SKILL.md"

for base in .codex .claude .agents; do
  [ -d "$base" ] || continue
  mkdir -p "$base/skills/mcu-bootstrap"
  curl -fsSL "$src" -o "$base/skills/mcu-bootstrap/SKILL.md"
done
```

For a private mirror or local clone, swap `$src` / `src` with the corresponding raw URL or local path and use `Copy-Item` / `cp` instead of `Invoke-WebRequest` / `curl`.

#### B4. Approve Codex hooks in this project (Codex users only)

Open the codex CLI in the project root and run `/hooks`. Find the Trellis `UserPromptSubmit` hook and approve it. Required for every new project **even if Path A4 is already done** — Codex asks for per-project approval. Without this, the Trellis workflow breadcrumb won't auto-inject and `/mcu-bootstrap` won't trigger automatically from your prompts.

#### B5. Trigger `mcu-bootstrap` from your AI tool

- **Claude Code**: type `/mcu-bootstrap`
- **Codex CLI**: say "use the mcu-bootstrap skill" or "run mcu-bootstrap"
- **Any AI tool**: say "run MCU project bootstrap"; the AI should pick up the local skill and invoke it

`mcu-bootstrap` will:

1. Detect the project toolchain (IAR / STM32CubeIDE+GCC / other)
2. Detect whether the project sits inside an SVN working copy
3. Ask for project code, initial version, Git remote URL, and whether `ALGO_VERSION` is needed
4. Apply automatically:
   - Append/repair the `AGENTS.md` managed block
   - Merge the project root `.gitignore`
   - Create `doc/` + `doc/README.md`
   - Write missing version macros into `User/App/System/define.h` (IAR) or `User/App/Inc/define.h` (CubeIDE)
   - Merge the SVN `svn:ignore` property (does not commit to SVN)
   - Bind or fix the Git remote (does not push)
5. Use `MCU-BOOTSTRAP:STARTED` / `MCU-BOOTSTRAP:DONE` markers so a failed run can be safely re-attempted

#### B6. Verify bootstrap landed (PowerShell)

```powershell
Select-String -Path AGENTS.md -Pattern "MCU-BOOTSTRAP:(STARTED|DONE|MODE|SERIES|TOOLCHAIN)"  # 5 markers
Get-Content .gitignore | Select-String -Pattern "trellis|^\*\.hex|Bin/\*\.hex"               # managed block + IAR order
Test-Path doc\README.md                                                                      # doc/README written
Get-ChildItem -Recurse -Filter define.h | %{ Select-String -Path $_.FullName -Pattern "VERSION" }  # version macros
git remote -v                                                                                # remote bound
svn propget svn:ignore . 2>$null                                                             # SVN ignore (if applicable)
```

If any line is empty or missing, rerun `/mcu-bootstrap` — the skill's `MCU-BOOTSTRAP:STARTED/DONE` markers make it idempotent (the second run only fills the gaps).

## Updating an existing project

Add only new files; do not overwrite project-specific spec content:

```powershell
trellis init --append -t mcu-base -r <registry-url>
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
trellis init --overwrite -t mcu-base -r <registry-url>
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
`domains/mcu/pitfalls.md` after stripping project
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
| `mcu-base` | spec | Generic MCU firmware spec suite (AI collaboration + commit rules + coding standard + pitfalls knowledge base) |
| `mcu-bootstrap` | skill | One-shot post-`trellis init` wrap-up (AGENTS / .gitignore / doc / svn:ignore / version macros / git remote) |

## Compatibility constraints

- `mcu-bootstrap` requires `mcu-base` to be installed.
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
