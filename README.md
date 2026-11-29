# Agent Skills Collection (2026 Edition)

Skills for coding agents covering UI, UX, DEV, TEST, PM, 3D, 2D, EDIT, MUSIC, AUDIO, Release, Security, Marketing, Data, and Motion.
21 skills in 15 categories. Every skill ships a `scripts/` checker that turns its rules into code: run it, read the exit code, fix, rerun.

## Categories

| Category   | Skill                         | Focus                                      | Code (`scripts/`) |
|------------|-------------------------------|--------------------------------------------|-------------------|
| UI         | anti-ui-slop-pro **v2**       | Contract → plan → hero-first → gates → 4-width render → critique (≤3 rounds). Merges Taste Skill, Hallmark, refactoring-ui, Impeccable | `ui_gate.py` count checks (accent, radius scale, chrome emoji, gradients, duplicate labels, inert) + slop lint · `render.py` 1440/1024/768/390, long values, states, inert via listeners, line breaks only at sentence/comma, optical (glyph-ink) centring of buttons and badges measured from pixels. Spacing standard (`references/spacing.md`, `assets/spacing.css`): gutters, content width, section gaps, card padding/gap, button padding ratio, heading-to-body gap and input height, measured per width. Explainable colour (`references/color.md`): primitive → semantic OKLCH tokens with a reason per role, rendered WCAG contrast per state, 60/30/10 area. Bundles 50 Hallmark themes and refactoring-ui tokens |
| UI         | editorial-3d-motion-web       | Scroll-driven editorial pages: 8px grid, OKLCH role tokens with live WCAG contrast and accent auto-fix, one `--motion-scale` (1x / 0.5x / off), pure Canvas 2D 3D scenes tied to sections. Ships a working starter template | `motion_lint.py` layout-property animation, durations outside the scale, reduced motion, layout reads in the frame, canvas a11y/DPR · `motion_probe.py` frame p95, CLS, scroll response, stuck reveals, reduced-motion behaviour, pause when hidden, per-theme contrast, phone density |
| UX         | ux-intent-first               | Start from the user's job, shortest path, feedback for every action, accessible by default | `ux_flow.py` (browser) labels vs placeholder-only, submit name and wording, visible keyboard focus, Tab reaches submit, field count, status region, bundled consent, autocomplete, linked hints, 44px |
| DEV        | clean-code-agent              | Intent-revealing names, one job per function, no silent failures, behaviour-preserving refactors | `code_health.py` bare/catch-all swallowing, long functions, deep nesting, vague names, magic numbers (Python AST) · `code_health.py same` compares stdout and exit code before/after a refactor |
| DEV        | explainable-architecture      | C4 zoom levels, labelled arrows (what / sync-async / on failure), ADR at every decision point | `arch_lint.py` level declared, box budget, unlabelled arrows, sync/async, failure handling, decision → ADR with problem/choice/rejected options (Mermaid + C4) |
| DEV        | safe-cleanup-of-working-files | List first, approve, reversible cleanup    | `cleanup.py` scan (SAFE/REVIEW), apply to `_to_delete/`, undo, .bak backup |
| TEST       | robust-testing                | Behavior-focused testing                   | `brittle_tests.py` no-assert, call-only, private, snapshot-only, sleep · `flaky_runs.py` runs the suite N times, flags tests whose result changes |
| TEST       | independent-verification      | Evidence before "done", A/B, self-rejection | `verify.py` run checks → verification.md, A/B regression compare |
| PM         | product-clarity               | One metric, small scope, explicit non-goals, checkable acceptance criteria written before building | `spec_lint.py` one numeric metric, non-goals present, every acceptance item checkable, vague words, scope size, "later" items in scope |
| PM         | task-contract-and-progress    | Task Contract, progress.md, stop rules     | `progress.py` init, check contract, failure counter (STOP), withdrawn approaches |
| 3D         | 3d-intentional                | Purposeful 3D assets, non-destructive workflow, function-matching topology | `blend_budget.py` tris, materials, textures, transforms, orphans · `blend_topology.py` n-gons/poles on deforming meshes, non-manifold, loose, applied generators, live modifier/geo-node stack (Blender or `pip install bpy`) |
| 2D         | 2d-visual-system              | One visual language: grid, stroke, caps/joins, radius, colour roles | `svg_system.py` fill/outline mix, effective stroke weights (with transforms), colour count, gradients/filters/raster, caps/joins, radii, off-grid coordinates |
| EDIT       | precise-editing               | Clarity-focused content & video editing    | `check_video.py` aspect, fps, length, LUFS, peak, silence · `check_srt.py` timing, cps, line length · `check_safe_zone.py` subtitles under the shorts player UI (.ass / .srt) |
| MUSIC      | intentional-audio             | Purposeful sound design                    | `loudness.py` LUFS, true peak, LRA, spread across files · `ducking.py` dialogue-over-music gap and ducking depth from stems |
| AUDIO      | audio-plugin-dsp              | VST3 / ARA / AU / CLAP plugins and DSP: real-time-safe callbacks, smoothing, reported latency, results independent of host sample rate and block size | `rt_lint.py` allocation, locks, I/O, throw, sleep in the audio callback (two call levels), denormals, smoothing, latency reporting · `dsp_check.py` generates test signals and analyses renders: latency vs reported, silence in/out, block-size and sample-rate invariance, bypass null and latency, zipper (automation vs steady), NaN, DC, tails, subnormals |
| Release    | release-packaging             | One version everywhere, notes, clean build, checksums, signing, smoke install | `release_check.py` versions across manifests / installer / code / git tag / PE ProductVersion, changelog entry, versioned file names, SHA256SUMS, secrets / .git / dev paths / junk / LICENSE inside archives, certificate table, size growth, install-and-ask-version |
| Security   | security-first                | Secure defaults, vulnerability prevention  | `scan_secrets.py` hardcoded keys, DB URLs, tracked .env · `security_gate.py` secrets + `manage.py check --deploy` + `pip-audit` + `npm audit` |
| Marketing  | clear-marketing               | Honest, clear, conversion-focused copy     | `lint_copy.py` hype, fake urgency, superlatives, claims, CTA count (KO/EN) |
| Data       | kic-data-explore-clean        | KOSPI 200 data exploration, missing values, column mapping | `kic_profile.py` read-only null rates, freshness, safe SELECT (Neon) |
| Data       | explainable-modeling          | Simple baseline first, numbers for every step up in complexity, reasons with every prediction | `model_ladder.py` baseline rule/linear, reason per step, min gain, fold noise, simplest-within-gain pick · `check_explain.py` contributions add up, steps + evidence for LLM decisions |
| Motion     | kinetic-typo-engine           | Kinetic lyric video engine                 | `check_engine.py` determinism, banned features, MOTIONS append-only, npm verify |

