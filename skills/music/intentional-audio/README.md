# intentional-audio

믹스·마스터·플러그인 데모 음원·영상 사운드를 만들 때 사용. 모든 소리가 감정·정보·속도 중 하나에 쓰이게 하고, 대사 > 음악 > 효과음 위계를 지킨 뒤, loudness.py로 라우드니스·트루피크·곡 간 차이를, ducking.py로 대사 아래 음악의 간격과 더킹을 검사한다.

## 적용 전 / 후

<picture>
  <source media="(max-width: 700px)" srcset="docs/compare-narrow.png">
  <img src="docs/compare-wide.png" width="100%" alt="intentional-audio 적용 전과 후 비교. 아래에 같은 내용을 글로 적었습니다.">
</picture>

**같은 요청:** 데모 음원 두 개를 쇼츠용으로 마스터링하고, 내레이션 아래에 음악을 깔아 줘.

### 적용 전: 곡마다 따로 맞춘 음량

A는 -6.6 LUFS로 눌러 담아 피크가 0 dB에 붙었고, B는 -21.5 LUFS로 작다. 이어 들으면 15 LU 차이가 난다. 내레이션 아래 음악은 한 음량으로 깔려 말할 때도 내려가지 않는다.

예제: [`examples/before/demo-a.flac`](examples/before/demo-a.flac), [`examples/before/demo-b.flac`](examples/before/demo-b.flac), [`examples/stems/voice.flac`](examples/stems/voice.flac), [`examples/before/stems/music-bed.flac`](examples/before/stems/music-bed.flac)

```console
$ python3 scripts/loudness.py examples/before
file                                        LUFS     TP   LRA  result
demo-a.flac                                 -6.6   -0.1   0.0  FAIL target -14.0±1.0, TP>-1.0
demo-b.flac                                -21.5  -10.1   0.0  FAIL target -14.0±1.0
spread: 14.9 LU (FAIL > 1.0)
```

→ exit **1**

```console
$ python3 scripts/ducking.py --dialogue examples/stems/voice.flac --music examples/before/stems/music-bed.flac
frames: 80 (100 ms), speech: 59, pauses with music: 18
gap (dialogue − music) under speech: median 4.6 LU, min -9.4 LU, 100% of speech frames under 10 LU
[FAIL] hierarchy: music sits only 4.6 LU under the voice (need ≥ 10)
music: -19.8 LUFS between phrases, -19.9 LUFS under speech → duck 0.1 LU
[FAIL] ducking: music drops only 0.1 LU when someone talks (need ≥ 4)
result: FAIL (2 fail, 0 warn)
```

→ exit **1**

### 적용 후: 목표 하나에 맞춘 음량

둘 다 -14 LUFS, 트루피크 -1 dBTP 아래로 맞췄다. 쇼츠·스트리밍 기준이다. 음악은 6 dB 낮추고 내레이션을 키로 사이드체인 컴프레션을 걸었다.

예제: [`examples/after/demo-a.flac`](examples/after/demo-a.flac), [`examples/after/demo-b.flac`](examples/after/demo-b.flac), [`examples/stems/voice.flac`](examples/stems/voice.flac), [`examples/after/stems/music-bed.flac`](examples/after/stems/music-bed.flac)

```console
$ python3 scripts/loudness.py examples/after
file                                        LUFS     TP   LRA  result
demo-a.flac                                -14.0   -7.5   0.1  ok
demo-b.flac                                -14.0   -2.7   0.0  ok
spread: 0.0 LU (ok)
```

→ exit **0**

```console
$ python3 scripts/ducking.py --dialogue examples/stems/voice.flac --music examples/after/stems/music-bed.flac
frames: 77 (100 ms), speech: 59, pauses with music: 15
gap (dialogue − music) under speech: median 25.3 LU, min 0.1 LU, 8% of speech frames under 10 LU
music: -26.3 LUFS between phrases, -40.3 LUFS under speech → duck 14.0 LU
result: PASS (0 fail, 0 warn)
```

→ exit **0**

### 달라진 점

- 두 곡의 음량 차이가 14.9 LU에서 0.0 LU로 줄었다.
- A의 트루피크가 -0.1에서 -7.5 dBTP로 내려가 플랫폼 변환 뒤 찌그러지지 않는다.
- 말하는 동안 음악이 대사보다 4.6 LU 아래에서 25.3 LU 아래로 내려갔다.
- 말이 나오면 음악이 0.1 LU가 아니라 14.0 LU 내려간다.

### 직접 비교하기

저장소 루트에서:

```bash
cd skills/music/intentional-audio
python3 scripts/loudness.py examples/before
python3 scripts/ducking.py --dialogue examples/stems/voice.flac --music examples/before/stems/music-bed.flac
python3 scripts/loudness.py examples/after
python3 scripts/ducking.py --dialogue examples/stems/voice.flac --music examples/after/stems/music-bed.flac
```

## 설치

```bash
npx skills add chjogit/agent_skills --skill intentional-audio
```

`-g`를 붙이면 모든 프로젝트에 설치됩니다. 폴더 전체(SKILL.md, scripts/, examples/)가 복사되어 검사 코드를 바로 쓸 수 있습니다.
Node가 없으면 이 폴더(`intentional-audio/`)를 `~/.claude/skills/` (모든 프로젝트) 또는 `.claude/skills/` (한 프로젝트)에 복사합니다.

## 구성

- `SKILL.md`
- `docs/`
- `examples/`
- `scripts/`

---

<sub>이 README와 비교 그림은 저장소 루트에서 <code>python tools/before-after/build.py intentional-audio</code>로 다시 만듭니다. 예제를 고친 뒤 실행하세요. 위 출력은 실제 실행 결과입니다.</sub>
