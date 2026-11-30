# 이미 있는 디자인 시스템 위에서 짓기

0단계 규칙 그대로다. 프로젝트에 디자인 시스템이 있으면 **새 토큰 체계를 만들지 않고 그 위에 짓는다.**
아래는 국내에서 공개된 두 시스템을 쓸 때의 차이만 적었다. 각 저장소의 README와 라이선스를 2026-11-30에 읽고 정리했다.

## 당근 SEED (daangn/seed-design, Apache-2.0)

- 토큰 하나로 React, iOS, Android, Lynx를 맞추는 시스템이다. 패키지는 npm에 공개돼 있다.
- 고르는 법:
  - 정적 페이지나 다른 프레임워크: `@seed-design/css` (토큰·컴포넌트 스타일·테마 CSS)
  - React: `@seed-design/react`. 스타일만 따로 입히려면 `@seed-design/react-headless`
  - Tailwind: 3은 `@seed-design/tailwind3-plugin`, 4는 `@seed-design/tailwind4-theme`
  - 번들러 테마 적용: vite / webpack / rsbuild 플러그인
  - 에이전트: `@seed-design/mcp`, `@seed-design/docs-mcp`. 연결 전에 `mcp-server-check`의 `mcp_probe.py`로 응답 크기를 본다.
- 토큰: `--seed-color-palette-*`는 원시 단계, `--seed-color-fg-*`, `--seed-color-bg-*`, `--seed-color-stroke-*`는 역할이다. 컴포넌트에는 역할 토큰만 쓴다.
- 검사: `ui_gate.py --ds seed`. SEED 팔레트에 OKLCH나 이유 주석을 요구하지 않는다. 팔레트를 컴포넌트에 바로 쓰면 그대로 FAIL이다.
- 부품은 SEED 컴포넌트를 먼저 쓰고, `widgets.py`로 키보드·포커스를 확인한다.

## 원티드 Montage (wanteddev/montage-web, MIT)

- 컴포넌트, 토큰, 아이콘, Lottie, Next.js 연동, 사용 규칙 ESLint 플러그인, 화면 뼈대용 더미 컴포넌트, MCP가 있다.
- 패키지는 GitHub 비공개 레지스트리에 있고, MCP는 회사 계정이 있어야 쓴다. **외부 프로젝트는 설치하지 않는다.** 아래 두 생각만 가져온다.
  1. **시스템 규칙은 린트로 강제한다.** 디자인 시스템이 있으면 "토큰 밖 값", "원시 토큰 직접 사용", "같은 일을 하는 컴포넌트 중복" 규칙을 프로젝트 린트로 둔다. 우리 쪽에서는 `ui_gate.py`가 그 역할이다.
  2. **데모용 뼈대는 따로 표시한다.** NavBar·Footer처럼 화면 확인용으로만 넣은 부품은 `data-dummy`로 표시하고, 배포 전에는 남기지 않는다. `render.py`의 placeholder 검사가 자리표시 문구를 잡는다.

## 둘 다 없을 때

`assets/tokens.css`와 테마 50종(`references/themes.md`)에서 시작한다. 부품은 `references/components.md`의 표대로 고른다.
