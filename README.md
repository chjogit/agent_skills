# Agent Skills Collection (2026 Edition)

Skills for coding agents covering UI, UX, DEV, TEST, PM, 3D, 2D, EDIT, MUSIC, Security, Marketing, Data, and Motion.
18 skills in 13 categories. Fourteen ship a `scripts/` checker that turns their rules into code: run it, read the exit code, fix, rerun.

## Categories

| Category   | Skill                         | Focus                                      | Code (`scripts/`) |
|------------|-------------------------------|--------------------------------------------|-------------------|
| UI         | anti-ui-slop-pro **v2**       | Contract → plan → hero-first → gates → 4-width render → critique (≤3 rounds). Merges Taste Skill, Hallmark, refactoring-ui, Impeccable | `ui_gate.py` count checks (accent, radius scale, chrome emoji, gradients, duplicate labels, inert) + slop lint · `render.py` 1440/1024/768/390, long values, states, inert via listeners, line breaks only at sentence/comma, optical (glyph-ink) centring of buttons and badges measured from pixels. Spacing standard (`references/spacing.md`, `assets/spacing.css`): gutters, content width, section gaps, card padding/gap, button padding ratio, heading-to-body gap and input height, measured per width. Explainable colour (`references/color.md`): primitive → semantic OKLCH tokens with a reason per role, rendered WCAG contrast per state, 60/30/10 area. Bundles 50 Hallmark themes and refactoring-ui tokens |
| UX         | ux-intent-first               | User intent, flows, accessibility          | — |
| DEV        | clean-code-agent              | Maintainable, clear code                   | — |
| DEV        | explainable-architecture      | C4 zoom levels, labelled arrows (what / sync-async / on failure), ADR at every decision point | `arch_lint.py` level declared, box budget, unlabelled arrows, sync/async, failure handling, decision → ADR with problem/choice/rejected options (Mermaid + C4) |
| DEV        | safe-cleanup-of-working-files | List first, approve, reversible cleanup    | `cleanup.py` scan (SAFE/REVIEW), apply to `_to_delete/`, undo, .bak backup |
| TEST       | robust-testing                | Behavior-focused testing                   | `brittle_tests.py` no-assert, call-only, private, snapshot-only, sleep |
| TEST       | independent-verification      | Evidence before "done", A/B, self-rejection | `verify.py` run checks → verification.md, A/B regression compare |
| PM         | product-clarity               | Clear requirements and scope               | — |
| PM         | task-contract-and-progress    | Task Contract, progress.md, stop rules     | `progress.py` init, check contract, failure counter (STOP), withdrawn approaches |
| 3D         | 3d-intentional                | Purposeful 3D assets, non-destructive workflow, function-matching topology | `blend_budget.py` tris, materials, textures, transforms, orphans · `blend_topology.py` n-gons/poles on deforming meshes, non-manifold, loose, applied generators, live modifier/geo-node stack (Blender or `pip install bpy`) |
| 2D         | 2d-visual-system              | Consistent illustration & icons            | — |
| EDIT       | precise-editing               | Clarity-focused content & video editing    | `check_video.py` aspect, fps, length, LUFS, peak, silence · `check_srt.py` timing, cps, line length |
| MUSIC      | intentional-audio             | Purposeful sound design                    | `loudness.py` LUFS, true peak, LRA, spread across files |
| Security   | security-first                | Secure defaults, vulnerability prevention  | `scan_secrets.py` hardcoded keys, DB URLs, tracked .env |
| Marketing  | clear-marketing               | Honest, clear, conversion-focused copy     | `lint_copy.py` hype, fake urgency, superlatives, claims, CTA count (KO/EN) |
| Data       | kic-data-explore-clean        | KOSPI 200 data exploration, missing values, column mapping | `kic_profile.py` read-only null rates, freshness, safe SELECT (Neon) |
| Data       | explainable-modeling          | Simple baseline first, numbers for every step up in complexity, reasons with every prediction | `model_ladder.py` baseline rule/linear, reason per step, min gain, fold noise, simplest-within-gain pick · `check_explain.py` contributions add up, steps + evidence for LLM decisions |
| Motion     | kinetic-typo-engine           | Kinetic lyric video engine                 | `check_engine.py` determinism, banned features, MOTIONS append-only, npm verify |

UX, DEV/clean-code, PM/product-clarity and 2D are judgment-only principles, so they have no checker.

### Before / after, per skill
Every skill folder has its own `README.md` that compares the same request **without** and **with** the skill.
The comparison is a card that is side by side on wide screens and stacked on phones (`<picture>` picks `docs/compare-wide.png` or `docs/compare-narrow.png`), followed by the same content as text.
Every command output in it is a real run of the files in that skill's `examples/before` and `examples/after`.
After changing an example, rebuild with `python tools/before-after/build.py [skill-name ...]` (needs Playwright + Pillow; Mermaid CLI, ffmpeg and `bpy` for the architecture, audio and 3D cards).
Note: `security-first/examples/before/settings.py` holds fake secrets on purpose, so a repo-wide `scan_secrets.py` run reports them.

