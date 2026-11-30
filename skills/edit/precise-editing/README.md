# precise-editing

영상·쇼츠·글을 편집하거나 자막을 달고 업로드 전에 점검할 때 사용. 메시지에 보탬이 안 되는 것은 자르고, 리듬과 읽기 속도를 맞추고, check_video.py로 화면비·길이·라우드니스·무음을, check_srt.py로 자막 겹침·속도·줄 길이를, check_safe_zone.py로 쇼츠 플레이어 UI에 가리는 자막을 검사한다.

## 적용 전 / 후

<picture>
  <source media="(max-width: 700px)" srcset="docs/compare-narrow.png">
  <img src="docs/compare-wide.png" width="100%" alt="precise-editing 적용 전과 후 비교. 아래에 같은 내용을 글로 적었습니다.">
</picture>

**같은 요청:** 우주물리 쇼츠(60초, 세로)에 자막을 달아 줘.

### 적용 전: 말을 그대로 옮긴 자막

한 줄에 52자, 0.4초짜리 자막, 겹치는 시간, 영상이 끝난 뒤에 나오는 마지막 자막. 위치도 화면 맨 아래(여백 60px)라 쇼츠 플레이어의 제목·진행 막대에 가린다.

예제: [`examples/before/shorts.srt`](examples/before/shorts.srt)

```console
$ python3 scripts/check_srt.py examples/before/shorts.srt --video-duration 60 --max-chars 18
[ERROR] #1 0.00s  too fast to read (19.0 cps > 17)
[ERROR] #1 0.00s  line too long (51 > 18): 블랙홀 근처에서는 시간이 느리게 흐른…
[ERROR] #2 2.00s  overlaps previous cue by 0.10s
[WARN]  #2 2.00s  too short (0.40s)
[WARN]  #3 2.40s  too long (8.60s)
[ERROR] #3 2.40s  line too long (52 > 18): 아인슈타인의 일반상대성이론에 따르면 …
[ERROR] #4 58.50s  ends after video (63.00s > 60.00s)
cues: 4, errors: 5, warnings: 2
```

→ exit **1**

```console
$ python3 scripts/check_safe_zone.py examples/before/shorts.ass
frame 1080x1920; covered: top 12%, bottom 22%, right 14% from 35% down
[FAIL] #1 0:00:00.00  y 1706–1860, x 185–895  under bottom UI: 블랙홀 옆에서는 / 시간이 느리게 흐릅니다
[FAIL] #2 0:00:02.40  y 1706–1860, x 345–735  under bottom UI: 이유는 하나, / 중력입니다
[FAIL] #3 0:00:04.80  y 1706–1860, x 249–831  under bottom UI: 무거운 물체 주변은 / 시공간이 휘어지고
[FAIL] #4 0:00:07.60  y 1706–1860, x 313–767  under bottom UI: 그 안의 시계는 / 느리게 갑니다
[FAIL] #5 0:00:56.00  y 1706–1860, x 380–700  under bottom UI: 다음 편은 / 웜홀입니다
cues: 5, covered: 5
```

→ exit **1**

### 적용 후: 읽히는 속도로 나눈 자막

세로 화면에 맞게 한 줄 18자 이하, 쉼표와 문장 단위로 끊고, 2.4초 이상 보여 준다. 아래 여백을 560px로 올려 플레이어 UI 위에 둔다.

예제: [`examples/after/shorts.srt`](examples/after/shorts.srt)

```console
$ python3 scripts/check_srt.py examples/after/shorts.srt --video-duration 60 --max-chars 18
cues: 5, errors: 0, warnings: 0
```

→ exit **0**

```console
$ python3 scripts/check_safe_zone.py examples/after/shorts.ass
frame 1080x1920; covered: top 12%, bottom 22%, right 14% from 35% down
cues: 5, covered: 0
```

→ exit **0**

```console
$ python3 scripts/clip_plan.py examples/clips/after.json --srt examples/clips/source.srt
clips: 3, 101 s of 135 s source  result: PASS (0 fail, 0 warn)
```

→ exit **0**

