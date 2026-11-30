# deck-craft

발표 자료·PPT·슬라이드·피치덱·보고 덱·학회 발표를 기획하거나 만들거나 고칠 때 사용("PPT 만들어줘", "덱 구조 잡아줘", "슬라이드 리뷰해줘"). 목적(결정 요청·근거 발표·이야기)과 밀도를 정하고, 근거 노트(출처·위치·확신도) → SCQA·피라미드로 한 줄 답 → 행동 제목만으로 읽히는 고스트 덱 → 장마다 증거 그림과 이름 붙은 레이아웃 → anti-ui-slop-pro 규칙으로 디자인한 뒤, deck_plan.py로 기획을, deck_check.py로 만든 HTML·PPTX를 검사한다.

## 적용 전 / 후

<picture>
  <source media="(max-width: 700px)" srcset="docs/compare-narrow.png">
  <img src="docs/compare-wide.png" width="100%" alt="deck-craft 적용 전과 후 비교. 아래에 같은 내용을 글로 적었습니다.">
</picture>

**같은 요청:** 운영위원회에 2호점 출점을 제안하는 PPT를 만들어 줘.

### 적용 전: 주제 제목과 근거 없는 숫자로 만든 덱

목차 → 시장 현황 → 재무 계획 → 감사합니다. 제목이 주장을 하지 않고, 숫자에 출처가 없고, 무엇을 결정해 달라는지 없다. 화면은 보라 그라디언트에 16:10, 글자가 장 밖으로 넘친다.

예제: [`examples/before/deck.md`](examples/before/deck.md), [`examples/before/deck.html`](examples/before/deck.html)

```console
$ python3 scripts/deck_plan.py examples/before/deck.md
ghost deck (titles only):
   1. 목차
   2. 시장 현황
   3. 재무 계획
   4. 시장 현황
   5. 감사합니다
[WARN] slide 2 '시장 현황': exhibit 'pie' does not show 'trend' (use area, big-number, column, line)
[FAIL] front matter: no 'ask:'
[FAIL] no governing message ('지배 메시지: one sentence answer')
[FAIL] [S9] locator '내부 데이터' does not say where (page, sheet and cells, row, URL section)
[FAIL] slide 1 '목차': layout 'agenda' is not in the list (appendix, ask, big-number, chart-focus, chart-notes, conclusions, cover, exec-summary, image-caption, matrix-2x2, process-flow, quote, references, section, table, three-stat, timeline, two-column-compare)
[FAIL] slide 1 '목차': topic label, not a claim: write the takeaway as a sentence
[FAIL] slide 1 '목차': no '- exhibit:' (the one picture that proves the title, or 'none')
[FAIL] slide 2 '시장 현황': topic label, not a claim: write the takeaway as a sentence
[FAIL] slide 2 '시장 현황': pie with 9 slices: use a sorted bar
[FAIL] slide 2 '시장 현황': 4 bullets, speaking deck allows 3: split the slide
[FAIL] slide 2 '시장 현황': number without a source: '성수 유동 인구 30% 증가' (add [S#])
[FAIL] slide 2 '시장 현황': number without a source: '경쟁 카페 2곳' (add [S#])
[FAIL] slide 2 '시장 현황': number without a source: '대기 시간 40분' (add [S#])
[FAIL] slide 2 '시장 현황': number without a source: '고객 만족도 4.8점' (add [S#])
[FAIL] slide 3 '재무 계획': topic label, not a claim: write the takeaway as a sentence
[FAIL] slide 3 '재무 계획': no '- exhibit:' (the one picture that proves the title, or 'none')
[FAIL] slide 3 '재무 계획': number without a source: '첫해 매출 6억 원' (add [S#])
[FAIL] slide 4 '시장 현황': topic label, not a claim: write the takeaway as a sentence
[FAIL] slide 5 '감사합니다': no '- exhibit:' (the one picture that proves the title, or 'none')
[FAIL] slide 4: same title as slide 2
[FAIL] last slide '감사합니다': end on the ask, not thanks or Q&A
[FAIL] business deck: no exec-summary in the first two slides (answer first)
slides: 5 (+0 appendix), sources: 1, mode business/speaking  result: FAIL (21 fail, 1 warn)
```

→ exit **1**

