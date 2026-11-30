# Agent Skills Collection

[![skills on](https://img.shields.io/endpoint?url=https%3A%2F%2Fraw.githubusercontent.com%2Fchjogit%2Fagent_skills%2Fbadges%2Fall.json)](https://github.com/chjogit/agent_skills/actions/workflows/skills.yml)
[![CI](https://github.com/chjogit/agent_skills/actions/workflows/skills.yml/badge.svg?branch=main)](https://github.com/chjogit/agent_skills/actions/workflows/skills.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue)](LICENSE)

Skills for coding agents, each with a checker that turns its rules into code: run it, read the exit code, fix, rerun.
30 skills in 17 categories, plus a router and an MCP server so an agent can pick the right skill without reading every SKILL.md.

**Live status.** Each badge below is the result of actually running that skill's example "after" commands in CI (`tools/status.py`), refreshed on every push to `main` and once a day.
`on` = every command exited 0, `off` = something broke, `n/a` = the runner lacked a tool. Tap a badge for the run.

## Skills

- [![status](https://img.shields.io/endpoint?url=https%3A%2F%2Fraw.githubusercontent.com%2Fchjogit%2Fagent_skills%2Fbadges%2Fanti-ui-slop-pro.json)](https://github.com/chjogit/agent_skills/actions/workflows/skills.yml) **[anti-ui-slop-pro](skills/ui/anti-ui-slop-pro)** <sub>UI</sub><br>Landing and app screens: contract, plan, hero first, gates, 4-width render, critique
- [![status](https://img.shields.io/endpoint?url=https%3A%2F%2Fraw.githubusercontent.com%2Fchjogit%2Fagent_skills%2Fbadges%2Feditorial-3d-motion-web.json)](https://github.com/chjogit/agent_skills/actions/workflows/skills.yml) **[editorial-3d-motion-web](skills/ui/editorial-3d-motion-web)** <sub>UI</sub><br>Scroll-driven editorial pages: 8px grid, OKLCH role tokens, one motion scale, Canvas 2D scenes
- [![status](https://img.shields.io/endpoint?url=https%3A%2F%2Fraw.githubusercontent.com%2Fchjogit%2Fagent_skills%2Fbadges%2Fux-intent-first.json)](https://github.com/chjogit/agent_skills/actions/workflows/skills.yml) **[ux-intent-first](skills/ux/ux-intent-first)** <sub>UX</sub><br>Start from the user's job, shortest path, feedback for every action, accessible by default
- [![status](https://img.shields.io/endpoint?url=https%3A%2F%2Fraw.githubusercontent.com%2Fchjogit%2Fagent_skills%2Fbadges%2Fclean-code-agent.json)](https://github.com/chjogit/agent_skills/actions/workflows/skills.yml) **[clean-code-agent](skills/dev/clean-code-agent)** <sub>DEV</sub><br>Intent-revealing names, one job per function, no silent failures, behaviour-preserving refactors
- [![status](https://img.shields.io/endpoint?url=https%3A%2F%2Fraw.githubusercontent.com%2Fchjogit%2Fagent_skills%2Fbadges%2Fjs-workers-health.json)](https://github.com/chjogit/agent_skills/actions/workflows/skills.yml) **[js-workers-health](skills/dev/js-workers-health)** <sub>DEV</sub><br>JS/TS code health plus Cloudflare Workers runtime rules: waitUntil, no request state in module scope, env not process.env, wrangler config
- [![status](https://img.shields.io/endpoint?url=https%3A%2F%2Fraw.githubusercontent.com%2Fchjogit%2Fagent_skills%2Fbadges%2Fexplainable-architecture.json)](https://github.com/chjogit/agent_skills/actions/workflows/skills.yml) **[explainable-architecture](skills/dev/explainable-architecture)** <sub>DEV</sub><br>C4 zoom levels, labelled arrows (what / sync-async / on failure), ADR at every decision point
- [![status](https://img.shields.io/endpoint?url=https%3A%2F%2Fraw.githubusercontent.com%2Fchjogit%2Fagent_skills%2Fbadges%2Fsafe-cleanup-of-working-files.json)](https://github.com/chjogit/agent_skills/actions/workflows/skills.yml) **[safe-cleanup-of-working-files](skills/dev/safe-cleanup-of-working-files)** <sub>DEV</sub><br>List first, approve, reversible cleanup
- [![status](https://img.shields.io/endpoint?url=https%3A%2F%2Fraw.githubusercontent.com%2Fchjogit%2Fagent_skills%2Fbadges%2Flean-context.json)](https://github.com/chjogit/agent_skills/actions/workflows/skills.yml) **[lean-context](skills/dev/lean-context)** <sub>DEV</sub><br>Spend tokens on signal: trim long logs to errors, one line per warning type, and the summary
- [![status](https://img.shields.io/endpoint?url=https%3A%2F%2Fraw.githubusercontent.com%2Fchjogit%2Fagent_skills%2Fbadges%2Fdomain-language.json)](https://github.com/chjogit/agent_skills/actions/workflows/skills.yml) **[domain-language](skills/dev/domain-language)** <sub>DEV</sub><br>One glossary, one word per idea: avoided synonyms in code and docs fail the check
- [![status](https://img.shields.io/endpoint?url=https%3A%2F%2Fraw.githubusercontent.com%2Fchjogit%2Fagent_skills%2Fbadges%2Fmcp-server-check.json)](https://github.com/chjogit/agent_skills/actions/workflows/skills.yml) **[mcp-server-check](skills/dev/mcp-server-check)** <sub>DEV</sub><br>MCP servers that clients can use: clean stdout, valid schemas, error answers, small tools/list
- [![status](https://img.shields.io/endpoint?url=https%3A%2F%2Fraw.githubusercontent.com%2Fchjogit%2Fagent_skills%2Fbadges%2Frobust-testing.json)](https://github.com/chjogit/agent_skills/actions/workflows/skills.yml) **[robust-testing](skills/test/robust-testing)** <sub>TEST</sub><br>Behavior-focused testing
- [![status](https://img.shields.io/endpoint?url=https%3A%2F%2Fraw.githubusercontent.com%2Fchjogit%2Fagent_skills%2Fbadges%2Findependent-verification.json)](https://github.com/chjogit/agent_skills/actions/workflows/skills.yml) **[independent-verification](skills/test/independent-verification)** <sub>TEST</sub><br>Evidence before "done", A/B, self-rejection
- [![status](https://img.shields.io/endpoint?url=https%3A%2F%2Fraw.githubusercontent.com%2Fchjogit%2Fagent_skills%2Fbadges%2Fproduct-clarity.json)](https://github.com/chjogit/agent_skills/actions/workflows/skills.yml) **[product-clarity](skills/pm/product-clarity)** <sub>PM</sub><br>One metric, small scope, explicit non-goals, checkable acceptance criteria written before building, then tickets in dependency order
- [![status](https://img.shields.io/endpoint?url=https%3A%2F%2Fraw.githubusercontent.com%2Fchjogit%2Fagent_skills%2Fbadges%2Ftask-contract-and-progress.json)](https://github.com/chjogit/agent_skills/actions/workflows/skills.yml) **[task-contract-and-progress](skills/pm/task-contract-and-progress)** <sub>PM</sub><br>Task Contract, progress.md, stop rules
- [![status](https://img.shields.io/endpoint?url=https%3A%2F%2Fraw.githubusercontent.com%2Fchjogit%2Fagent_skills%2Fbadges%2Fknowledge-vault.json)](https://github.com/chjogit/agent_skills/actions/workflows/skills.yml) **[knowledge-vault](skills/pm/knowledge-vault)** <sub>PM</sub><br>Obsidian-style vaults: no broken wikilinks or embeds, required properties, no orphan notes
- [![status](https://img.shields.io/endpoint?url=https%3A%2F%2Fraw.githubusercontent.com%2Fchjogit%2Fagent_skills%2Fbadges%2F3d-intentional.json)](https://github.com/chjogit/agent_skills/actions/workflows/skills.yml) **[3d-intentional](skills/3d/3d-intentional)** <sub>3D</sub><br>Purposeful 3D assets, non-destructive workflow, function-matching topology
- [![status](https://img.shields.io/endpoint?url=https%3A%2F%2Fraw.githubusercontent.com%2Fchjogit%2Fagent_skills%2Fbadges%2F2d-visual-system.json)](https://github.com/chjogit/agent_skills/actions/workflows/skills.yml) **[2d-visual-system](skills/2d/2d-visual-system)** <sub>2D</sub><br>One visual language: grid, stroke, caps/joins, radius, colour roles
- [![status](https://img.shields.io/endpoint?url=https%3A%2F%2Fraw.githubusercontent.com%2Fchjogit%2Fagent_skills%2Fbadges%2Flogo-design-studio.json)](https://github.com/chjogit/agent_skills/actions/workflows/skills.yml) **[logo-design-studio](skills/2d/logo-design-studio)** <sub>2D</sub><br>Brand marks as SVG: a reference board on gallery axes, 2–3 of 20 logo techniques, real `<mask>` cutouts, one file per background
- [![status](https://img.shields.io/endpoint?url=https%3A%2F%2Fraw.githubusercontent.com%2Fchjogit%2Fagent_skills%2Fbadges%2Fdeck-craft.json)](https://github.com/chjogit/agent_skills/actions/workflows/skills.yml) **[deck-craft](skills/slides/deck-craft)** <sub>Slides</sub><br>Decks and PPT: sources with confidence, SCQA answer first, a ghost deck of action titles, named layouts, checked as HTML or PPTX
- [![status](https://img.shields.io/endpoint?url=https%3A%2F%2Fraw.githubusercontent.com%2Fchjogit%2Fagent_skills%2Fbadges%2Fprecise-editing.json)](https://github.com/chjogit/agent_skills/actions/workflows/skills.yml) **[precise-editing](skills/edit/precise-editing)** <sub>EDIT</sub><br>Clarity-focused content & video editing, safe ffmpeg wrapper
- [![status](https://img.shields.io/endpoint?url=https%3A%2F%2Fraw.githubusercontent.com%2Fchjogit%2Fagent_skills%2Fbadges%2Fintentional-audio.json)](https://github.com/chjogit/agent_skills/actions/workflows/skills.yml) **[intentional-audio](skills/music/intentional-audio)** <sub>MUSIC</sub><br>Purposeful sound design
- [![status](https://img.shields.io/endpoint?url=https%3A%2F%2Fraw.githubusercontent.com%2Fchjogit%2Fagent_skills%2Fbadges%2Faudio-plugin-dsp.json)](https://github.com/chjogit/agent_skills/actions/workflows/skills.yml) **[audio-plugin-dsp](skills/audio/audio-plugin-dsp)** <sub>AUDIO</sub><br>VST3 / ARA / AU / CLAP plugins and DSP: real-time safety, latency, rate and block invariance
- [![status](https://img.shields.io/endpoint?url=https%3A%2F%2Fraw.githubusercontent.com%2Fchjogit%2Fagent_skills%2Fbadges%2Frelease-packaging.json)](https://github.com/chjogit/agent_skills/actions/workflows/skills.yml) **[release-packaging](skills/release/release-packaging)** <sub>Release</sub><br>One version everywhere, notes, clean build, checksums, signing, smoke install
- [![status](https://img.shields.io/endpoint?url=https%3A%2F%2Fraw.githubusercontent.com%2Fchjogit%2Fagent_skills%2Fbadges%2Fsecurity-first.json)](https://github.com/chjogit/agent_skills/actions/workflows/skills.yml) **[security-first](skills/security/security-first)** <sub>Security</sub><br>Secure defaults, vulnerability prevention, evidence-backed review findings
- [![status](https://img.shields.io/endpoint?url=https%3A%2F%2Fraw.githubusercontent.com%2Fchjogit%2Fagent_skills%2Fbadges%2Fclear-marketing.json)](https://github.com/chjogit/agent_skills/actions/workflows/skills.yml) **[clear-marketing](skills/marketing/clear-marketing)** <sub>Marketing</sub><br>Honest, clear, conversion-focused copy
- [![status](https://img.shields.io/endpoint?url=https%3A%2F%2Fraw.githubusercontent.com%2Fchjogit%2Fagent_skills%2Fbadges%2Fseo-check.json)](https://github.com/chjogit/agent_skills/actions/workflows/skills.yml) **[seo-check](skills/marketing/seo-check)** <sub>Marketing</sub><br>Pages search engines and AI answers can read: title, description, one h1, JSON-LD, alt, sitemap
- [![status](https://img.shields.io/endpoint?url=https%3A%2F%2Fraw.githubusercontent.com%2Fchjogit%2Fagent_skills%2Fbadges%2Fkic-data-explore-clean.json)](https://github.com/chjogit/agent_skills/actions/workflows/skills.yml) **[kic-data-explore-clean](skills/data/kic-data-explore-clean)** <sub>Data</sub><br>KOSPI 200 data exploration, missing values, column mapping
- [![status](https://img.shields.io/endpoint?url=https%3A%2F%2Fraw.githubusercontent.com%2Fchjogit%2Fagent_skills%2Fbadges%2Fexplainable-modeling.json)](https://github.com/chjogit/agent_skills/actions/workflows/skills.yml) **[explainable-modeling](skills/data/explainable-modeling)** <sub>Data</sub><br>Simple baseline first, numbers for every step up in complexity, reasons with every prediction
- [![status](https://img.shields.io/endpoint?url=https%3A%2F%2Fraw.githubusercontent.com%2Fchjogit%2Fagent_skills%2Fbadges%2Fkinetic-typo-engine.json)](https://github.com/chjogit/agent_skills/actions/workflows/skills.yml) **[kinetic-typo-engine](skills/motion/kinetic-typo-engine)** <sub>Motion</sub><br>Kinetic lyric video engine
- [![status](https://img.shields.io/endpoint?url=https%3A%2F%2Fraw.githubusercontent.com%2Fchjogit%2Fagent_skills%2Fbadges%2Fsource-research.json)](https://github.com/chjogit/agent_skills/actions/workflows/skills.yml) **[source-research](skills/research/source-research)** <sub>Research</sub><br>Every number has a dated source inside the window; enough independent domains

<details>
<summary><b>What each checker looks for</b></summary>

- **anti-ui-slop-pro**: `ui_gate.py` count checks (accent, radius scale, chrome emoji, gradients, duplicate labels, inert) + slop lint · `render.py` 1440/1024/768/390, long values, states, inert via listeners, line breaks only at sentence/comma, optical (glyph-ink) centring of buttons and badges measured from pixels. Taste Skill 2.5 checks rebuilt: WebGL only on software/tech/gaming pages (4 max, off with reduced motion), placeholder text and addresses or phone numbers missing from `--facts`, page and image weight, section edges and heights, a headline twice as long. Spacing standard (`references/spacing.md`, `assets/spacing.css`): gutters, content width, section gaps, card padding/gap, button padding ratio, heading-to-body gap and input height, measured per width. Explainable colour (`references/color.md`): primitive → semantic OKLCH tokens with a reason per role, rendered WCAG contrast per state, 60/30/10 area. `widgets.py` drives dialogs, menus, tooltips, toasts, carousels, sortable lists, command palettes, charts and icon buttons by keyboard, checks popups stay on screen at 1440 and 390, and runs axe-core (critical/serious = FAIL). Component library map (`references/components.md`) and SEED/Montage notes (`references/design-systems.md`, `ui_gate.py --ds`). Bundles 50 Hallmark themes and refactoring-ui tokens
- **editorial-3d-motion-web**: `motion_lint.py` layout-property animation, durations outside the scale, reduced motion, layout reads in the frame, canvas a11y/DPR · `motion_probe.py` frame p95, CLS, scroll response, stuck reveals, reduced-motion behaviour, pause when hidden, per-theme contrast, phone density
- **ux-intent-first**: `ux_flow.py` (browser) labels vs placeholder-only, submit name and wording, visible keyboard focus, Tab reaches submit, field count, status region, bundled consent, autocomplete, linked hints, 44px
- **clean-code-agent**: `code_health.py` bare/catch-all swallowing, long functions, deep nesting, vague names, magic numbers (Python AST) · `code_health.py same` compares stdout and exit code before/after a refactor
- **js-workers-health**: `js_health.mjs` (TypeScript compiler AST, JS and TS) empty catch and dropped `.catch()`, long functions, deep nesting, many params, `==`, `var`; in Workers: fetch / async calls not awaited or passed to `ctx.waitUntil`, module-level `let` changed inside a handler, Node-only imports, `process.env`, module-level timers, `request.json()` outside try, handler without try/catch, JSON without content-type; wrangler: missing or stale `compatibility_date`, secrets in `[vars]`, legacy `node_compat`
- **explainable-architecture**: `arch_lint.py` level declared, box budget, unlabelled arrows, sync/async, failure handling, decision → ADR with problem/choice/rejected options (Mermaid + C4), delta views marked added/removed/changed · `svg_check.py` single-file HTML/SVG diagrams: no external files, named and described, 4.5:1 labels in light and dark, no overlapping or spilling labels, one accent, 4px grid. Diagram-type choice, delta and containment bands in `references/diagram-types.md`
- **safe-cleanup-of-working-files**: `cleanup.py` scan (SAFE/REVIEW), apply to `_to_delete/`, undo, .bak backup
- **lean-context**: `trim_log.py` keeps error/traceback blocks with context, each warning type once with ×N, summary lines; reports tokens before → after
- **domain-language**: `glossary_check.py` avoided synonyms from GLOSSARY.md in code and docs, code names that match no term, candidate terms not yet defined
- **mcp-server-check**: `mcp_probe.py` drives a stdio server: non-JSON stdout, tool names and input schemas, error answers for unknown methods/tools, tools/list and call size in tokens, call time
- **robust-testing**: `brittle_tests.py` no-assert, call-only, private, snapshot-only, sleep · `flaky_runs.py` runs the suite N times, flags tests whose result changes
- **independent-verification**: `verify.py` run checks → verification.md, A/B regression compare
- **product-clarity**: `spec_lint.py` one numeric metric, non-goals present, every acceptance item checkable, vague words, scope size, "later" items in scope · `tickets_check.py` every acceptance item covered by a ticket, unknown blockers, cycles, work order
- **task-contract-and-progress**: `progress.py` init, check contract, failure counter (STOP), withdrawn approaches
- **knowledge-vault**: `vault_lint.py` broken wikilinks and embeds, ambiguous note names, unclosed frontmatter, required properties, orphan and empty notes, bad dates
- **3d-intentional**: `blend_budget.py` tris, materials, textures, transforms, orphans · `blend_topology.py` n-gons/poles on deforming meshes, non-manifold, loose, applied generators, live modifier/geo-node stack (Blender or `pip install bpy`)
- **2d-visual-system**: `svg_system.py` fill/outline mix, effective stroke weights (with transforms), colour count, gradients/filters/raster, caps/joins, radii, off-grid coordinates
- **logo-design-studio**: `logo_gen.py` 6 parametric modes (golden ratio, isometric, negative space, monoline monogram, generative, primitive with 8 shapes), wordmark `--case` / `--width` / `--italic`, `--font` outlines text, `--on-dark`, reference tags in each SVG · `logo_check.py` transparent background, white-fill cutouts, contrast per background, opacity/gradients lost in 1-colour print, strokes under 1px at favicon size, brand colour family vs `--color` · `board_check.py` reference board (3+ linked references on style / colour / shape axes, no copied images, a differ-on axis the drafts really differ on, no draft matching one reference's shape + letter + colour; axes after [Logggos](https://www.logggos.club/))
- **deck-craft**: `deck_plan.py` ghost deck: audience / ask / mode / density / governing message, claim titles not topic labels, layout from a named list, exhibit fits the message relation, every number tied to a source with locator and confidence (unverified never, low never in a title), bullets and words per density, business decks open on the summary and end on the ask, academic decks end on conclusions + references, no thank-you ending · `deck_check.py` built deck as HTML (Playwright, 1920×1080 stage) or PPTX (python-pptx): 16:9, nothing outside the slide, no overlapping text, nothing under 24px / 12 pt, contrast, words per slide, titles match the plan. Ideas from Oria's PowerPoint skills, pyramid-principle, high-quality-slides, frontend-slides, guizang-ppt-skill (see its `NOTICE.md`)
- **precise-editing**: `check_video.py` aspect, fps, length, LUFS, peak, silence · `check_srt.py` timing, cps, line length · `check_safe_zone.py` subtitles under the shorts player UI (.ass / .srt) · `ff.py` probe, cut, fit, two-pass loudnorm, burn subtitles, silence, thumbnail frame: prints the ffmpeg command, never overwrites the input, probes the output · `clip_plan.py` long video → shorts plan: 15–60 s clips on subtitle boundaries, a hook in the first 3 s, no overlaps, thumbnail inside the clip, per-platform post limits, source credit
- **intentional-audio**: `loudness.py` LUFS, true peak, LRA, spread across files · `ducking.py` dialogue-over-music gap and ducking depth from stems
- **audio-plugin-dsp**: `rt_lint.py` allocation, locks, I/O, throw, sleep in the audio callback (two call levels), denormals, smoothing, latency reporting · `dsp_check.py` generates test signals and analyses renders: latency vs reported, silence in/out, block-size and sample-rate invariance, bypass null and latency, zipper (automation vs steady), NaN, DC, tails, subnormals
- **release-packaging**: `release_check.py` versions across manifests / installer / code / git tag / PE ProductVersion, changelog entry, versioned file names, SHA256SUMS, secrets / .git / dev paths / junk / LICENSE inside archives, certificate table, size growth, install-and-ask-version
- **security-first**: `scan_secrets.py` hardcoded keys, DB URLs, tracked .env · `security_gate.py` secrets + `manage.py check --deploy` + `pip-audit` + `npm audit` · `findings_check.py` scope and authorization stated, evidence quoted near file:line, severity from likelihood × impact, confirmed findings checked by someone else · `review_rules.py` line-level rules for Python and JS/TS (SQL and shell built from values, eval, yaml.load, pickle, TLS off, weak password hash, predictable tokens, innerHTML, unverified JWT), `--diff` for changed lines only, `--json` findings draft
- **clear-marketing**: `lint_copy.py` hype, fake urgency, superlatives, claims, CTA count (KO/EN)
- **seo-check**: `seo_check.py` title width, description length, one h1, lang, noindex, JSON-LD, img alt, canonical, OG, heading jumps, lead length, vague link text; folder mode adds duplicates, robots.txt, sitemap.xml, llms.txt
- **kic-data-explore-clean**: `kic_profile.py` read-only null rates, freshness, safe SELECT (Neon)
- **explainable-modeling**: `model_ladder.py` baseline rule/linear, reason per step, min gain, fold noise, simplest-within-gain pick · `check_explain.py` contributions add up, steps + evidence for LLM decisions
- **kinetic-typo-engine**: `check_engine.py` determinism, banned features, MOTIONS append-only, npm verify
- **source-research**: `sources_check.py` numbers without a source, undefined `[n]`, sources without URL or date or outside `--window` days, vague attribution, too few or one dominant domain

</details>

Which skills are popular in each field, and where this set still has gaps: [docs/skill-landscape.md](docs/skill-landscape.md).

## Start here

**1. Install a skill** (Claude Code)

```bash
npx skills add chjogit/agent_skills --skill logo-design-studio     # one skill
npx skills add chjogit/agent_skills --skill '*'                    # all of them (-g: every project)
```

The whole folder is copied (SKILL.md, scripts/, references, examples), so the checkers work right away.
Without Node: copy the **skill** folder to `~/.claude/skills/<skill-name>/`, keeping `scripts/` next to `SKILL.md`.

**2. Let the router pick** (no model call, standard library)

```console
$ python tools/route.py "로고 시안 뽑아줘 그리고 판매 페이지 카피 다듬어줘"
[1] 로고 시안 뽑아줘
  → logo-design-studio  score 6.77  matched 로고, 시안
  고정할 것: 기법은 시안당 2~3개(형태 1 + 글자 1 + 선택 렌더링 1), 투명 배경, 컷아웃은 `<mask>`, 순수 벡터(래스터 금지), 배경마다 한 파일(밝은 배경용 + `--on-dark`).
  $ python skills/2d/logo-design-studio/scripts/logo_gen.py --brand "KIRI" --mode negative_space --font Bold.ttf --out logo.svg
  $ python skills/2d/logo-design-studio/scripts/logo_gen.py --brand "KIRI" --all --font Bold.ttf [--on-dark] --out-dir drafts/    # 모드 5개 한 번에
  $ python skills/2d/logo-design-studio/scripts/logo_check.py drafts/ [--bg "#FFFFFF"] [--favicon 24] [--max-colors 3]
[2] 판매 페이지 카피 다듬어줘
  → clear-marketing  score 6.54  matched 카피, 판매, 페이지
    also: anti-ui-slop-pro 6.29, release-packaging 3.81
  고정할 것: 읽는 사람(실제 사람, 실제 상황), 제품이 실제로 하는 일, 근거 있는 주장만, CTA 하나.
  $ python skills/marketing/clear-marketing/scripts/lint_copy.py <file.md|.html|.tsx> [...] [--max-cta 1]
```

It splits a request into steps, picks a skill per step and prints only that skill's fixed rules and commands, so the agent reads a few lines instead of every SKILL.md.
`--skill <name>` shows one skill, `--list` all of them, `--json` the same as data. When a request lands on the wrong skill, add the word people typed to `tools/route_aliases.json` and a line to `tools/route_cases.json` (CI checks every case).

**3. Or use it through MCP**

```bash
claude mcp add agent-skills -- python3 /path/to/agent_skills/tools/mcp/server.py
```

| MCP | Name | What it does |
|---|---|---|
| tool | `route_request` | request → steps, each with a skill and commands |
| tool | `list_skills` / `get_skill` | one line per skill / one skill's rules, steps, commands |
| tool | `run_check` | runs one of a skill's `scripts/*.py` (no shell, only that skill's files) and returns the exit code and output tail |
| prompt | `route` | turns a request into a step list to follow |
| prompt | one per skill | wraps your task with that skill's rules and checks (shown as slash commands in clients that support prompts) |

`python tools/mcp/server.py --selftest` runs a short session against it.

## Before / after, per skill

Every skill folder has a `README.md` comparing the same request **without** and **with** the skill.
The card is side by side on wide screens and stacked on phones (`<picture>` picks `docs/compare-wide.png` or `docs/compare-narrow.png`), followed by the same content as text.
Every command output in it is a real run of that skill's `examples/before` and `examples/after`; rebuild with `python tools/before-after/build.py [skill-name ...]`.
Note: `security-first/examples/before/settings.py` holds fake secrets on purpose, so a repo-wide `scan_secrets.py` run reports them.

<details>
<summary><b>Shared SKILL.md format and how the skills chain</b></summary>

Every SKILL.md states what stays fixed and what may vary (`고정할 것 / 변수로 둘 것`), has an intent-drift section that says how the deliverable is opened as the person receives it (`받는 그대로`), and a `검사` table of what each checker fails or warns on.
`python tools/skill_lint.py` checks this for all skills, plus the Agent Skills spec limits: name format and 64 characters, description 1,024 characters, and a warning above 500 lines or about 5,000 tokens (move detail to `references/`).

`task-contract-and-progress` (contract, Done when) → domain skill (build) → its checker → `independent-verification` (run every checker, A/B, report) → `safe-cleanup-of-working-files` (remove leftovers).

</details>

<details>
<summary><b>External skills (install from source, not bundled)</b></summary>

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

Ideas rewritten in our own words, with credit in each SKILL.md: diagram-design (Cathryn Lavery, MIT) → explainable-architecture diagram types, delta views and single-file HTML/SVG checks; autoclip (MIT) → precise-editing clip plans; open-code-review (Alibaba, Apache-2.0) → security-first line rules; SEED Design (Apache-2.0) and Montage (MIT) → anti-ui-slop-pro design-system notes.

</details>

<details>
<summary><b>Requirements</b></summary>

- Python 3.9+ for every script (standard library only, except below)
- `ffmpeg` / `ffprobe` on PATH: EDIT, MUSIC
- Python `playwright` (Chromium) and `pillow`: UI `render.py`, `widgets.py`, `motion_probe.py`, `ux_flow.py`, DEV `svg_check.py`
- `axe-core` (optional, `npm install -g axe-core`): accessibility rules inside `widgets.py`
- Blender 3.x+ or the `bpy` pip module: 3D
- `fonttools` (optional): `logo_gen.py --font` outlines text
- `python-pptx`: Slides `deck_check.py` on .pptx
- Node 18+ and `typescript` (`npm install -g typescript`): DEV `js_health.mjs`
- `PyYAML` (optional): YAML ladders in explainable-modeling
- `psycopg[binary]` and `DATABASE_URL`: Data
- git (optional): Security tracked-.env check, Motion MOTIONS diff

CI installs the same set from `tools/requirements-ci.txt`. All scripts exit 0 on pass and 1 on fail, so they work as hooks or CI steps.

</details>

<details>
<summary><b>Repository layout</b></summary>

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
tools/skill_lint.py         shared SKILL.md format + Agent Skills spec limits
tools/route.py              request → skills + commands (route_aliases.json, route_cases.json)
tools/mcp/server.py         MCP server (stdio, standard library only)
tools/status.py             runs every skill's after commands → badge files
.github/workflows/skills.yml  CI: lint, router, MCP self-test, status, badges branch

skills/
├── ui/        anti-ui-slop-pro/              (ui_gate.py, render.py, widgets.py, references/ color·spacing·components·design-systems·themes ×50, assets/, NOTICE.md, licenses/)
│              editorial-3d-motion-web/       (motion_lint.py, motion_probe.py, assets/starter/, references/)
├── ux/        ux-intent-first/               (ux_flow.py)
├── dev/       clean-code-agent/              (code_health.py)
│              js-workers-health/             (js_health.mjs)
│              explainable-architecture/      (arch_lint.py, svg_check.py, references/adr-template.md·diagram-types.md)
│              safe-cleanup-of-working-files/ (cleanup.py)
│              lean-context/                  (trim_log.py)
│              domain-language/               (glossary_check.py)
│              mcp-server-check/              (mcp_probe.py)
├── test/      robust-testing/                (brittle_tests.py, flaky_runs.py)
│              independent-verification/      (verify.py)
├── pm/        product-clarity/               (spec_lint.py, tickets_check.py)
│              task-contract-and-progress/    (progress.py)
│              knowledge-vault/               (vault_lint.py)
├── 3d/        3d-intentional/                (blend_budget.py, blend_topology.py)
├── 2d/        2d-visual-system/              (svg_system.py)
│              logo-design-studio/            (logo_gen.py, logo_check.py, board_check.py, references/reference-axes.md)
├── slides/    deck-craft/                    (deck_plan.py, deck_check.py, references/ storyline·exhibits·review, NOTICE.md)
├── edit/      precise-editing/               (check_video.py, check_srt.py, check_safe_zone.py, ff.py, clip_plan.py)
├── music/     intentional-audio/             (loudness.py, ducking.py)
├── audio/     audio-plugin-dsp/              (rt_lint.py, dsp_check.py, wavio.py)
├── release/   release-packaging/             (release_check.py)
├── security/  security-first/                (scan_secrets.py, security_gate.py, findings_check.py, review_rules.py)
├── marketing/ clear-marketing/               (lint_copy.py)
│              seo-check/                     (seo_check.py)
├── data/      kic-data-explore-clean/        (kic_profile.py)
│              explainable-modeling/          (model_ladder.py, check_explain.py)
├── motion/    kinetic-typo-engine/           (check_engine.py)
└── research/  source-research/               (sources_check.py)
```

</details>

## License
MIT, Copyright (c) 2026 CHJO (see `LICENSE`). Skills that include third-party material carry their own `NOTICE.md` and `licenses/` (see anti-ui-slop-pro). Keep them when you redistribute.
