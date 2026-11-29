# VocalTuner 라이선스 페이지: 티켓

## T1 구매 메일로 키 조회 (API + 화면 한 줄)
- 막힘: 없음
- 조건: 1
- 확인: `pytest tests/test_license.py::test_lookup`

## T2 구매 기록 없음 안내
- 막힘: T1
- 조건: 3
- 확인: 없는 메일 입력 시 "구매 기록이 없습니다"와 문의 링크 표시 (`tests/test_license.py::test_unknown_email`)

## T3 PC 해제
- 막힘: T1
- 조건: 2
- 확인: `pytest tests/test_license.py::test_release`
