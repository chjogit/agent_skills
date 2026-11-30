# Third-Party Notices — anti-ui-slop-pro v2

This skill is MIT-licensed. It contains content derived from the works below, each used under its own license. Full license texts are in `licenses/`.

## Taste Skill
- Original work: https://github.com/Leonxlnx/taste-skill (skills/taste-skill, commit 952435f)
- License: MIT, Copyright (c) 2026 Leonxlnx — `licenses/taste-skill-MIT.txt`
- Used: page-kind table, house rules (one section per screen, equal edges, no captions, hero entrance and dealt moments, effects only on tech pages, multi-width checks), the Never list. Rewritten in Korean and condensed; the kit's scripts and assets are not included.
- 2026-11-30, compared with tasteskill 2.5.1: its browser checks for effects by page kind (WebGL cap, reduced-motion fallback), placeholder text and invented addresses, page and image weight, section edges and heights, and long-headline stress were rebuilt in Python in `scripts/render.py` (no code copied).

## Hallmark
- Original work: https://github.com/Nutlope/hallmark (skills/hallmark, commit 04977e1)
- License: MIT, Copyright (c) 2026 Hallmark contributors — `licenses/hallmark-MIT.txt`
- Used: the Floor rules, the job/anatomy idea, hero-first build, mirror test. `references/themes/*.md` are the 50 theme files copied unmodified (preview images omitted); `references/themes.md` is an index generated from them.

## refactoring-ui-skill
- Original work: https://github.com/s0xDk/refactoring-ui-skill (commit 4887214)
- License: MIT, Copyright (c) 2026 s13k — `licenses/refactoring-ui-skill-MIT.txt`
- Used: scales and hard rules (rewritten in `references/scales.md`); `assets/tokens.css` copied unmodified except for a source comment on line 1.
- The book *Refactoring UI* by Adam Wathan and Steve Schoger is not included and not covered by this license.

## Impeccable
- Original work: https://github.com/pbakaus/impeccable (reference/craft-floor.md, commit 89dd7ea)
- License: Apache License 2.0 — `licenses/impeccable-Apache-2.0.txt`
- Used: ideas from the craft floor's Verify and Refuse lists, rewritten in Korean in `SKILL.md` and `references/defaults-to-avoid.md`. Changes: condensed, merged with the other sources, reorganised by topic. No Impeccable code or binaries are included.

## frontend-design (Anthropic)
- Original work: https://github.com/anthropics/skills/tree/main/skills/frontend-design (commit e4bb5d9)
- License: Apache License 2.0 — `licenses/frontend-design-Apache-2.0.txt`
- Used: the studio-lead framing, the two-pass plan-then-review process, the catalogue of AI-default traits (now the Reflex tier and the `reflex-*` checks in `scripts/ui_gate.py`), "spend boldness in one place", the remove-one-accessory review, and the writing guidance. Changes: rewritten in Korean, condensed, merged with the other sources, turned into deterministic checks. No text is copied verbatim.

## Uizze (not included)
- https://uizze.com is a commercial reference service. Its Terms (s.4, s.8) reserve all rights and do not permit republishing or redistributing its content, so **no Uizze material is included in this skill**.
- Overlapping principles (Design Contract, real states, count checks, separate-context critique, handoff) come from the user's own brief and the open-source works above, written independently.
- `SKILL.md` mentions Uizze only as an optional tool the user installs separately for reference.

## Design systems and component libraries (referenced, not included)
- SEED Design (daangn/seed-design, Apache-2.0) and Montage (wanteddev/montage-web, MIT): `references/design-systems.md` describes how to work with them (token naming, `ui_gate.py --ds`, lint-enforced rules, dummy scaffolds). Ideas only; no code, tokens or assets are copied.
- `references/components.md` names Radix, shadcn/ui, Floating UI, cmdk, Sonner, Embla, dnd kit, Recharts, Lucide, Motion, Magic UI, Storybook, Penpot and UI UX Pro Max as libraries to install from their own sources. None of their code is included.
- `scripts/widgets.py` loads axe-core (Deque, MPL-2.0) only if it is installed separately; axe-core is not bundled.

## Original to this skill
`SKILL.md` structure, `scripts/ui_gate.py`, `scripts/render.py`, `scripts/widgets.py`, `references/defaults-to-avoid.md` (compiled), and the Korean text.
