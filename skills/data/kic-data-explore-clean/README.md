# kic-data-explore-clean

KIC Neon 데이터(core·rag·ops)를 탐색·분석하거나, 수집 데이터의 결측치·이상값 처리와 JSON 필드→DB 컬럼 정리(단위·필수 필드·가드)를 설계·수정할 때 사용. 숫자를 만들지 않고, 읽기 전용으로 조회하고, kic_profile.py로 테이블별 결측 비율과 신선도를 잰다.

## 적용 전 / 후

<picture>
  <source media="(max-width: 700px)" srcset="docs/compare-narrow.png">
  <img src="docs/compare-wide.png" width="100%" alt="kic-data-explore-clean 적용 전과 후 비교. 아래에 같은 내용을 글로 적었습니다.">
</picture>

**같은 요청:** 수집한 종목 지표 JSON을 DB 컬럼으로 옮겨 줘.

### 적용 전: 빈 값을 0으로 채우는 파서

숫자가 아니면 0.0을 넣는다. PER 0은 '아주 싼 종목'으로 읽히고, ROE 1240%처럼 말이 안 되는 값은 그대로 들어간다.

예제: [`examples/before/parse.py`](examples/before/parse.py)

```console
$ python3 examples/before/parse.py examples/sample.json
005930  PER=13.2  ROE=8.1
000660  PER=0.0  ROE=0.0
035420  PER=0.0  ROE=1240.0
```

→ exit **0**

### 적용 후: 숫자를 만들지 않는 파서

비었거나 범위를 벗어나면 None과 이유(note)를 남긴다. 잘못된 값이 정상 값을 덮어쓰지 않는다.

예제: [`examples/after/parse.py`](examples/after/parse.py)

```console
$ python3 examples/after/parse.py examples/sample.json
005930 PER=13.2 ROE=8.1
000660 PER=None (원천 공백) ROE=None (원천 공백)
035420 PER=None (원천 공백) ROE=None (범위 밖: 1240.0 (허용 -100~100))
```

→ exit **0**

### 달라진 점

- 가짜 0.0 세 개가 None과 '원천 공백' 기록으로 바뀌었다.
- ROE 1240은 '범위 밖'으로 걸러졌다. 지표 계산과 비교군 평균을 오염시키지 않는다.
- DB 쪽 확인은 scripts/kic_profile.py(읽기 전용, DATABASE_URL 필요)로 결측 비율과 신선도를 본다.

### 직접 비교하기

저장소 루트에서:

```bash
cd skills/data/kic-data-explore-clean
python3 examples/before/parse.py examples/sample.json
python3 examples/after/parse.py examples/sample.json
```

## 설치

```bash
npx skills add chjogit/agent_skills --skill kic-data-explore-clean
```

`-g`를 붙이면 모든 프로젝트에 설치됩니다. 폴더 전체(SKILL.md, scripts/, examples/)가 복사되어 검사 코드를 바로 쓸 수 있습니다.
Node가 없으면 이 폴더(`kic-data-explore-clean/`)를 `~/.claude/skills/` (모든 프로젝트) 또는 `.claude/skills/` (한 프로젝트)에 복사합니다.

## 구성

- `SKILL.md`
- `docs/`
- `examples/`
- `scripts/`

---

<sub>이 README와 비교 그림은 저장소 루트에서 <code>python tools/before-after/build.py kic-data-explore-clean</code>로 다시 만듭니다. 예제를 고친 뒤 실행하세요. 위 출력은 실제 실행 결과입니다.</sub>
