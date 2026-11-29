# KIC 분석 시스템 구조

## 1. 시스템 맥락

```mermaid
%% level: context
flowchart TD
  user[투자 담당자] -->|분석 요청 → 리포트| sys[KIC 분석 시스템]
  sys -->|시세 조회 / 실패: 마지막 값 + 경고| ext[외부 시세 API]
```

## 2. 컨테이너

```mermaid
%% level: container
flowchart TD
  web[웹 앱] -->|분석 요청 / 동기 / 실패: 오류 화면| api[API]
  api -->|수집 작업 등록 / 비동기 / 실패: 재시도 3회 후 DLQ| queue[(작업 큐)]
  queue -->|작업 / 비동기 / 실패: DLQ| worker[수집 워커]
  worker -->|정규화된 시세 / 동기 / 실패: 롤백| db[(Neon DB)]
  api -->|저장 방식 / 동기| store{ADR-0001 저장 방식}
  store -->|정형 시계열 / 동기| db
```
