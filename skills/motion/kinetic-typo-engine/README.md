# kinetic-typo-engine

i2nutypo 키네틱 타이포그라피 엔진(가사 표기·테마·모션·렌더·내보내기)을 읽고 고치거나 확장할 때 사용. 모든 값을 시간의 순수 함수로 두어 미리보기와 내보내기가 같게 하고, check_engine.py로 렌더 경로의 비결정 코드·금지 기능·MOTIONS 배열 중간 삽입을 막은 뒤 typecheck·lint·test·build를 돌린다.

## 적용 전 / 후

<picture>
  <source media="(max-width: 700px)" srcset="docs/compare-narrow.png">
  <img src="docs/compare-wide.png" width="100%" alt="kinetic-typo-engine 적용 전과 후 비교. 아래에 같은 내용을 글로 적었습니다.">
</picture>

**같은 요청:** 가사 단어가 박자마다 살짝 흔들리게 해 줘.

### 적용 전: 렌더할 때마다 달라지는 코드

Math.random과 Date.now로 흔들림을 만들어, 같은 곡을 두 번 렌더하면 프레임이 다르다. 박자마다 효과음도 넣었다(엔진 금지 기능).

예제: [`examples/before/src/render.ts`](examples/before/src/render.ts)

```console
$ python3 scripts/check_engine.py examples/before
MOTIONS: 2 entries
[FAIL] nondeterministic: src/render.ts:5  return { x: Math.random() * 8 - 4, y: Math.random() * 8 - 4 };
[FAIL] nondeterministic: src/render.ts:9  return Date.now();
[FAIL] sound effect: src/render.ts:13  playSfx("whoosh"); // sfx on every beat
result: FAIL (headless frame check is still manual)
```

→ exit **1**

### 적용 후: 시드로 재현되는 코드

곡 시드와 단어 번호로 만든 의사 난수, 시간은 프레임 번호에서 계산한다. 효과음은 뺐다.

예제: [`examples/after/src/render.ts`](examples/after/src/render.ts)

```console
$ python3 scripts/check_engine.py examples/after
MOTIONS: 2 entries
result: PASS (headless frame check is still manual)
```

→ exit **0**

### 달라진 점

- 같은 곡, 같은 프레임이면 언제 렌더해도 같은 그림이 나온다.
- 비결정 코드 2건과 금지 기능 1건이 0건이 되었다.
- MOTIONS 배열은 뒤에 추가만 한다. git이 있으면 HEAD와 비교한다.

### 직접 비교하기

저장소 루트에서:

```bash
cd skills/motion/kinetic-typo-engine
python3 scripts/check_engine.py examples/before
python3 scripts/check_engine.py examples/after
```

## 설치

```bash
npx skills add chjogit/agent_skills --skill kinetic-typo-engine
```

`-g`를 붙이면 모든 프로젝트에 설치됩니다. 폴더 전체(SKILL.md, scripts/, examples/)가 복사되어 검사 코드를 바로 쓸 수 있습니다.
Node가 없으면 이 폴더(`kinetic-typo-engine/`)를 `~/.claude/skills/` (모든 프로젝트) 또는 `.claude/skills/` (한 프로젝트)에 복사합니다.

## 구성

- `SKILL.md`
- `docs/`
- `examples/`
- `scripts/`

---

<sub>이 README와 비교 그림은 저장소 루트에서 <code>python tools/before-after/build.py kinetic-typo-engine</code>로 다시 만듭니다. 예제를 고친 뒤 실행하세요. 위 출력은 실제 실행 결과입니다.</sub>
