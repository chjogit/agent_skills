# Progress

## Task Contract
- Goal: BISTUSSHOP 판매 페이지 첫 화면에서 VocalTuner를 받는 사람을 늘린다
- Constraints: 사실·가격·기능 문구는 바꾸지 않는다. 외부 폰트 2개까지
- Deliverable: index.html, DESIGN-CONTRACT.md, shots/ (4개 폭 스크린샷)
- 고정할 것: 주요 행동(릴리스 받기) 하나, 시맨틱 색 토큰 이름, 대비 4.5:1
- 변수로 둘 것: 브랜드 색상(H), 서체, 히어로 이미지
- Done when:
  - [x] `python scripts/ui_gate.py index.html` exit 0
  - [ ] `python scripts/render.py index.html` exit 0 (1440 / 1024 / 768 / 390)
  - [ ] 히어로 1280x800 첫 화면 안에 제목과 버튼
- 막히면: 멈추고 이 파일 '열린 위험'에 기록

## 현재 단계
T2: 정적 게이트 통과, 4개 폭 렌더 검사 중

## 결정과 이유
- 보라 그라데이션 제거: 업종 기본값과 겹쳐서 기억에 안 남음

## 열린 위험
- 390 폭에서 버튼 줄바꿈 확인 필요

## 다음 행동
- render.py 실행 후 390 폭 줄바꿈 수정
