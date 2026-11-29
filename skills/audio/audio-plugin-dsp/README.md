# audio-plugin-dsp

오디오 플러그인(VST3, ARA, AU, CLAP)이나 DSP 코드(필터, 다이내믹스, 새추레이션, 피치·타임)를 만들거나 고칠 때 사용. 오디오 스레드 규칙(할당·락·입출력 금지), 파라미터 스무딩, 지연 보고, 샘플레이트·블록 크기와 무관한 결과를 지키고, rt_lint.py로 콜백 코드를, dsp_check.py로 시험 신호를 렌더한 결과(null·지연·무음·블록 크기·샘플레이트·바이패스·지퍼)를 검사한다.

## 적용 전 / 후

<picture>
  <source media="(max-width: 700px)" srcset="docs/compare-narrow.png">
  <img src="docs/compare-wide.png" width="100%" alt="audio-plugin-dsp 적용 전과 후 비교. 아래에 같은 내용을 글로 적었습니다.">
</picture>

**같은 요청:** 드라이브, 톤, 출력 게인, 64샘플 룩어헤드가 있는 새추레이터 플러그인을 만들어 줘.

### 적용 전: 흔한 방식으로 만든 처리 코드

콜백 안에서 벡터를 만들고 락을 잡고 로그를 찍는다. 필터 상태를 블록마다 0으로, 계수는 고정, 지연은 0으로 보고한다. 같은 설계의 파이썬 참조 구현으로 시험 신호를 실제로 렌더했다.

예제: [`examples/before/PluginProcessor.cpp`](examples/before/PluginProcessor.cpp)

```console
$ python3 scripts/rt_lint.py examples/before/PluginProcessor.cpp
callbacks: examples/before/PluginProcessor.cpp:4 processBlock()
[WARN] examples/before/PluginProcessor.cpp:4 processBlock(): smoothing: parameters read (2x) but no smoother in the project; automation will click
[WARN] denormal: no flush-to-zero / ScopedNoDenormals anywhere; reverb and filter tails will spike the CPU
[WARN] latency: lookahead / delay / FFT / oversampling in the code but no latency reported to the host
[FAIL] examples/before/PluginProcessor.cpp:7 processBlock(): lock: const std::lock_guard<std::mutex> guard (stateMutex);
[FAIL] examples/before/PluginProcessor.cpp:10 processBlock(): alloc: std::vector<float> lookahead (n + 64);
[FAIL] examples/before/PluginProcessor.cpp:22 processBlock(): alloc: lookahead.push_back (x[i]);
[FAIL] examples/before/PluginProcessor.cpp:31 processBlock(): io: DBG ("clipping at block " << blockCount);
result: FAIL (4 fail, 3 warn)
```

→ exit **1**

```console
$ python3 scripts/dsp_check.py gen examples/signals --sec 0.5 > /dev/null && python3 examples/render.py before examples/signals examples/renders-before > /dev/null && python3 scripts/dsp_check.py analyze examples/signals examples/renders-before
main render: bs64   labels: ['bs512', 'bs64', 'bypass']
  rate  latency  gain@1k   silence     tail  zipper+ denormal
 44100       64  +5.15dB   -20dBFS    -20dB     +2dB        0
 48000       64  +5.21dB   -20dBFS    -20dB     +1dB        0
 96000       64  +5.45dB   -20dBFS    -20dB     +1dB        0
block size bs64 vs bs512: worst residual 3dB (44100/sweep)
bypass 44100: latency 0, null residual silent (sweep)
bypass 48000: latency 0, null residual silent (sweep)
bypass 96000: latency 0, null residual silent (sweep)
[WARN] dc: 44100 Hz output DC offset -21 dBFS
[WARN] tail: 44100 Hz still -20 dBFS 1 s after the input stopped
[WARN] dc: 48000 Hz output DC offset -21 dBFS
[WARN] tail: 48000 Hz still -20 dBFS 1 s after the input stopped
[WARN] dc: 96000 Hz output DC offset -21 dBFS
[WARN] tail: 96000 Hz still -20 dBFS 1 s after the input stopped
[WARN] sample-rate: 1 kHz gain differs 0.30 dB across rates
[WARN] sample-rate: 1000 Hz response differs 0.25 dB across rates
[WARN] zipper: not measurable yet; the steady render already has block-boundary discontinuities. Re-run after fixing block-size
[FAIL] latency: 44100 Hz measures 64 samples, plugin reports 0; the host will misalign tracks
[FAIL] silence: 44100 Hz silence in gives -20 dBFS out (noise, dither on silence or self-oscillation)
[FAIL] latency: 48000 Hz measures 64 samples, plugin reports 0; the host will misalign tracks
[FAIL] silence: 48000 Hz silence in gives -20 dBFS out (noise, dither on silence or self-oscillation)
[FAIL] latency: 96000 Hz measures 64 samples, plugin reports 0; the host will misalign tracks
[FAIL] silence: 96000 Hz silence in gives -20 dBFS out (noise, dither on silence or self-oscillation)
[FAIL] sample-rate: 5000 Hz response differs 3.3 dB across rates {44100: 0.2, 48000: 0.7, 96000: 3.5} (coefficients not derived from the sample rate?)
[FAIL] sample-rate: 10000 Hz response differs 4.6 dB across rates {44100: -4.0, 48000: -3.5, 96000: 0.6} (coefficients not derived from the sample rate?)
[FAIL] block-size: bs64 and bs512 differ by 3 dB at 44100/sweep (state reset or per-block processing)
[FAIL] bypass: 44100 Hz bypass latency 0 differs from processed latency 64 (clicks and phase jumps when toggling)
[FAIL] bypass: 48000 Hz bypass latency 0 differs from processed latency 64 (clicks and phase jumps when toggling)
[FAIL] bypass: 96000 Hz bypass latency 0 differs from processed latency 64 (clicks and phase jumps when toggling)
result: FAIL (12 fail, 9 warn)
```

