# source-research

시장·기술·경쟁사·트렌드를 조사해 메모나 보고서로 남길 때 사용("요즘 뭐가 많이 쓰여?", "최근 30일 동향 정리해줘"). 1차 출처를 먼저 찾고, 숫자가 든 주장마다 날짜 있는 출처를 붙이고, sources_check.py로 출처 없는 숫자, 정의 안 된 참조, 기간 밖 출처, 한 사이트 쏠림을 검사한다.

## 적용 전 / 후

<picture>
  <source media="(max-width: 700px)" srcset="docs/compare-narrow.png">
  <img src="docs/compare-wide.png" width="100%" alt="source-research 적용 전과 후 비교. 아래에 같은 내용을 글로 적었습니다.">
</picture>

**같은 요청:** 요즘 많이 쓰는 에이전트 스킬이 뭔지 조사해서 메모로 남겨 줘.

### 적용 전: 기억에서 꺼낸 숫자

숫자는 그럴듯하지만 어디서 왔는지 없다. '전문가들은', '알려져 있다'로 근거를 대신했다.

예제: [`examples/before/note.md`](examples/before/note.md)

```console
$ python3 scripts/sources_check.py examples/before/note.md
claims with numbers 4, uncited 4, sources 0, citations 0, sites 0
[FAIL] line 3: number without a source: 가장 많이 설치된 스킬 모음은 obra/superpowers로 44만 회가 넘는다.
[FAIL] line 4: number without a source: 프론트엔드 디자인 스킬은 68만 회 설치로 분야 1위다.
[FAIL] line 6: number without a source: 한 달 사이 GitHub 별 증가 상위 10개 중 3개가 디자인 스킬이다.
[FAIL] line 7: number without a source: 스킬 본문은 5,000토큰 이하로 쓰는 것이 좋다고 알려져 있다.
[WARN] line 5: vague attribution without a source: 전문가들은 디자인 계열 스킬이 앞으로 더 커질 것이라고 본다.
[WARN] line 7: vague attribution without a source: 스킬 본문은 5,000토큰 이하로 쓰는 것이 좋다고 알려져 있다.
[WARN] 0 different sites (want 3+): none
result: FAIL (4 fail, 3 warn)
```

→ exit **1**

### 적용 후: 숫자마다 다시 열어 볼 수 있는 메모

주장마다 [n], 출처마다 URL과 날짜. 출처 없는 전망은 쓰지 않는다고 적었다. 60일 기간 안의 출처만 썼다.

예제: [`examples/after/note.md`](examples/after/note.md)

```console
$ python3 scripts/sources_check.py examples/after/note.md --window 60 --today 2026-11-29
claims with numbers 4, uncited 0, sources 3, citations 4, sites 3, window 60 d to 2026-11-29
result: PASS (0 fail, 0 warn)
```

→ exit **0**

### 달라진 점

- 출처 없는 숫자 4개가 0개로 줄었다. 숫자는 출처에 적힌 값(442,000회, 686.9K)으로 바꿨다.
- '전문가들은 … 볼 것'이라는 전망은 출처가 없어 뺐다.
- 출처 3개, 사이트 3곳, 모두 기준일로부터 60일 안이다.

### 직접 비교하기

저장소 루트에서:

```bash
cd skills/research/source-research
python3 scripts/sources_check.py examples/before/note.md
python3 scripts/sources_check.py examples/after/note.md --window 60 --today 2026-11-29
```

## 설치

```bash
npx skills add chjogit/agent_skills --skill source-research
```

`-g`를 붙이면 모든 프로젝트에 설치됩니다. 폴더 전체(SKILL.md, scripts/, examples/)가 복사되어 검사 코드를 바로 쓸 수 있습니다.
Node가 없으면 이 폴더(`source-research/`)를 `~/.claude/skills/` (모든 프로젝트) 또는 `.claude/skills/` (한 프로젝트)에 복사합니다.

## 구성

- `SKILL.md`
- `docs/`
- `examples/`
- `scripts/`

---

<sub>이 README와 비교 그림은 저장소 루트에서 <code>python tools/before-after/build.py source-research</code>로 다시 만듭니다. 예제를 고친 뒤 실행하세요. 위 출력은 실제 실행 결과입니다.</sub>
