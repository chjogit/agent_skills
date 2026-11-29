---
name: intentional-audio
description: Purposeful sound design and music. Every sound must support emotion, information, or pacing. Avoid generic library tracks and unnecessary effects.
license: MIT
---

# Intentional Audio

## Principles
- Sound serves the content, not the other way around.
- Clear hierarchy (dialogue > music > effects).
- Avoid generic “epic” or “uplifting” tracks without specific intent.
- Consistent loudness and dynamics.
- Silence is a valid choice.

## 실행할 코드
경로는 이 스킬 폴더 기준이다. 믹스·마스터·스템을 내보낸 뒤 실행한다. ffmpeg가 필요하다.

```bash
python scripts/loudness.py <file|folder> [...] [--target -14] [--tol 1] [--max-tp -1] [--max-spread 1]
```
- 파일별 통합 라우드니스(LUFS), 트루피크, LRA를 재고 목표값과 비교한다. 여러 파일이면 가장 큰 곡과 작은 곡의 차이(spread)도 본다. 앨범·플레이리스트 일관성 확인용이다.
- 목표값: 스트리밍·쇼츠 -14, 팟캐스트 -16, 방송 -23. 플러그인 데모 음원은 비교 공정성을 위해 전후 파일을 같은 LUFS로 맞춘다.
- Studio One에서 내보낸 WAV를 그대로 넣으면 된다.