→ exit **1**

### 적용 후: 오디오 스레드 규칙과 호스트 불변을 지킨 코드

메모리·계수·지연 보고는 prepareToPlay에서, 콜백은 ScopedNoDenormals와 atomic 파라미터, 20ms 게인 스무딩, 블록을 넘는 필터 상태, DC 차단. 바이패스도 같은 지연을 지난다.

예제: [`examples/after/PluginProcessor.cpp`](examples/after/PluginProcessor.cpp)

```console
$ python3 scripts/rt_lint.py examples/after/PluginProcessor.cpp
callbacks: examples/after/PluginProcessor.cpp:20 processBlock()
result: PASS (0 fail, 0 warn)
```

→ exit **0**

```console
$ python3 examples/render.py after examples/signals examples/renders-after > /dev/null && python3 scripts/dsp_check.py analyze examples/signals examples/renders-after
main render: bs64   labels: ['bs512', 'bs64', 'bypass']
  rate  latency  gain@1k   silence     tail  zipper+ denormal
 44100       64  +5.38dB    silent   -112dB     +0dB        0
 48000       64  +5.38dB    silent   -116dB     +1dB        0
 96000       64  +5.37dB    silent   -113dB     +1dB        0
block size bs64 vs bs512: worst residual silent (96000/tail)
bypass 44100: latency 64, null residual silent (sweep)
bypass 48000: latency 64, null residual silent (sweep)
bypass 96000: latency 64, null residual silent (sweep)
[WARN] sample-rate: 10000 Hz response differs 0.56 dB across rates
result: PASS (0 fail, 1 warn)
```

→ exit **0**

### 달라진 점

- 콜백 안의 락, 할당 2곳, 콘솔 출력이 사라졌다(rt_lint FAIL 4 → 0).
- 측정 지연 64샘플과 보고 지연이 같아졌고, 바이패스도 64샘플을 지나 켜고 꺼도 위상이 튀지 않는다.
- 무음 입력에서 -20 dBFS가 나오던 DC가 사라져 무음이 무음으로 나온다.
- 블록 크기(64·512)와 샘플레이트(44100·48000·96000 Hz)를 바꿔도 같은 소리가 난다. 5 kHz 응답 차이 3.3 dB가 기준 안으로 들어왔다.
- 자동화 클릭(지퍼)은 고치기 전에는 블록 경계 클릭에 가려 잴 수 없다고 표시된다. 고친 뒤에는 고정 설정 대비 1 dB 이내다.

### 직접 비교하기

저장소 루트에서:

```bash
cd skills/audio/audio-plugin-dsp
python3 scripts/rt_lint.py examples/before/PluginProcessor.cpp
python3 scripts/dsp_check.py gen examples/signals --sec 0.5 > /dev/null && python3 examples/render.py before examples/signals examples/renders-before > /dev/null && python3 scripts/dsp_check.py analyze examples/signals examples/renders-before
python3 scripts/rt_lint.py examples/after/PluginProcessor.cpp
python3 examples/render.py after examples/signals examples/renders-after > /dev/null && python3 scripts/dsp_check.py analyze examples/signals examples/renders-after
```

## 설치

```bash
npx skills add chjogit/agent_skills --skill audio-plugin-dsp
```

`-g`를 붙이면 모든 프로젝트에 설치됩니다. 폴더 전체(SKILL.md, scripts/, examples/)가 복사되어 검사 코드를 바로 쓸 수 있습니다.
Node가 없으면 이 폴더(`audio-plugin-dsp/`)를 `~/.claude/skills/` (모든 프로젝트) 또는 `.claude/skills/` (한 프로젝트)에 복사합니다.

## 구성

- `SKILL.md`
- `docs/`
- `examples/`
- `scripts/`

---

<sub>이 README와 비교 그림은 저장소 루트에서 <code>python tools/before-after/build.py audio-plugin-dsp</code>로 다시 만듭니다. 예제를 고친 뒤 실행하세요. 위 출력은 실제 실행 결과입니다.</sub>
