# explainable-architecture

시스템 구조도·아키텍처 설계도·데이터 흐름도를 그리거나 고칠 때, 또는 설계 결정을 문서로 남길 때 사용. C4식 3계층(맥락 → 컨테이너 → 컴포넌트)으로 나누고, 화살표마다 흐름·방향·동기/비동기·실패 처리를 적고, 분기점마다 ADR(문제/선택/버린 대안)을 붙인 뒤 arch_lint.py로 검사한다.

## 적용 전 / 후

<picture>
  <source media="(max-width: 700px)" srcset="docs/compare-narrow.png">
  <img src="docs/compare-wide.png" width="100%" alt="explainable-architecture 적용 전과 후 비교. 아래에 같은 내용을 글로 적었습니다.">
</picture>

**같은 요청:** KIC 분석 시스템의 구조도를 그려 줘.

### 적용 전: 선만 이은 한 장짜리 도면

사람부터 DB까지 한 장에 다 넣었다. 화살표에 라벨이 없고, '저장 방식' 분기의 이유가 남아 있지 않다.

예제: [`examples/before/design.md`](examples/before/design.md)

```console
$ python3 scripts/arch_lint.py examples/before/design.md
[WARN] no context-level diagram: start with system context (users, this system, external systems)
[FAIL] examples/before/design.md:3: no '%% level: context|container|component' (one diagram = one level)
[FAIL] examples/before/design.md:3: arrow 투자 담당자 → 웹 앱 has no label (what flows?)
[FAIL] examples/before/design.md:3: arrow 웹 앱 → API has no label (what flows?)
[FAIL] examples/before/design.md:3: arrow API → 작업 큐 has no label (what flows?)
[FAIL] examples/before/design.md:3: arrow 작업 큐 → 수집 워커 has no label (what flows?)
[FAIL] examples/before/design.md:3: arrow 수집 워커 → 외부 시세 API has no label (what flows?)
[FAIL] examples/before/design.md:3: arrow 수집 워커 → Neon DB has no label (what flows?)
[FAIL] examples/before/design.md:3: arrow API → 저장 방식 has no label (what flows?)
[FAIL] examples/before/design.md:3: arrow 저장 방식 → Neon DB has no label (what flows?)
[FAIL] examples/before/design.md:3: arrow API → LLM has no label (what flows?)
[FAIL] examples/before/design.md:3: arrow LLM → 문서 색인 has no label (what flows?)
[FAIL] examples/before/design.md:3: decision '저장 방식' has no ADR number (ADR-0001 in the label or '%% adr: ADR-0001 for store')
diagrams: 1, levels: []  result: FAIL (12 fail, 1 warn)
```

→ exit **1**

### 적용 후: 계층을 나누고 이유를 붙인 도면

맥락 도면과 컨테이너 도면을 나눴다. 화살표마다 무엇이, 동기인지 비동기인지, 실패하면 어떻게 하는지 적었다. 분기점에는 ADR이 붙어 있다.

예제: [`examples/after/design.md`](examples/after/design.md), [`examples/after/docs/adr/ADR-0001-storage.md`](examples/after/docs/adr/ADR-0001-storage.md)

```console
$ python3 scripts/arch_lint.py examples/after/design.md
diagrams: 2, levels: ['container', 'context']  result: PASS (0 fail, 0 warn)
```

→ exit **0**

```console
$ python3 scripts/svg_check.py examples/html/after.html
examples/html/after.html: 1 svg, 15 labels, accents 1  result: PASS (0 fail, 0 warn)
```

→ exit **0**

### 달라진 점

- 한 장 11개 상자에서, 맥락 3개와 컨테이너 6개 두 장으로 나눴다.
- 라벨 없는 화살표 10개가 모두 '무엇 / 동기·비동기 / 실패 처리'를 말한다.
- '왜 Postgres인가'에 ADR-0001이 답한다. 버린 대안 두 개와 이유까지 남았다.
- 슬라이드용 한 파일 HTML 도면도 svg_check.py가 밝은 판과 어두운 판에서 대비, 라벨 겹침, 외부 파일을 확인한다. 망가뜨린 examples/html/before.html은 7건 FAIL이다.

### 직접 비교하기

저장소 루트에서:

```bash
cd skills/dev/explainable-architecture
python3 scripts/arch_lint.py examples/before/design.md
python3 scripts/arch_lint.py examples/after/design.md
python3 scripts/svg_check.py examples/html/after.html
```

## 설치

```bash
npx skills add chjogit/agent_skills --skill explainable-architecture
```

`-g`를 붙이면 모든 프로젝트에 설치됩니다. 폴더 전체(SKILL.md, scripts/, examples/)가 복사되어 검사 코드를 바로 쓸 수 있습니다.
Node가 없으면 이 폴더(`explainable-architecture/`)를 `~/.claude/skills/` (모든 프로젝트) 또는 `.claude/skills/` (한 프로젝트)에 복사합니다.

## 구성

- `SKILL.md`
- `docs/`
- `examples/`
- `references/`
- `scripts/`

---

<sub>이 README와 비교 그림은 저장소 루트에서 <code>python tools/before-after/build.py explainable-architecture</code>로 다시 만듭니다. 예제를 고친 뒤 실행하세요. 위 출력은 실제 실행 결과입니다.</sub>
