# security-first

커밋·배포·PR 전, 또는 인증·입력 처리·설정 파일을 만들거나 고칠 때 사용. 안전한 기본값, 최소 권한, 서버 쪽 입력 검증, 비밀값 분리를 지키고, scan_secrets.py로 코드에 박힌 비밀값을, security_gate.py로 비밀값·Django 배포 설정(check --deploy)·pip-audit·npm audit을 한 번에 검사한다.

## 적용 전 / 후

<picture>
  <source media="(max-width: 700px)" srcset="docs/compare-narrow.png">
  <img src="docs/compare-wide.png" width="100%" alt="security-first 적용 전과 후 비교. 아래에 같은 내용을 글로 적었습니다.">
</picture>

**같은 요청:** Django 설정 파일을 만들어 줘.

### 적용 전: 비밀값을 코드에 적은 설정

DB 비밀번호, API 키, Django SECRET_KEY가 파일 안에 있다. 커밋하면 기록에 영원히 남는다. (값은 테스트용 가짜)

예제: [`examples/before/settings.py`](examples/before/settings.py)

```console
$ python3 scripts/scan_secrets.py examples/before
[SECRET] examples/before/settings.py:2  DB URL with password  postgr…q@
[SECRET] examples/before/settings.py:3  OpenAI/Anthropic key  sk-liv…Ys
[SECRET] examples/before/settings.py:3  Assigned secret  API_KE…s"
[SECRET] examples/before/settings.py:4  Assigned secret  SECRET…z"
secrets: 4
```

→ exit **1**

### 적용 후: 환경 변수에서 읽는 설정

값은 환경 변수에서 읽고, 필요한 이름만 .env.example에 빈칸으로 남긴다. DEBUG도 기본값이 꺼짐이다.

예제: [`examples/after/settings.py`](examples/after/settings.py)

```console
$ python3 scripts/scan_secrets.py examples/after
secrets: 0
```

→ exit **0**

```console
$ python3 scripts/findings_check.py examples/review/findings.json
findings 4  confirmed 1  fixed 1  hardening 1  needs_validation 1
result: PASS (0 fail, 0 warn)
```

→ exit **0**

```console
$ python3 scripts/review_rules.py examples/rules/after
files: 2, hits: 0 (high 0, medium 0, low 0)  result: PASS (fail on medium+)
```

→ exit **0**

### 달라진 점

- 코드에 박힌 비밀값 4건에서 0건으로 줄었다.
- 출력은 값을 가려서 보여 준다. 검사 기록에도 비밀이 새지 않는다.
- 보안 리뷰 결과 4건이 모두 실제 코드 줄을 가리키고, 심각도가 가능성 × 영향 표와 맞으며, 확정 1건은 다른 리뷰어가 재현했다.
- review_rules.py가 사람이 먼저 읽을 위험한 줄을 뽑는다. examples/rules/before/는 11줄(high 6), 같은 함수를 안전하게 쓴 after/는 0줄이다.
- 고친 발견(F4)은 지우지 않고 fixed로 남긴다: 원래 줄이 사라졌는지, 고친 줄이 있는지, 어떻게 다시 확인했는지를 검사한다.

### 직접 비교하기

저장소 루트에서:

```bash
cd skills/security/security-first
python3 scripts/scan_secrets.py examples/before
python3 scripts/scan_secrets.py examples/after
python3 scripts/findings_check.py examples/review/findings.json
python3 scripts/review_rules.py examples/rules/after
```

## 설치

```bash
npx skills add chjogit/agent_skills --skill security-first
```

`-g`를 붙이면 모든 프로젝트에 설치됩니다. 폴더 전체(SKILL.md, scripts/, examples/)가 복사되어 검사 코드를 바로 쓸 수 있습니다.
Node가 없으면 이 폴더(`security-first/`)를 `~/.claude/skills/` (모든 프로젝트) 또는 `.claude/skills/` (한 프로젝트)에 복사합니다.

## 구성

- `SKILL.md`
- `docs/`
- `examples/`
- `scripts/`

---

<sub>이 README와 비교 그림은 저장소 루트에서 <code>python tools/before-after/build.py security-first</code>로 다시 만듭니다. 예제를 고친 뒤 실행하세요. 위 출력은 실제 실행 결과입니다.</sub>
