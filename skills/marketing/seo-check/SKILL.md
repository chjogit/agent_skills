---
name: seo-check
description: 판매 페이지·랜딩·블로그 글을 배포하기 전에, 검색 결과와 AI 답변(ChatGPT·Perplexity·AI Overviews)에 제대로 잡히는지 확인할 때 사용. 제목·설명 길이, h1 하나, lang, noindex, 구조화 데이터(JSON-LD), 이미지 alt, 공유 카드, 첫 문단의 답 먼저를 seo_check.py로 검사한다.
license: MIT
---

# SEO Check

검색과 AI 답변은 페이지를 사람보다 먼저 읽는다. 그 독자가 **무엇을 파는 페이지인지 첫 줄에서 알 수 있게** 만드는 것이 이 스킬의 일이다. 순위를 속이는 기술이 아니라 읽히는 구조를 다룬다.
카피 자체(과장, 가짜 긴급함)는 `clear-marketing`, 화면 디자인은 `anti-ui-slop-pro`가 맡는다. 아이디어 출처: coreyhaines31/marketingskills의 seo-audit·ai-seo·programmatic-seo(MIT). 코드와 문장은 이 저장소에서 새로 썼다.

**고정할 것**: 페이지마다 제목·설명 하나(다른 페이지와 겹치지 않게), h1 하나, `lang`, 실제와 같은 구조화 데이터, 첫 문단에 답(무엇이고 누구를 위한 것인지).
**변수로 둘 것**: 키워드 선택, 구조화 데이터 종류(SoftwareApplication, Product, FAQPage, Article), 공유 이미지, 사이트 수준 파일(robots.txt, sitemap.xml, llms.txt) 유무.

## 절차

1. **검색할 사람의 질문을 적는다**: 이 페이지가 답해야 할 질문 하나(예: "음색 안 바뀌는 보컬 튜닝 플러그인"). 제목과 첫 문단이 그 질문에 답하게 쓴다.
2. **머리 부분을 채운다**: title(한글 기준 약 30자), description(약 80자), canonical(절대 주소), og·twitter 카드, `<html lang>`.
3. **구조화 데이터**: 페이지에 실제로 있는 사실만 JSON-LD로 적는다(가격, 운영체제, 평점은 실제 값일 때만). 없는 리뷰·평점을 넣지 않는다.
4. **본문 구조**: h1 하나, h2·h3 순서대로, 이미지마다 alt(장식이면 `alt=""`), 링크 글자는 행동을 말한다("여기" 대신 "Windows용 체험판 받기").
5. **검사**: 빌드된 HTML에 `seo_check.py`가 exit 0. 사이트 폴더 전체를 주면 페이지끼리 겹치는 제목·설명도 잡는다.

## 의도 이탈 제거

- **받는 그대로**: 사람이 받는 것은 HTML 소스가 아니라 **검색 결과 한 줄과 공유 카드**다. 제목이 잘리지 않는지, 설명이 페이지 내용과 같은지, 공유 이미지가 실제로 열리는지 본다. 배포 전이면 빌드 폴더로, 배포 후면 실제 주소의 HTML로 검사한다.
- 구조화 데이터에 페이지에 없는 값(지어낸 평점, 다른 가격)이 들어갔으면 이탈이다. `→ 없앰`.
- 키워드를 늘어놓아 문장이 어색해졌으면 이탈이다. 사람이 읽는 문장이 먼저다.
- 사람이 먼저 찾은 문제(예: 공유 카드에 다른 페이지 이미지)는 검사 항목으로 더한다.

## 검사

경로는 이 스킬 폴더 기준이다.

```bash
python scripts/seo_check.py <page.html | 빌드 폴더>
```

| 항목 | 판정 |
|---|---|
| title 없음·길이 밖(10~60, 한글 2칸), description 없음·길이 밖(50~160) | FAIL |
| h1이 1개가 아님, `<html lang>` 없음, robots noindex | FAIL |
| JSON-LD 문법 오류, @context·@type 없음 | FAIL |
| alt 없는 이미지 | FAIL |
| canonical 없음·상대 주소, og·twitter 카드 빠짐, JSON-LD 없음 | WARN |
| 제목 단계 건너뜀(h2→h4), h1 뒤 첫 문단 60단어·160자 초과 | WARN |
| "여기·더보기" 같은 링크 글자, 없는 파일로 가는 내부 링크 | WARN |
| (폴더) 페이지끼리 같은 제목·설명, robots.txt·sitemap.xml·llms.txt 없음 | WARN |
