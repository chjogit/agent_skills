---
name: security-first
description: 커밋·배포·PR 전, 또는 인증·입력 처리·설정 파일을 만들거나 고칠 때 사용. 안전한 기본값, 최소 권한, 서버 쪽 입력 검증, 비밀값 분리를 지키고, scan_secrets.py로 코드에 박힌 비밀값을, security_gate.py로 비밀값·Django 배포 설정(check --deploy)·pip-audit·npm audit을 한 번에 검사한다.
license: MIT
---

# Security-First

보안은 마지막에 붙이는 단계가 아니라 기본값이다. 사람이 깜빡해도 안전한 쪽으로 떨어지게 만든다.

**고정할 것**: 비밀값은 코드 밖(환경 변수·비밀 저장소), 입력 검증은 서버에서, 민감한 동작마다 권한 확인, 오류 메시지에 내부 정보 없음, 배포 전 게이트 통과.
**변수로 둘 것**: 비밀 저장소 종류, 인증 방식, 의존성 버전, `npm audit` 기준 등급, Django 보안 헤더 값(HSTS 기간 등).

## 원칙

| 원칙 | 구체적으로 |
|---|---|
| 안전한 기본값 | `DEBUG`는 꺼짐이 기본, 쿠키는 Secure, 권한은 거부가 기본 |
| 최소 권한 | DB 사용자·API 키·토큰은 필요한 범위만. 읽기 전용이면 읽기 전용으로 |
| 서버 쪽 입력 검증 | 클라이언트 검증은 편의일 뿐. 타입·범위·길이를 서버에서 다시 본다 |
| 겹겹이 막기 | 한 겹이 뚫려도 다음 겹이 막게(검증 + 권한 + 쿼리 파라미터화) |
| 비밀값을 코드에 쓰지 않는다 | 이미 커밋된 키는 히스토리에서 지워도 노출된 것으로 보고 **폐기 후 재발급** |
| 의존성을 안다 | 알려진 취약점이 있는 버전으로 배포하지 않는다 |
| 오류는 내부를 드러내지 않는다 | 스택 트레이스·쿼리·경로는 로그로, 사용자에게는 짧은 문장으로 |

## 절차

1. **위협을 한 줄씩**: 누가, 무엇을 노리고, 어디로 들어오나(입력, 인증, 파일 업로드, 외부 API).
2. **기본값부터 안전하게** 쓰고, 예외를 둘 때 이유를 남긴다.
3. **비밀값**: `.env.example`에 이름만 빈칸으로 남기고 값은 환경 변수로.
4. **게이트**: 커밋·PR 전에 `scan_secrets.py`, 배포 전에 `security_gate.py`가 exit 0.
5. **사람이 볼 것**: 입력 검증, 권한 확인, 오류 메시지는 코드로 판정할 수 없으니 직접 리뷰한다.
6. **보안 리뷰 결과는 `findings.json`으로**: 자기 코드이거나 서면 허가가 있는 범위만 본다(`scope`, `authorization`). 발견마다 파일·줄·그 줄의 실제 코드(evidence), 가능성 × 영향으로 정한 심각도, 상태를 적는다. 확정(confirmed)은 찾은 사람이 아닌 다른 리뷰어(또는 다른 에이전트)가 재현해야 한다. 근거가 모자라면 `needs_validation`과 빠진 사실 하나를 적는다. 다른 겹이 이미 막는 빈틈은 취약점이 아니라 `hardening`(low 이하)이다. 고친 발견은 지우지 않고 `fixed`로 바꾸고 `fix`(무엇을 바꿨나), `fixed_in`(커밋·PR), `retest`(어떻게 다시 확인했나)를 적는다. 원래 evidence 줄은 그 자리에서 사라져야 하고, 새 줄은 `fixed_evidence`로 적을 수 있다. 심각도는 찾았을 때 값을 그대로 둔다. 아이디어 출처: cloudflare/security-audit-skill(MIT)의 검증 원칙, elementalsouls/Claude-BugHunter(MIT)의 허가 범위·증거 위생. 공격 기법은 이 스킬에 넣지 않는다.

7. **줄 단위로 먼저 읽을 곳**: 사람 리뷰 전에 `review_rules.py`로 위험한 줄(값으로 만든 SQL·셸 명령, eval, yaml.load, pickle, 꺼진 TLS 검사, 비밀번호에 md5, 예측 가능한 토큰, innerHTML, 서명 확인 없는 JWT)을 뽑는다. PR에서는 `--diff origin/main`으로 이번에 바뀐 줄만 본다. 걸린 줄은 증거가 아니라 **읽을 자리**다: 값이 공격자 손에 닿는지 사람이 판단한다. `--json`으로 `findings.json` 초안을 만들면 위 6번 형식으로 이어진다. 괜찮다고 판단한 줄에는 `# review: ok <이유>`를 달고, 이유 없는 ok는 계속 보고된다. 아이디어 출처: alibaba/open-code-review(Apache-2.0)의 줄 단위 규칙 리뷰. 규칙과 코드는 새로 썼다.