### How the general skills chain
`task-contract-and-progress` (start: contract, what stays fixed vs what may vary, Done when) → domain skill (build) → domain checker → `independent-verification` (run every checker with `--cmd`, A/B, report) → `safe-cleanup-of-working-files` (remove leftovers, log to progress.md).

## External skills (install from source, not bundled)
Used alongside this collection. Not copied here because of their licenses or because upstream updates matter.

| Category | Skill | Source / license | Role | Status |
|----------|-------|------------------|------|--------|
| Motion | huashu-motion | alchaincyf/huashu-motion, MIT (npm `huashu-motion@0.6.1`) | Motion + sound engine: GSAP timelines, beat map, music fit, headless render | In use (daily-animation). End signature "Made with huashu-motion" is on by default |
| Music | lumina-sfx | LuminaBench/lumina-sfx, own license (commercial use OK, **no library redistribution**) | Offline SFX: search 2,882 sounds, render, WAV export (Node 22.12+) | Installed, not used yet |
| UI | impeccable | pbakaus/impeccable, Apache-2.0 | Live commands (shape, critique, polish, bolder, quieter); its craft-floor rules are merged into anti-ui-slop-pro v2 | Optional companion |
| Motion | lemo-opuscar "Swiss Motion Graphics" | lemomo-ai/lemo-opuscar, code MIT / docs CC BY-NC | Grid, one signal color, beat-snapped cuts, clip reveals, no gradient/glow/fade | Rules ported, not installed |
| UI | Uizze (anti-ui-slop, ui-design, ui-radar) | uizze.com, commercial; Terms forbid redistribution | Real product references (800,000+ web/iOS) for comparison | Optional, install separately; **not bundled** |

Reviewed and excluded: onetake and anything2explainer (non-commercial), Remotion Skills (paid at 4+ people), gsap-skills and hyperframes (covered by huashu-motion), blender-skills (repo not identified), lucian-uxui (web gallery, unrelated to video).

Merged into anti-ui-slop-pro v2 (with attribution in its `NOTICE.md` and `licenses/`): Taste Skill (MIT), Hallmark (MIT), refactoring-ui-skill (MIT), Impeccable's craft floor (Apache-2.0), Anthropic frontend-design (Apache-2.0). Uizze is referenced only, never bundled.

## Requirements
- Python 3.9+ for every script (standard library only, except below)
- `ffmpeg` / `ffprobe` on PATH: EDIT, MUSIC
- Python `playwright` (Chromium) and `pillow`: UI `render.py`
- Blender 3.x+ or the `bpy` pip module: 3D (`blender -b file.blend -P ...` or `python script.py file.blend`)
- `PyYAML` (optional): YAML ladders in explainable-modeling (JSON needs nothing)
- `psycopg[binary]` and `DATABASE_URL`: Data
- git (optional): Security tracked-.env check, Motion MOTIONS diff

All scripts exit 0 on pass and 1 on fail, so they work as hooks or CI steps.

## Structure

```
agent-skills-repo/
├── README.md
└── skills/<category>/<skill-name>/
    ├── SKILL.md
    ├── README.md           (before / after comparison, generated)
    ├── docs/               compare-wide.png, compare-narrow.png
    ├── examples/           before/, after/, compare.json
    └── scripts/            (when the skill has a checker)

tools/before-after/         build.py (README + cards), render_blend.py (Blender preview)

skills/
├── ui/        anti-ui-slop-pro/              (ui_gate.py, render.py, references/ color·spacing·themes ×50, assets/, NOTICE.md, licenses/)
├── ux/        ux-intent-first/
├── dev/       clean-code-agent/
│              explainable-architecture/      (arch_lint.py, references/adr-template.md)
│              safe-cleanup-of-working-files/ (cleanup.py)
├── test/      robust-testing/                (brittle_tests.py)
│              independent-verification/      (verify.py)
├── pm/        product-clarity/
│              task-contract-and-progress/    (progress.py)
├── 3d/        3d-intentional/                (blend_budget.py, blend_topology.py)
├── 2d/        2d-visual-system/
├── edit/      precise-editing/               (check_video.py, check_srt.py)
├── music/     intentional-audio/             (loudness.py)
├── security/  security-first/                (scan_secrets.py)
├── marketing/ clear-marketing/               (lint_copy.py)
├── data/      kic-data-explore-clean/        (kic_profile.py)
│              explainable-modeling/          (model_ladder.py, check_explain.py)
└── motion/    kinetic-typo-engine/           (check_engine.py)
```

## Install (Claude Code)
One skill (this project):

```bash
npx skills add chjogit/agent_skills --skill anti-ui-slop-pro
```

Add `-g` to install for all projects, `--list` to see all 18 skills, or `--skill '*'` to install every skill.
The whole skill folder is copied (SKILL.md, scripts/, references, examples), so the checkers work right away.

Without Node: copy the **skill** folder (not the category folder) to `~/.claude/skills/<skill-name>/` (all projects) or `.claude/skills/<skill-name>/` (one project).
Keep `scripts/` next to `SKILL.md`; the run commands in each SKILL.md are relative to the skill folder.

## License
MIT, Copyright (c) 2026 CHJO (see `LICENSE`). Skills that include third-party material carry their own `NOTICE.md` and `licenses/` (see anti-ui-slop-pro). Keep them when you redistribute.
