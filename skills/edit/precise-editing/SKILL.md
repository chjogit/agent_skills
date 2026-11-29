---
name: precise-editing
description: Clarity-focused editing for text, video, and multimedia. Prioritize rhythm, purposeful cuts, and removal of anything that does not serve the message.
license: MIT
---

# Precise Editing

## Principles
- Cut anything that does not advance the message.
- Respect rhythm and pacing.
- Technical quality (audio levels, color consistency) is non-negotiable.
- Subtitles and graphics must be readable and timed correctly.
- Prefer hard cuts over decorative transitions unless the transition has meaning.

## 실행할 코드
경로는 이 스킬 폴더 기준이다. 영상을 내보낸 뒤, 업로드 전에 실행한다. ffmpeg가 필요하다.

```bash
python scripts/check_video.py <video.mp4> [--aspect 9:16] [--max-sec 60] [--target -14]
python scripts/check_srt.py <subs.srt> --video-duration <초> [--max-cps 17] [--max-chars 18]
```
- `check_video`: 화면비, 프레임레이트, 길이 제한, 오디오 유무, 라우드니스(쇼츠 기본 -14 LUFS ±1), 트루피크(-1 dBTP 이하), 앞뒤 0.5초 넘는 무음.
- `check_srt`: 자막 겹침, 너무 짧거나 긴 자막, 읽기 속도(초당 글자 수), 줄 길이·줄 수, 영상 끝을 넘는 자막. 세로 쇼츠는 `--max-chars 16~20`을 쓴다.
- 둘 다 exit 0이어야 완료다. 리듬·컷 판단은 코드로 대신할 수 없으니 직접 본다.
