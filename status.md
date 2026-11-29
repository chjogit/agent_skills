# Skill status (2026-11-29 16:33 UTC)

| skill | state | detail |
|---|---|---|
| 2d-visual-system | on | exit 0: python3 scripts/svg_system.py examples/after/icons.svg |
| logo-design-studio | on | exit 0: python3 scripts/logo_check.py examples/after |
| 3d-intentional | on | exit 0: python3 scripts/blend_budget.py examples/after.blend -- --max-tris 20000 |
| audio-plugin-dsp | on | exit 0: python3 examples/render.py after examples/signals examples/renders-after > /dev/null && python3 scripts/dsp_check.py analyze examples/signals examples/renders-after |
| explainable-modeling | on | exit 0: python3 scripts/check_explain.py examples/after/predictions.jsonl |
| kic-data-explore-clean | on | exit 0: python3 examples/after/parse.py examples/sample.json |
| clean-code-agent | on | exit 0: python3 scripts/code_health.py same "python3 examples/before/report.py examples/orders.json" "python3 examples/after/report.py examples/orders.json" |
| explainable-architecture | on | exit 0: python3 scripts/arch_lint.py examples/after/design.md |
| safe-cleanup-of-working-files | on | exit 0: python3 scripts/cleanup.py scan examples/workspace --older-days 0 --out examples/cleanup-plan.json |
| precise-editing | on | exit 0: python3 scripts/check_safe_zone.py examples/after/shorts.ass |
| clear-marketing | on | exit 0: python3 scripts/lint_copy.py examples/after/landing.md |
| kinetic-typo-engine | on | exit 0: python3 scripts/check_engine.py examples/after |
| intentional-audio | on | exit 0: python3 scripts/ducking.py --dialogue examples/stems/voice.flac --music examples/after/stems/music-bed.flac |
| product-clarity | on | exit 0: python3 scripts/spec_lint.py examples/after/spec.md |
| task-contract-and-progress | on | exit 0: python3 scripts/progress.py check --file examples/after/progress.md |
| release-packaging | on | exit 0: python3 scripts/release_check.py examples/after --version 1.3.0 --install-cmd "unzip -q {artifact} -d {tmp} && python3 {tmp}/app/main.py --version" |
| security-first | on | exit 0: python3 scripts/scan_secrets.py examples/after |
| independent-verification | on | exit 0: python3 scripts/verify.py check examples/after/report.md |
| robust-testing | on | exit 0: python3 scripts/flaky_runs.py "python3 -m pytest -q -rA -p no:cacheprovider after" --runs 3 --cwd examples |
| anti-ui-slop-pro | on | exit 0: python3 scripts/render.py examples/after/index.html --out examples/after/shots |
| editorial-3d-motion-web | on | exit 0: python3 scripts/motion_probe.py examples/after/index.html --out examples/probe-after |
| ux-intent-first | on | exit 0: python3 scripts/ux_flow.py examples/after/index.html |
