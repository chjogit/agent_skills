# precise-editing

Clarity-focused editing for text, video, and multimedia. Prioritize rhythm, purposeful cuts, and removal of anything that does not serve the message.

## 적용 전 / 후

<picture>
  <source media="(max-width: 700px)" srcset="docs/compare-narrow.png">
  <img src="docs/compare-wide.png" width="100%" alt="precise-editing 적용 전과 후 비교. 아래에 같은 내용을 글로 적었습니다.">
</picture>

**같은 요청:** 우주물리 쇼츠(60초, 세로)에 자막을 달아 줘.

### 적용 전: 말을 그대로 옮긴 자막

한 줄에 52자, 0.4초짜리 자막, 겹치는 시간, 영상이 끝난 뒤에 나오는 마지막 자막.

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

### 적용 후: 읽히는 속도로 나눈 자막

세로 화면에 맞게 한 줄 18자 이하, 쉼표와 문장 단위로 끊고, 2.4초 이상 보여 준다.

예제: [`examples/after/shorts.srt`](examples/after/shorts.srt)

```console
$ python3 scripts/check_srt.py examples/after/shorts.srt --video-duration 60 --max-chars 18
cues: 5, errors: 0, warnings: 0
```

→ exit **0**

### 달라진 점

- 오류 5건(겹침, 너무 짧음, 줄 길이, 영상 밖)에서 0건이 되었다.
- 자막 하나가 말 한 덩어리만 담는다. 줄바꿈은 쉼표나 문장 끝에서만 일어난다.

### 직접 비교하기

저장소 루트에서:

```bash
cd skills/edit/precise-editing
python3 scripts/check_srt.py examples/before/shorts.srt --video-duration 60 --max-chars 18
python3 scripts/check_srt.py examples/after/shorts.srt --video-duration 60 --max-chars 18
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