```console
$ python3 scripts/deck_check.py examples/before/deck.html --plan examples/before/deck.md
[WARN] slide 1: 4 label(s) on a background image or gradient: contrast not measured, check by eye
[WARN] slide 2: 8 label(s) on a background image or gradient: contrast not measured, check by eye
[WARN] slide 3: 2 label(s) on a background image or gradient: contrast not measured, check by eye
[WARN] slide 4: 2 label(s) on a background image or gradient: contrast not measured, check by eye
[FAIL] slide 1: not 16:9 (1920x1200)
[FAIL] slide 2: not 16:9 (1920x1200)
[FAIL] slide 2: 1 overlapping text: 시장 현황 / 🔥 HOT
[FAIL] slide 2: 1 text under 24px / 12pt: 출처: 내부 자료 (18px)
[FAIL] slide 2: 47 words, a speaking deck allows 45: split it
[FAIL] slide 3: not 16:9 (1920x1200)
[FAIL] slide 3: 1 outside the slide: 첫해 매출 6억 원, 회수 기간 14개월, 투자금 4억 원, 영업
[FAIL] slide 3: 1 contrast below 4.5:1 (3:1 large): 가정은 부록 참고 (1.24:1)
[FAIL] slide 4: not 16:9 (1920x1200)
[FAIL] slide 4: 1 text under 24px / 12pt: Q&A (18px)
[FAIL] last slide '감사합니다': end on the ask or conclusions, not thanks or Q&A
[FAIL] 4 slides built, the plan has 5
[FAIL] slide 4: title '감사합니다' differs from the plan '시장 현황'
deck.html: 4 slides, speaking, accents 2  result: FAIL (13 fail, 4 warn)
```

→ exit **1**

### 적용 후: 답부터 말하고 요청으로 끝나는 덱

근거 노트 → 한 줄 답 → 제목만 읽어도 이어지는 고스트 덱 → 장마다 그림 하나. 숫자마다 근거 번호가 있고, 마지막 장은 결정할 것이다. HTML과 PPTX 둘 다 같은 계획과 맞는지 검사한다.

예제: [`examples/after/deck.md`](examples/after/deck.md), [`examples/after/deck.html`](examples/after/deck.html)

```console
$ python3 scripts/deck_plan.py examples/after/deck.md
ghost deck (titles only):
  answer: 성수에 2호점을 내면 대기 손님을 잡고 14개월 안에 투자금을 회수한다.
   1. 성수 2호점은 14개월 안에 투자금 4억 원을 회수한다
   2. 주말 대기 때문에 매달 손님 1,200명을 놓친다
   3. 성수 유동 인구는 2년 사이 30% 늘었고 같은 가격대 카페는 두 곳뿐이다
   4. 첫해 매출 6억 원이면 14개월 만에 회수한다
   5. 1호점을 넓히는 안은 공사 중 3개월 매출을 잃어 더 늦다
   6. 12월 15일에 출점 예산 4억 원을 승인해 주십시오
   7. (appendix) 매출 가정은 1호점 첫해 실적의 90%로 잡았다
slides: 6 (+1 appendix), sources: 6, mode business/speaking  result: PASS (0 fail, 0 warn)
```

→ exit **0**

```console
$ python3 scripts/deck_check.py examples/after/deck.html --plan examples/after/deck.md
deck.html: 7 slides, speaking, accents 1  result: PASS (0 fail, 0 warn)
```

→ exit **0**

```console
$ python3 scripts/deck_check.py examples/after/deck.pptx --plan examples/after/deck.md
deck.pptx: 7 slides, speaking, accents 0  result: PASS (0 fail, 0 warn)
```

→ exit **0**

### 달라진 점

- 제목이 주제 라벨 4개에서 주장 7개가 되었다. 제목만 읽어도 '회수 14개월 → 이유 둘 → 대안보다 빠름 → 승인 요청'으로 이어진다.
- 근거 없는 숫자 5개가 0개가 되었다. 근거 6개 모두 위치와 확신도가 있다.
- '감사합니다'로 끝나던 덱이 결정할 것(예산 4억 원, 12월 15일)으로 끝난다.
- 16:9, 글자 24px 이상, 대비, 장 밖으로 나가는 글, 계획과 같은 제목을 HTML과 PPTX에서 모두 확인한다.

### 직접 비교하기

저장소 루트에서:

```bash
cd skills/slides/deck-craft
python3 scripts/deck_plan.py examples/before/deck.md
python3 scripts/deck_check.py examples/before/deck.html --plan examples/before/deck.md
python3 scripts/deck_plan.py examples/after/deck.md
python3 scripts/deck_check.py examples/after/deck.html --plan examples/after/deck.md
python3 scripts/deck_check.py examples/after/deck.pptx --plan examples/after/deck.md
```

## 설치

```bash
npx skills add chjogit/agent_skills --skill deck-craft
```

`-g`를 붙이면 모든 프로젝트에 설치됩니다. 폴더 전체(SKILL.md, scripts/, examples/)가 복사되어 검사 코드를 바로 쓸 수 있습니다.
Node가 없으면 이 폴더(`deck-craft/`)를 `~/.claude/skills/` (모든 프로젝트) 또는 `.claude/skills/` (한 프로젝트)에 복사합니다.

## 구성

- `NOTICE.md`
- `SKILL.md`
- `docs/`
- `examples/`
- `references/`
- `scripts/`

---

<sub>이 README와 비교 그림은 저장소 루트에서 <code>python tools/before-after/build.py deck-craft</code>로 다시 만듭니다. 예제를 고친 뒤 실행하세요. 위 출력은 실제 실행 결과입니다.</sub>