## 의도 이탈 제거

- **받는 그대로**: 공격자와 사용자는 코드가 아니라 **배포된 앱과 올라간 저장소**를 본다. 배포 설정 그대로(환경 변수 포함) 앱을 띄워 오류 화면을 일부러 내 보고, 응답 헤더를 확인하고, 올라갈 커밋·압축 파일을 풀어 `.env`·키·내부 경로가 없는지 본다.
- 요청에 없던 노출(디버그 페이지, 열린 관리자 경로, 넓은 CORS, 테스트 계정, 로그에 찍힌 토큰)은 `→ 없앰` 또는 `→ 명세에 추가: 이유`.
- 사람이 먼저 찾은 구멍은 그 종류를 잡는 패턴이나 검사를 `scan_secrets.py`·`security_gate.py`에 더한다.

## 검사

경로는 이 스킬 폴더 기준이다.

```bash
python scripts/scan_secrets.py <repo_dir>                       # 커밋·PR 전
python scripts/security_gate.py <repo_dir> [--strict] [--skip secrets,django,pip,npm] [--npm-level high]   # 배포 전
python scripts/review_rules.py <파일|폴더> [--diff origin/main] [--fail-on medium] [--json draft.json]   # 리뷰 전, 읽을 줄 뽑기
python scripts/findings_check.py <findings.json> [--root 코드 폴더]   # 보안 리뷰 결과를 넘기기 전
```

| 항목 | 도구 | 판정 |
|---|---|---|
| 키 형식(Anthropic/OpenAI, AWS, GitHub, Slack, Google, 결제 live 키), 개인 키 블록 | `scan_secrets.py` | FAIL |
| 비밀번호가 든 DB URL, `api_key = "..."` 형태 할당, git에 올라간 `.env` | `scan_secrets.py` | FAIL |
| `manage.py check --deploy --fail-level WARNING`이 경고 이상을 냄(DEBUG, ALLOWED_HOSTS, HSTS, Secure 쿠키, SECRET_KEY 강도) | `security_gate.py` | FAIL |
| `pip-audit`이 requirements·pyproject 의존성에서 알려진 취약점을 찾음 | `security_gate.py` | FAIL |
| `npm audit --omit=dev`가 기준 등급 이상 취약점을 찾음 | `security_gate.py` | FAIL |
| 도구가 없어 못 돌린 검사 | `security_gate.py` | SKIP(WARN), `--strict`면 FAIL |
| 값으로 만든 SQL·셸 명령, eval/exec, yaml.load, 서명 확인 없는 JWT, 비밀번호에 md5/sha1 | `review_rules.py` | high |
| pickle, 꺼진 TLS 검사, 변수로 넘긴 셸 명령, 예측 가능한 토큰, innerHTML·dangerouslySetInnerHTML | `review_rules.py` | medium (기본 `--fail-on medium`이면 FAIL) |
| 타임아웃 없는 요청, mktemp, 모든 출처 허용 CORS | `review_rules.py` | low |
| 범위·허가 없음, 없는 파일·줄, 그 줄 근처에 없는 evidence | `findings_check.py` | FAIL |
| 가능성 × 영향과 맞지 않는 심각도, low보다 높은 hardening, 찾은 사람이 스스로 확정 | `findings_check.py` | FAIL |
| `fixed`인데 fix·fixed_in·retest가 없음, 원래 evidence가 아직 그 줄에 있음, fixed_evidence가 그 줄에 없음 | `findings_check.py` | FAIL |
| 빠진 사실 없는 needs_validation, 고칠 방법 없는 confirmed, 같은 자리 중복 | `findings_check.py` | WARN |

- 출력은 비밀값을 가려서 보여 준다.
- `check --deploy`는 배포와 같은 환경 변수(`DJANGO_SETTINGS_MODULE`, `DJANGO_SECRET_KEY` 등)를 넣고 돌린다. 개발 설정으로 돌리면 개발 설정을 검사한다.
- `pip-audit`·`npm audit`은 취약점 DB를 인터넷에서 받는다. 결과는 그날의 DB 기준이다.
- `examples/rules/before/`에는 규칙마다 걸리도록 일부러 쓴 위험한 코드가 있다. `after/`는 같은 함수를 안전하게 쓴 판이다.
- `examples/review/views.py`에는 리뷰 예제용으로 일부러 넣은 SQL 인젝션이 있다.
- `examples/before/settings.py`에는 일부러 넣은 가짜 비밀값이 있어 저장소 전체 검사에 걸린다(예제용).
