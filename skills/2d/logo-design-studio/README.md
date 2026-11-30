# logo-design-studio

브랜드 로고·심볼·워드마크·모노그램을 SVG로 만들거나 고칠 때 사용("로고 만들어줘", "로고 시안 뽑아줘"). 같은 업종 레퍼런스를 업종·글자 스타일·색·모양 축으로 보드에 모으고(board_check.py), 20가지 로고 기법 중 2~3개만 골라 logo_gen.py로 시안을 만들고, logo_check.py로 투명 배경, 마스크 컷아웃, 글자 윤곽화, 밝은·어두운 배경 대비, 1색 인쇄, 파비콘 크기를 검사한다.

## 적용 전 / 후

<picture>
  <source media="(max-width: 700px)" srcset="docs/compare-narrow.png">
  <img src="docs/compare-wide.png" width="100%" alt="logo-design-studio 적용 전과 후 비교. 아래에 같은 내용을 글로 적었습니다.">
</picture>

**같은 요청:** KIRI라는 브랜드 로고 시안 2개 뽑아 줘. 앱 아이콘과 어두운 홈페이지 헤더에도 쓸 거야. 같은 업종 레퍼런스도 보고.

### 적용 전: 흰 화면에서만 맞는 시안

흰 배경 사각형을 깔고, 구멍은 흰 원과 흰 마름모를 덮어 흉내 냈다. 글자는 Arial <text>라 글꼴 없는 컴퓨터에서 달라진다. 검은 배경에 놓으면 흰 상자가 된다. 레퍼런스는 이미지 한 장을 붙여 두고 "비슷하게"라고만 적었다.

예제: [`examples/before/preview.html`](examples/before/preview.html)

```console
$ python3 scripts/logo_check.py examples/before
[FAIL] examples/before/logo_golden_ratio.svg  reads_on white  colors 2  hue blue  elements 6  bytes 585
  FAIL background rect #FFFFFF (logo is not transparent)
  FAIL white-fill cutout <circle> (use a <mask>)
  WARN opacity on <circle> (lost in 1-color print)
  WARN <text> not outlined (pass --font to logo_gen)
  WARN at 24px: stroke 0.60px under 1px
[FAIL] examples/before/logo_isometric.svg  reads_on white  colors 3  hue blue  elements 7  bytes 705
  FAIL background rect #FFFFFF (logo is not transparent)
  FAIL white-fill cutout <polygon> (use a <mask>)
  WARN <text> not outlined (pass --font to logo_gen)
2 file(s), 2 FAIL
```

→ exit **1**

```console
$ python3 scripts/board_check.py examples/before/board.md
references: shape circle (1/2)  letter none (2/2)  color blue (1/2)  case mixed (2/2)  width normal (2/2)
  FAIL 2 reference(s); collect at least 3 on the same axes
  FAIL reference '마음에 드는 로고' has no URL
  FAIL reference '비슷하게' is missing style, color, tags
  FAIL image embedded in the board: link to references, do not copy their logos
  FAIL no '다르게 할 축' line: say which axis the new mark differs on and why
result: FAIL (5 fail, 0 warn)  references 2  drafts 0
```

→ exit **1**

### 적용 후: 어느 배경에서도 같은 마크

투명 배경, 구멍은 <mask>로 실제로 뚫었다. 글자는 글꼴에서 패스로 바꿨다. 밝은 배경용과 --on-dark 판을 따로 내고, 24px에서도 선이 1px 넘게 남도록 두께를 잡았다. 같은 업종 레퍼런스 4개를 글자 스타일·색·모양 축으로 적고, 다수가 소문자·보통 폭이라 대문자·넓은 자간으로 다르게 갔다.

예제: [`examples/after/preview.html`](examples/after/preview.html), [`examples/after/board.md`](examples/after/board.md)

```console
$ python3 scripts/logo_check.py examples/after --color blue
[PASS] examples/after/logo_golden_ratio.svg  reads_on white  colors 2  hue blue  elements 11  bytes 1882  tags shape:circle;letter:K;color:blue;case:upper;width:extended
[PASS] examples/after/logo_golden_ratio_on-dark.svg  reads_on dark  colors 2  hue blue  elements 11  bytes 1882  tags shape:circle;letter:K;color:blue;case:upper;width:extended
[PASS] examples/after/logo_isometric.svg  reads_on white  colors 3  hue blue  elements 12  bytes 2023  tags shape:cube;letter:K;color:blue;case:upper;width:extended
[PASS] examples/after/logo_isometric_on-dark.svg  reads_on dark  colors 3  hue blue  elements 12  bytes 2023  tags shape:cube;letter:K;color:blue;case:upper;width:extended
4 file(s), 0 FAIL
```

→ exit **0**

```console
$ python3 scripts/board_check.py examples/after/board.md examples/after
references: shape circle (2/4)  letter A (1/4)  color blue (3/4)  case lower (3/4)  width normal (4/4)
draft logo_golden_ratio.svg: shape circle  letter K  color blue  case upper  width extended
draft logo_golden_ratio_on-dark.svg: shape circle  letter K  color blue  case upper  width extended
draft logo_isometric.svg: shape cube  letter K  color blue  case upper  width extended
draft logo_isometric_on-dark.svg: shape cube  letter K  color blue  case upper  width extended
result: PASS (0 fail, 0 warn)  references 4  drafts 4
```

→ exit **0**

### 달라진 점

- 흰 배경 사각형과 흰 도형 컷아웃(FAIL 4개)을 투명 배경과 <mask>로 바꿨다.
- Arial <text>를 글꼴 윤곽 패스로 바꿔 어느 컴퓨터에서나 같은 모양이다.
- 배경마다 한 파일: 밝은 배경용(reads_on white)과 어두운 배경용(reads_on dark).
- 황금비 원의 선이 24px에서 0.60px이던 것을 1px 넘게 키웠다.
- 레퍼런스를 링크와 축(글자 스타일, 색, 모양 태그)으로 적은 보드를 만들고, 다르게 할 축(case, width)을 시안이 실제로 지키는지 검사한다(보드 FAIL 5개 → 0개).

### 직접 비교하기

저장소 루트에서:

```bash
cd skills/2d/logo-design-studio
python3 scripts/logo_check.py examples/before
python3 scripts/board_check.py examples/before/board.md
python3 scripts/logo_check.py examples/after --color blue
python3 scripts/board_check.py examples/after/board.md examples/after
```

## 설치

```bash
npx skills add chjogit/agent_skills --skill logo-design-studio
```

`-g`를 붙이면 모든 프로젝트에 설치됩니다. 폴더 전체(SKILL.md, scripts/, examples/)가 복사되어 검사 코드를 바로 쓸 수 있습니다.
Node가 없으면 이 폴더(`logo-design-studio/`)를 `~/.claude/skills/` (모든 프로젝트) 또는 `.claude/skills/` (한 프로젝트)에 복사합니다.

## 구성

- `SKILL.md`
- `docs/`
- `examples/`
- `references/`
- `scripts/`

---

<sub>이 README와 비교 그림은 저장소 루트에서 <code>python tools/before-after/build.py logo-design-studio</code>로 다시 만듭니다. 예제를 고친 뒤 실행하세요. 위 출력은 실제 실행 결과입니다.</sub>
