---
name: audio-plugin-dsp
description: 오디오 플러그인(VST3, ARA, AU, CLAP)이나 DSP 코드(필터, 다이내믹스, 새추레이션, 피치·타임)를 만들거나 고칠 때 사용. 오디오 스레드 규칙(할당·락·입출력 금지), 파라미터 스무딩, 지연 보고, 샘플레이트·블록 크기와 무관한 결과를 지키고, rt_lint.py로 콜백 코드를, dsp_check.py로 시험 신호를 렌더한 결과(null·지연·무음·블록 크기·샘플레이트·바이패스·지퍼)를 검사한다.
license: MIT
---

# Audio Plugin DSP

플러그인은 남의 프로젝트 안에서 돈다. 호스트가 어떤 샘플레이트, 어떤 블록 크기, 어떤 순서로 불러도 **같은 소리를 내고, 오디오 스레드를 막지 않고, 지연을 정확히 말해야** 한다.

**고정할 것**: 오디오 스레드 규칙, 보고하는 지연과 실제 지연의 일치, 샘플레이트·블록 크기 불변, 바이패스 투명성, 무음 입력 → 무음 출력.
**변수로 둘 것**: 알고리즘, 계수 값, 음색, UI, 내부 버퍼 크기.

## 1. 오디오 스레드 규칙 (processBlock / process 안)

| 금지 | 대신 |
|---|---|
| 메모리 할당(`new`, `std::vector` 생성, `push_back`, `resize`, `juce::String`) | `prepareToPlay`/`setupProcessing`에서 최대 블록 크기만큼 미리 잡는다 |
| 락(`mutex`, `lock_guard`, `CriticalSection`) | `std::atomic`, 락 없는 FIFO(`juce::AbstractFifo`), 두 버퍼 교체 |
| 입출력(`DBG`, `printf`, 파일, 네트워크) | 미터 값은 atomic에 쓰고 UI 타이머가 읽는다 |
| 예외, 대기(`sleep`) | 오류 상태를 플래그로 남기고 UI 스레드에서 처리 |

- 파라미터는 UI 스레드가 쓰고 오디오 스레드가 읽는다: `std::atomic<float>`(JUCE `getRawParameterValue`) 또는 VST3 `IParameterChanges`의 샘플 위치 값을 쓴다.
- 서브노멀(아주 작은 부동소수점)은 x86에서 CPU를 수십 배 쓴다: 콜백 첫 줄에 `juce::ScopedNoDenormals`(또는 FTZ/DAZ), 피드백 상태는 작으면 0으로.

## 2. 소리가 호스트 설정과 무관해야 한다

| 규칙 | 흔한 실수 |
|---|---|
| **계수는 샘플레이트에서 계산** (`a = 1 − exp(−2π·fc/sr)`, 필터는 bilinear + prewarp) | 44.1 kHz에서 맞춘 숫자를 그대로 써서 96 kHz에서 음색이 바뀜 |
| **상태는 블록을 넘어 이어진다** | 블록마다 필터 상태를 0으로: 블록 경계마다 클릭, 블록 크기에 따라 소리가 다름 |
| **파라미터는 샘플 단위로 미끄러진다** (10~50ms, `SmoothedValue`) | 블록마다 한 번 바꿔 지퍼 노이즈 |
| **지연을 정확히 보고** (`setLatencySamples`, VST3 `getLatencySamples`) | 룩어헤드·오버샘플링·FFT 지연을 0으로 보고해 다른 트랙과 어긋남 |
| **바이패스도 같은 지연을 지난다** | 바이패스만 지연 없이 통과시켜, 켜고 끌 때 위상이 튐 |
| **무음 입력 → 무음 출력** | 비대칭 새추레이션의 DC, 꺼지지 않는 디더, 자기 발진 |
| **DC를 만들면 막는다** (5 Hz 안팎 1차 고역 통과) | 비대칭 곡선의 DC가 다음 플러그인의 헤드룸을 먹음 |

## 3. ARA (VocalTuner 같은 편집형 플러그인)

- 분석(피치 검출, 음절 나누기)은 ARA 문서 컨트롤러의 **별도 스레드**에서. 재생 렌더러(`ARAPlaybackRenderer`)는 1절 규칙을 그대로 지킨다.
- 편집 결과는 문서에 저장되고, 같은 문서를 다시 열면 같은 소리가 나야 한다(재현성). 분석 결과가 바뀌면 문서 버전을 올린다.
- 재생 렌더러는 호스트가 요청한 구간만 그린다. 구간 경계(블록 경계와 같다)에서 상태가 끊기지 않게 한다.
- 프로젝트 전용 규칙은 `vocaltuner-editing-principles`, 결과물 검증은 `vocaltuner-audio-verification`이 이어서 한다.

