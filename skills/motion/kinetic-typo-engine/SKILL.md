---
name: kinetic-typo-engine
description: i2nutypo 키네틱 타이포그라피 엔진(가사 표기·테마·모션·렌더·내보내기)을 읽고 고치거나 확장할 때 사용.
license: MIT
---

# 키네틱 타이포그라피 엔진

노래 + 가사 → 브라우저에서 프레임을 그려 가사 영상과 자막을 만드는 엔진.
모든 값은 시간의 순수 함수 (미리보기 = 내보내기).

## 절대 하지 말 것
- 레퍼런스 영상 제목·제작자 이름 노출
- 보컬로이드 스타일 추가
- 효과음 기능 되살리기
- LLM API 연결 / 서버 업로드
- 가사에 표시하지 않은 단어 자동 강조
- 렌더 경로에서 Math.random / Date.now
- MOTIONS 배열 중간 삽입 (끝에만 추가)

## 핵심
- lyricsText가 원천, lines는 파생값
- 테마 23종 + 모션 스타일 4종 + 줄 모션
- 결정성, 해상도 독립, 4색 팔레트 파생
- 강조는 * 와 ! 만
- 검증: typecheck + lint + test + build + 헤드리스 프레임 확인

## 실행할 코드
경로는 이 스킬 폴더 기준이다. 엔진 코드를 고친 뒤, 커밋 전에 저장소 루트를 넘겨 실행한다.

```bash
python scripts/check_engine.py <repo_dir> [--src src] --verify
```
- 렌더 코드의 `Math.random` / `Date.now` / `performance.now` / `new Date()`, LLM API 호출, 서버 업로드, 보컬로이드 스타일, 효과음 코드를 찾는다(테스트 파일 제외).
- `MOTIONS` 배열이 git HEAD와 비교해 **끝에만** 추가됐는지 확인한다.
- `--verify`: package.json에 있는 typecheck → lint → test → build를 차례로 실행한다.
- 헤드리스 프레임 확인과 가사 자동 강조 여부는 직접 확인한다.
