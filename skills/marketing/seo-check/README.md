# seo-check

판매 페이지·랜딩·블로그 글을 배포하기 전에, 검색 결과와 AI 답변(ChatGPT·Perplexity·AI Overviews)에 제대로 잡히는지 확인할 때 사용. 제목·설명 길이, h1 하나, lang, noindex, 구조화 데이터(JSON-LD), 이미지 alt, 공유 카드, 첫 문단의 답 먼저를 seo_check.py로 검사한다.

## 적용 전 / 후

<picture>
  <source media="(max-width: 700px)" srcset="docs/compare-narrow.png">
  <img src="docs/compare-wide.png" width="100%" alt="seo-check 적용 전과 후 비교. 아래에 같은 내용을 글로 적었습니다.">
</picture>

**같은 요청:** VocalTuner 판매 페이지 배포 전에 검색에 잘 잡히는지 봐 줘.

### 적용 전: 사람 눈에만 맞춘 페이지

제목은 'Home', 설명 없음, h1 두 개, 검색 차단(noindex)이 켜진 채다. 구조화 데이터는 쉼표 하나 때문에 읽히지 않는다.

예제: [`examples/before/index.html`](examples/before/index.html)

```console
$ python3 scripts/seo_check.py examples/before/index.html
[FAIL] examples/before/index.html  title 4  description 0  h1 2  jsonld 1  lead 30w/140c
  FAIL title width 4 (keep 10-60): Home
  FAIL no meta description
  FAIL 2 <h1> (need exactly 1)
  FAIL <html> has no lang
  FAIL robots noindex is on
  FAIL JSON-LD #1 does not parse: Illegal trailing comma before end of object
  FAIL 1 <img> without alt: screen.png
  WARN no canonical link
  WARN missing og:title, og:description, og:image, twitter:card
  WARN heading jumps h1 -> h4 at '가격'
  WARN vague link text '여기' -> download.html
1 page(s), 1 FAIL
```

→ exit **1**

### 적용 후: 검색 결과 한 줄에 답이 보이는 페이지

제목과 첫 문단이 '무엇이고 누구를 위한 것인지'에 답한다. 구조화 데이터는 페이지에 있는 사실(가격, 운영체제)만 적었다.

예제: [`examples/after/index.html`](examples/after/index.html)

```console
$ python3 scripts/seo_check.py examples/after/index.html
[PASS] examples/after/index.html  title 47  description 108  h1 1  jsonld 1  lead 11w/59c
1 page(s), 0 FAIL
```

→ exit **0**

### 달라진 점

- FAIL 7개(제목, 설명, h1 두 개, lang, noindex, JSON-LD 오류, alt)를 모두 고쳤다.
- 제목 'Home'(폭 4)을 무엇인지 말하는 제목(폭 47)으로 바꿨다.
- 첫 문단을 140자에서 59자로 줄여, 무엇이고 무엇을 바꾸지 않는지 먼저 말한다.
- '여기' 링크를 'Windows용 14일 체험판 받기'로 바꿨다.

### 직접 비교하기

저장소 루트에서:

```bash
cd skills/marketing/seo-check
python3 scripts/seo_check.py examples/before/index.html
python3 scripts/seo_check.py examples/after/index.html
```

## 설치

```bash
npx skills add chjogit/agent_skills --skill seo-check
```

`-g`를 붙이면 모든 프로젝트에 설치됩니다. 폴더 전체(SKILL.md, scripts/, examples/)가 복사되어 검사 코드를 바로 쓸 수 있습니다.
Node가 없으면 이 폴더(`seo-check/`)를 `~/.claude/skills/` (모든 프로젝트) 또는 `.claude/skills/` (한 프로젝트)에 복사합니다.

## 구성

- `SKILL.md`
- `docs/`
- `examples/`
- `scripts/`

---

<sub>이 README와 비교 그림은 저장소 루트에서 <code>python tools/before-after/build.py seo-check</code>로 다시 만듭니다. 예제를 고친 뒤 실행하세요. 위 출력은 실제 실행 결과입니다.</sub>
