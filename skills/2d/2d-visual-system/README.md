# 2d-visual-system

아이콘 세트, 일러스트, 썸네일·배너 같은 2D 그래픽을 만들거나 고칠 때 사용. 격자·선 두께·모서리·색 역할을 먼저 정하고 그 규칙 안에서만 그린 뒤, svg_system.py로 채움/선 혼용, 선 두께, 색 개수, 그라데이션, 격자 이탈을 검사한다.

## 적용 전 / 후

<picture>
  <source media="(max-width: 700px)" srcset="docs/compare-narrow.png">
  <img src="docs/compare-wide.png" width="100%" alt="2d-visual-system 적용 전과 후 비교. 아래에 같은 내용을 글로 적었습니다.">
</picture>

**같은 요청:** 플레이어 화면 아이콘 4개(재생, 폴더, 마이크, 설정)를 그려 줘.

### 적용 전: 아이콘마다 다른 규칙

채움과 선, 1px과 6px 두께, 각진 모서리와 둥근 모서리, 4가지 색과 그라데이션이 한 줄에 섞였다.

예제: [`examples/before/icons.svg`](examples/before/icons.svg)

```console
$ python3 scripts/svg_system.py examples/before/icons.svg
icon           kind     stroke     caps/joins       colours
play           fill     -          -                #e11d48
folder         outline  1.0        butt/miter       #2563eb
mic            outline  6.0        butt/miter       #16a34a
settings       fill     -          -                #fff, url(#g)
[WARN] corner-radius: rx values ['11', '9']
[FAIL] mixed-style: play=fill, folder=outline, mic=outline, settings=fill; choose outline or fill for the whole set
[FAIL] stroke-weight: effective stroke widths [1.0, 6.0]; use one weight for the set
[FAIL] colors: 5 colours ['#16a34a', '#2563eb', '#e11d48', '#fff', 'url(#g)'] (max 2); use currentColor and one accent
[FAIL] effects: icons.svg: <linearGradient>; flat shapes stay legible at 16-24px
icons: 4  result: FAIL (4 fail, 1 warn)
```

→ exit **1**

### 적용 후: 한 가지 시각 언어

24 단위 격자, 선 두께 2(이 그림은 2배로 그려 실제 두께 4.0), 둥근 끝과 이음, 색은 본문색 하나. 아이콘은 꾸밈이 아니라 뜻을 전한다.

예제: [`examples/after/icons.svg`](examples/after/icons.svg)

```console
$ python3 scripts/svg_system.py examples/after/icons.svg
icon           kind     stroke     caps/joins       colours
play           outline  4.0        round/round      #22211f
folder         outline  4.0        round/round      #22211f
mic            outline  4.0        round/round      #22211f
settings       outline  4.0        round/round      #22211f
icons: 4  result: PASS (0 fail, 0 warn)
```

→ exit **0**

### 달라진 점

- 채움 아이콘 2개와 선 아이콘 2개가 섞여 있던 것을 선 하나로 통일했다.
- 실제 선 두께가 1과 6에서 하나로, 색이 5개(그라데이션 포함)에서 1개로 줄었다.
- 모든 아이콘이 같은 24 단위 격자, 같은 둥근 끝과 이음을 쓴다.

### 직접 비교하기

저장소 루트에서:

```bash
cd skills/2d/2d-visual-system
python3 scripts/svg_system.py examples/before/icons.svg
python3 scripts/svg_system.py examples/after/icons.svg
```

## 설치

```bash
npx skills add chjogit/agent_skills --skill 2d-visual-system
```

`-g`를 붙이면 모든 프로젝트에 설치됩니다. 폴더 전체(SKILL.md, scripts/, examples/)가 복사되어 검사 코드를 바로 쓸 수 있습니다.
Node가 없으면 이 폴더(`2d-visual-system/`)를 `~/.claude/skills/` (모든 프로젝트) 또는 `.claude/skills/` (한 프로젝트)에 복사합니다.

## 구성

- `SKILL.md`
- `docs/`
- `examples/`
- `scripts/`

---

<sub>이 README와 비교 그림은 저장소 루트에서 <code>python tools/before-after/build.py 2d-visual-system</code>로 다시 만듭니다. 예제를 고친 뒤 실행하세요. 위 출력은 실제 실행 결과입니다.</sub>