### Before / after, per skill
Every skill folder has its own `README.md` that compares the same request **without** and **with** the skill.
The comparison is a card that is side by side on wide screens and stacked on phones (`<picture>` picks `docs/compare-wide.png` or `docs/compare-narrow.png`), followed by the same content as text.
Every command output in it is a real run of the files in that skill's `examples/before` and `examples/after`.
After changing an example, rebuild with `python tools/before-after/build.py [skill-name ...]` (needs Playwright + Pillow; Mermaid CLI, ffmpeg and `bpy` for the architecture, audio and 3D cards).
Note: `security-first/examples/before/settings.py` holds fake secrets on purpose, so a repo-wide `scan_secrets.py` run reports them.

### Shared SKILL.md format
Every SKILL.md states what stays fixed and what may vary (`고정할 것 / 변수로 둘 것`), has an intent-drift section that says how the deliverable is opened as the person receives it (`받는 그대로`), and a `검사` table of what each checker fails or warns on.
`python tools/skill_lint.py` checks this for all skills (exit 0 = every skill follows it).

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
tools/skill_lint.py         shared SKILL.md format check

skills/
├── ui/        anti-ui-slop-pro/              (ui_gate.py, render.py, references/ color·spacing·themes ×50, assets/, NOTICE.md, licenses/)
│              editorial-3d-motion-web/       (motion_lint.py, motion_probe.py, assets/starter/, references/)
├── ux/        ux-intent-first/               (ux_flow.py)
├── dev/       clean-code-agent/              (code_health.py)
│              explainable-architecture/      (arch_lint.py, references/adr-template.md)
│              safe-cleanup-of-working-files/ (cleanup.py)
├── test/      robust-testing/                (brittle_tests.py, flaky_runs.py)
│              independent-verification/      (verify.py)
├── pm/        product-clarity/               (spec_lint.py)
│              task-contract-and-progress/    (progress.py)
├── 3d/        3d-intentional/                (blend_budget.py, blend_topology.py)
├── 2d/        2d-visual-system/              (svg_system.py)
├── edit/      precise-editing/               (check_video.py, check_srt.py, check_safe_zone.py)
├── music/     intentional-audio/             (loudness.py, ducking.py)
├── audio/     audio-plugin-dsp/              (rt_lint.py, dsp_check.py, wavio.py)
├── release/   release-packaging/             (release_check.py)
├── security/  security-first/                (scan_secrets.py, security_gate.py)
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

Add `-g` to install for all projects, `--list` to see all 21 skills, or `--skill '*'` to install every skill.
The whole skill folder is copied (SKILL.md, scripts/, references, examples), so the checkers work right away.

Without Node: copy the **skill** folder (not the category folder) to `~/.claude/skills/<skill-name>/` (all projects) or `.claude/skills/<skill-name>/` (one project).
Keep `scripts/` next to `SKILL.md`; the run commands in each SKILL.md are relative to the skill folder.

## License
MIT, Copyright (c) 2026 CHJO (see `LICENSE`). Skills that include third-party material carry their own `NOTICE.md` and `licenses/` (see anti-ui-slop-pro). Keep them when you redistribute.
