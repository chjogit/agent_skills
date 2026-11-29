# KIC 분석 시스템 구조

```mermaid
flowchart TD
  user[투자 담당자] --> web[웹 앱]
  web --> api[API]
  api --> queue[(작업 큐)]
  queue --> worker[수집 워커]
  worker --> ext[외부 시세 API]
  worker --> db[(Neon DB)]
  api --> store{저장 방식}
  store --> db
  api --> llm[LLM]
  llm --> rag[(문서 색인)]
```