```console
$ python3 scripts/ff.py selftest
-- cut
$ ffmpeg -hide_banner -n -i clip.mp4 -ss 0.5 -to 2.5 -c:v libx264 -crf 18 -c:a aac cut.mp4
out cut.mp4: 2.0 s  640x360  30.0 fps  h264/aac
-- fit
$ ffmpeg -hide_banner -n -i clip.mp4 -filter_complex 'split[a][b];[a]scale=360:640:force_original_aspect_ratio=increase,crop=360:640,boxblur=20[bg];[b]scale=360:640:force_original_aspect_ratio=decrease[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2,setsar=1' -c:v libx264 -crf 18 -c:a copy v.mp4
out v.mp4: 3.0 s  360x640  30.0 fps  h264/aac
-- loudnorm
$ ffmpeg -hide_banner -n -i clip.mp4 -c:v copy -af loudnorm=I=-14.0:TP=-1.0:LRA=11:measured_I=-41.81:measured_TP=-37.27:measured_LRA=0.10:measured_thresh=-51.81:offset=0.00:linear=true -ar 48000 -c:a aac loud.mp4
out loud.mp4: 3.01 s  640x360  30.0 fps  h264/aac
loudness -41.81 -> -14.00 LUFS (target -14.0), true peak -7.54 dBTP
-- burn
$ ffmpeg -hide_banner -n -i clip.mp4 -vf "subtitles='s.srt':force_style='FontSize=56,MarginV=160,Outline=2'" -c:v libx264 -crf 18 -c:a copy cap.mp4
out cap.mp4: 3.0 s  640x360  30.0 fps  h264/aac
-- thumb
$ ffmpeg -hide_banner -n -ss 1.5 -i clip.mp4 -frames:v 1 -vf scale=320:180 -q:v 2 thumb.jpg
out thumb.jpg: 0.04 s  320x180  25.0 fps  mjpeg/None
-- refuses to write over its input
refused
selftest: PASS
```

→ exit **0**

### 달라진 점

- 오류 5건(겹침, 너무 짧음, 줄 길이, 영상 밖)에서 0건이 되었다.
- 자막 하나가 말 한 덩어리만 담는다. 줄바꿈은 쉼표나 문장 끝에서만 일어난다.
- 플레이어 UI에 가리는 자막이 5개에서 0개가 되었다.
- 편집은 ff.py로: 자르기·9:16 맞추기·-14 LUFS·자막 굽기를 3초 시험 영상에서 돌려 결과 길이·크기·라우드니스를 다시 잰다.
- 긴 강연에서 쇼츠 3개를 뽑는 계획을 clip_plan.py가 자르기 전에 확인한다: 자막 경계 컷, 첫 3초 훅, 썸네일, 플랫폼별 글 한도, 출처 줄. examples/clips/before.json은 12건 FAIL이다.

### 직접 비교하기

저장소 루트에서:

```bash
cd skills/edit/precise-editing
python3 scripts/check_srt.py examples/before/shorts.srt --video-duration 60 --max-chars 18
python3 scripts/check_safe_zone.py examples/before/shorts.ass
python3 scripts/check_srt.py examples/after/shorts.srt --video-duration 60 --max-chars 18
python3 scripts/check_safe_zone.py examples/after/shorts.ass
python3 scripts/clip_plan.py examples/clips/after.json --srt examples/clips/source.srt
python3 scripts/ff.py selftest
```

## 설치

```bash
npx skills add chjogit/agent_skills --skill precise-editing
```

`-g`를 붙이면 모든 프로젝트에 설치됩니다. 폴더 전체(SKILL.md, scripts/, examples/)가 복사되어 검사 코드를 바로 쓸 수 있습니다.
Node가 없으면 이 폴더(`precise-editing/`)를 `~/.claude/skills/` (모든 프로젝트) 또는 `.claude/skills/` (한 프로젝트)에 복사합니다.

## 구성

- `SKILL.md`
- `docs/`
- `examples/`
- `scripts/`

---

<sub>이 README와 비교 그림은 저장소 루트에서 <code>python tools/before-after/build.py precise-editing</code>로 다시 만듭니다. 예제를 고친 뒤 실행하세요. 위 출력은 실제 실행 결과입니다.</sub>
