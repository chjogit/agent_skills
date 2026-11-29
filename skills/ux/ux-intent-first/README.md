# ux-intent-first

화면 흐름, 폼, 온보딩, 설정처럼 사용자가 무언가를 해내야 하는 화면을 설계하거나 고칠 때 사용. 기능 목록이 아니라 사용자의 할 일 한 문장에서 시작해 핵심 경로의 단계를 줄이고, 모든 행동에 결과를 알려 주고, ux_flow.py로 라벨·키보드·피드백·칸 수를 실제 브라우저에서 검사한다.

## 적용 전 / 후

<picture>
  <source media="(max-width: 700px)" srcset="docs/compare-narrow.png">
  <img src="docs/compare-wide.png" width="100%" alt="ux-intent-first 적용 전과 후 비교. 아래에 같은 내용을 글로 적었습니다.">
</picture>

**같은 요청:** 플러그인 설치 문의 폼을 만들어 줘.

### 적용 전: 기능부터 나열한 폼

받을 수 있는 정보를 다 묻는다. 라벨 대신 흐린 placeholder, 동의는 한 칸에 묶고, 보낸 뒤 무슨 일이 생기는지 말하지 않는다.

예제: [`examples/before/index.html`](examples/before/index.html)

```console
$ python3 scripts/ux_flow.py examples/before/index.html
form 1: 12 field(s), submit: '제출', status region: no
[WARN] autocomplete: form 1 '성' has no autocomplete
[WARN] tap: form 1 field '성' is 40px tall
[WARN] autocomplete: form 1 '이름' has no autocomplete
[WARN] tap: form 1 field '이름' is 40px tall
[WARN] autocomplete: form 1 '이메일' has no autocomplete
[WARN] tap: form 1 field '이메일' is 40px tall
[WARN] autocomplete: form 1 '전화번호' has no autocomplete
[WARN] tap: form 1 field '전화번호' is 40px tall
[WARN] tap: form 1 field '회사명' is 40px tall
[WARN] tap: form 1 field '직함' is 40px tall
[WARN] tap: form 1 field 'select-one' is 41px tall
[WARN] tap: form 1 field '주문번호' is 40px tall
[WARN] tap: form 1 field '라이선스 키' is 40px tall
[WARN] consent: form 1 one checkbox bundles agreements: '개인정보 수집, 마케팅 수신, 제3자 제공에 모두 동의합니다'
[WARN] submit-text: form 1 '제출' does not say what happens
[WARN] tap: form 1 submit is 36px tall
[WARN] feedback: form 1 has no status region to say what happened after submitting
[FAIL] fields: form 1 asks 12 things (max 5); keep what the next step needs
[FAIL] label: form 1 field '성' has no label (placeholder only)
[FAIL] label: form 1 field '이름' has no label (placeholder only)
[FAIL] label: form 1 field '이메일' has no label (placeholder only)
[FAIL] label: form 1 field '전화번호' has no label (placeholder only)
[FAIL] label: form 1 field '회사명' has no label (placeholder only)
[FAIL] label: form 1 field '직함' has no label (placeholder only)
[FAIL] label: form 1 field 'select-one' has no label
[FAIL] label: form 1 field '주문번호' has no label (placeholder only)
[FAIL] label: form 1 field '라이선스 키' has no label (placeholder only)
[FAIL] label: form 1 field '내용' has no label (placeholder only)
[FAIL] label: form 1 field 'checkbox' has no label
result: FAIL (12 fail, 17 warn)
```

→ exit **1**

### 적용 후: 사용자의 일에서 시작한 폼

할 일은 '설치 문제를 알리고 답을 받는다' 하나. 필요한 칸 두 개, 보이는 라벨, 도움말, 보낸 뒤의 상태를 둔다.

예제: [`examples/after/index.html`](examples/after/index.html)

```console
$ python3 scripts/ux_flow.py examples/after/index.html
form 1: 2 field(s), submit: '문의 보내기', status region: yes
result: PASS (0 fail, 0 warn)
```

→ exit **0**

### 달라진 점

- 입력 칸 12개에서 2개로: 답장에 꼭 필요한 것만 묻는다.
- 라벨이 없던 칸 11개(placeholder만 있던 9개, 선택 상자와 체크박스)가 사라지고, 남은 칸은 보이는 라벨을 갖고 도움말은 aria-describedby로 연결된다.
- '제출'이 '문의 보내기'로, 묶인 동의 체크박스가 사라지고, 보낸 뒤 결과를 알리는 영역(role=status)이 생겼다.
- 폰 폭(390px)에서 칸과 버튼이 모두 44px 이상이다.

### 직접 비교하기

저장소 루트에서:

```bash
cd skills/ux/ux-intent-first
python3 scripts/ux_flow.py examples/before/index.html
python3 scripts/ux_flow.py examples/after/index.html
```

## 설치

```bash
npx skills add chjogit/agent_skills --skill ux-intent-first
```

`-g`를 붙이면 모든 프로젝트에 설치됩니다. 폴더 전체(SKILL.md, scripts/, examples/)가 복사되어 검사 코드를 바로 쓸 수 있습니다.
Node가 없으면 이 폴더(`ux-intent-first/`)를 `~/.claude/skills/` (모든 프로젝트) 또는 `.claude/skills/` (한 프로젝트)에 복사합니다.

## 구성

- `SKILL.md`
- `docs/`
- `examples/`
- `scripts/`

---

<sub>이 README와 비교 그림은 저장소 루트에서 <code>python tools/before-after/build.py ux-intent-first</code>로 다시 만듭니다. 예제를 고친 뒤 실행하세요. 위 출력은 실제 실행 결과입니다.</sub>