## 4. 절차

1. `prepareToPlay`/`setupProcessing`에서 할 일(메모리, 계수, 스무더 초기화, 지연 보고)과 콜백에서 할 일을 나눈다.
2. 콜백을 쓰고 `rt_lint.py`로 검사한다.
3. 시험 신호를 만든다: `dsp_check.py gen signals/`.
4. 플러그인으로 렌더한다. DAW에서 각 신호를 트랙에 놓고 **오프라인 렌더**, 또는 직접 만든 호스트 하네스(JUCE `AudioPluginHost`, VST3 `validator`, 파이썬 `pedalboard` 등)로.
   - `renders/bs64/<rate>/`, `renders/bs512/<rate>/`: 같은 설정, 블록 크기만 다르게(DAW의 버퍼 크기 설정)
   - `renders/bypass/<rate>/`: 바이패스를 켜고
   - `automation.wav`: 렌더하는 동안 파라미터 하나를 최소 → 최대 → 최소로 움직인다(오토메이션 레인)
   - 보고하는 지연은 `--reported-latency N` 또는 `renders/latency.json`(`{"44100": 64, ...}`)
5. `dsp_check.py analyze signals/ renders/`가 exit 0이 될 때까지 고친다.
6. 배포 전에는 [pluginval](https://github.com/Tracktion/pluginval)(엄격도 5 이상)과 VST3 SDK `validator`도 돌린다.

## 5. 의도 이탈 제거

- **받는 그대로**: 받는 사람은 코드가 아니라 **DAW에서 듣는 소리**를 받는다. 검사가 통과해도 실제 DAW(Studio One 등)에서 44.1·48·96 kHz, 버퍼 64·1024로 재생하고, 오토메이션을 움직이고, 바이패스를 켜고 끄며 직접 듣는다.
- 요청에 없던 음색 변화(바이패스가 아닌데 조용히 들어간 EQ, 자동 게인)는 이탈이다. 만든 사람이 의도한 것만 남긴다.
- 한 검사가 다른 문제에 가려질 수 있다: 블록 크기 문제가 있으면 지퍼 검사는 측정할 수 없다고 표시된다. 위에서부터 고치고 다시 돌린다.
- 사람이 먼저 찾은 소리 문제(특정 호스트에서만 나는 클릭 등)는 그 조건을 재현하는 시험 신호나 렌더 설정을 `dsp_check.py`에 더한다.

## 6. 검사

```bash
python scripts/rt_lint.py <소스 폴더 | 파일> [--callback 함수이름]
python scripts/dsp_check.py gen <signals> [--rates 44100,48000,96000] [--sec 1.0]
python scripts/dsp_check.py analyze <signals> <renders> [--reported-latency N]
```

| 항목 | 도구 | 판정 |
|---|---|---|
| 콜백 안의 할당, 락, 입출력, 예외, 대기 (불리는 함수 2단계까지) | rt_lint | FAIL |
| 서브노멀 처리 없음, 스무더 없음, 지연을 만드는데 보고 없음, atomic 아닌 공유 변수 | rt_lint | WARN |
| 렌더 누락, NaN·Inf | dsp_check | FAIL |
| 측정 지연 ≠ 보고 지연(1샘플 초과) | dsp_check | FAIL |
| 무음 입력에 -120 dBFS 넘는 출력 | dsp_check | FAIL |
| 블록 크기에 따라 결과가 다름(-90 dB 초과) | dsp_check | FAIL |
| 샘플레이트에 따라 1 kHz 이득 0.5 dB, 대역 응답 1 dB 넘게 다름 | dsp_check | FAIL |
| 바이패스가 입력과 null 안 됨(-100 dB 초과), 바이패스 지연 ≠ 처리 지연 | dsp_check | FAIL |
| 오토메이션 중 4 kHz 위 에너지가 고정 설정보다 20 dB 넘게 증가(클릭) | dsp_check | FAIL |
| 0 dBFS 초과, DC -60 dBFS 초과, 꼬리가 1초 뒤에도 -100 dBFS 위, 서브노멀 출력, 경계값 근처 | dsp_check | WARN |

`scripts/wavio.py`는 `dsp_check.py`가 쓰는 WAV 읽기·쓰기 도우미다(numpy만 필요).

지퍼 검사는 같은 톤을 고정 설정으로 렌더한 것과 비교하므로, 플러그인의 고조파(새추레이션)는 걸리지 않고 파라미터 계단에서 생긴 클릭만 남는다.
