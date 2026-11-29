# domain-language

프로젝트의 핵심 개념을 사람·코드·문서가 같은 말로 부르게 할 때 사용. 기획·설계 대화 중 새 용어가 나오거나, 같은 것을 여러 이름으로 부르는 게 보이거나, 에이전트 답이 장황할 때. GLOSSARY.md에 용어·정의·코드 이름·피할 말을 적고 glossary_check.py로 코드와 문서에서 피할 말을 찾는다.

## 적용 전 / 후

<picture>
  <source media="(max-width: 700px)" srcset="docs/compare-narrow.png">
  <img src="docs/compare-wide.png" width="100%" alt="domain-language 적용 전과 후 비교. 아래에 같은 내용을 글로 적었습니다.">
</picture>

**같은 요청:** VocalTuner 라이선스 안내문과 코드를 정리해 줘. 사용자들이 '등록'이랑 '인증'이 다른 건지 물어봐.

### 적용 전: 한 가지 일을 다섯 가지 말로

안내문과 코드가 같은 일을 인증, 등록, 라이선스 등록, register로 부르고, 자리는 슬롯·slot, 빼는 일은 로그아웃·반납·삭제로 부른다.

예제: [`examples/before/README.md`](examples/before/README.md), [`examples/before/src/license.py`](examples/before/src/license.py)

```console
$ python3 scripts/glossary_check.py examples/before/GLOSSARY.md examples/before
terms 3, avoided words 11, files 2
[FAIL] examples/before/README.md:3: '인증' → use '활성화'
[FAIL] examples/before/README.md:4: '등록' → use '활성화'
[FAIL] examples/before/README.md:4: '로그아웃' → use '해제'
[FAIL] examples/before/README.md:4: '슬롯' → use '좌석'
[FAIL] examples/before/README.md:5: '등록' → use '활성화'
[FAIL] examples/before/README.md:5: '라이선스 등록' → use '활성화'
[FAIL] examples/before/src/license.py:1: 'slot' → use '좌석'
[FAIL] examples/before/src/license.py:4: 'register' → use '활성화'
[FAIL] examples/before/src/license.py:5: '인증' → use '활성화'
[FAIL] examples/before/src/license.py:5: '등록' → use '활성화'
[FAIL] examples/before/src/license.py:6: 'slot' → use '좌석'
[FAIL] examples/before/src/license.py:7: '로그아웃' → use '해제'
[FAIL] examples/before/src/license.py:7: '슬롯' → use '좌석'
[FAIL] examples/before/src/license.py:11: 'remove_pc' → use '해제'
[FAIL] examples/before/src/license.py:12: '반납' → use '해제'
[FAIL] examples/before/src/license.py:12: '삭제' → use '해제'
[WARN] '활성화' is never used in the checked files
[WARN] '해제' is never used in the checked files
[WARN] '좌석' is never used in the checked files
result: FAIL (16 fail, 3 warn)
```

→ exit **1**

### 적용 후: 용어 셋, 어디서나 같은 말

활성화·해제·좌석 세 용어로 안내문, 오류 문구, 함수 이름을 맞췄다. 사용자는 이제 두 가지 일이 있는지 묻지 않아도 된다.

예제: [`examples/after/GLOSSARY.md`](examples/after/GLOSSARY.md), [`examples/after/README.md`](examples/after/README.md), [`examples/after/src/license.py`](examples/after/src/license.py)

```console
$ python3 scripts/glossary_check.py examples/after/GLOSSARY.md examples/after
terms 3, avoided words 11, files 2
result: PASS (0 fail, 0 warn)
```

→ exit **0**

### 달라진 점

- 피할 말 16곳(안내문 6, 코드 10)을 용어 세 개로 바꿨다.
- 함수 이름이 register_pc·remove_pc에서 activate·deactivate로, MAX_SLOTS가 SEATS로 바뀌었다.
- 용어집의 세 용어가 모두 안내문과 코드에서 쓰인다.

### 직접 비교하기

저장소 루트에서:

```bash
cd skills/dev/domain-language
python3 scripts/glossary_check.py examples/before/GLOSSARY.md examples/before
python3 scripts/glossary_check.py examples/after/GLOSSARY.md examples/after
```

## 설치

```bash
npx skills add chjogit/agent_skills --skill domain-language
```

`-g`를 붙이면 모든 프로젝트에 설치됩니다. 폴더 전체(SKILL.md, scripts/, examples/)가 복사되어 검사 코드를 바로 쓸 수 있습니다.
Node가 없으면 이 폴더(`domain-language/`)를 `~/.claude/skills/` (모든 프로젝트) 또는 `.claude/skills/` (한 프로젝트)에 복사합니다.

## 구성

- `SKILL.md`
- `docs/`
- `examples/`
- `scripts/`

---

<sub>이 README와 비교 그림은 저장소 루트에서 <code>python tools/before-after/build.py domain-language</code>로 다시 만듭니다. 예제를 고친 뒤 실행하세요. 위 출력은 실제 실행 결과입니다.</sub>
