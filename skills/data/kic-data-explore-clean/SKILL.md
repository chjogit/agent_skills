---
name: kic-data-explore-clean
description: KIC Neon 데이터(core·rag·ops)를 탐색·분석하거나, 수집 데이터의 결측치·이상값 처리와 JSON 필드→DB 컬럼 정리(단위·필수 필드·가드)를 설계·수정할 때 사용.
license: MIT
---

# KIC 데이터 탐색·분석·결측치·컬럼 정리

KOSPI 200 금융 리서치 에이전트가 읽는 Neon 데이터를 들여다보고, 비어 있거나 잘못된 값을 어떻게 다루는지 정하고, 원천 필드를 DB 컬럼으로 정리하는 절차다.

## 핵심 원칙
- **숫자를 만들지 않는다.** 값이 없으면 None(NULL) + note.
- 잘못된 값이 정상 값을 덮어쓰지 않게 한다.
- 탐색은 읽기 전용 + SELECT 만. 보고 시 “DB 직접 조회” vs “코드·문서 기준”을 명시.

## 주요 영역
- 데이터 탐색 (DATA_MAP, status CLI, 자주 쓰는 쿼리)
- 신선도 판정 (FRESH_DAYS)
- 결측치 처리 규칙 (파서 가드, 필수 필드, 범위 밖 값, TTM 연속성 등)
- 컬럼 정리 (원천 필드 → DB 컬럼 흐름표, 단위 미지 시 *_raw, 출처 태그)
- 검증과 보고 (테스트 먼저, 정상 공백과 결함 구분)

## 실행할 코드 (읽기 전용)
경로는 이 스킬 폴더 기준이다. `DATABASE_URL`(Neon 연결 문자열)이 필요하다. `pip install "psycopg[binary]"`

```bash
python scripts/kic_profile.py profile core.<table> --date-col <날짜컬럼> --fresh-days 3
python scripts/kic_profile.py query "SELECT ... " --limit 50
```
- `profile`: 행 수, 컬럼별 결측 수·비율(전부 비었거나 50% 이상이면 표시), 날짜 컬럼 기준 신선도(FRESH/STALE).
- `query`: SELECT·WITH 한 문장만 받는다. 세션 자체를 READ ONLY로 열어서 쓰기 명령은 DB에서도 거부된다. 타임아웃 30초.
- 출력에 `[DB 직접 조회]`가 붙는다. 보고할 때 이 표시를 그대로 옮겨 "코드·문서 기준"과 구분한다.
- 결측을 발견해도 값을 채우지 않는다. 정상 공백(상장 전 기간, 해당 없음)인지 결함인지 먼저 구분한다.
