---
name: security-first
description: Security skill for coding agents. Focuses on threat modeling, secure defaults, input validation, least privilege, and avoiding common vulnerabilities.
license: MIT
---

# Security-First

## Core Principles
1. Secure by Default
2. Least Privilege
3. Input Validation & Sanitization (server-side)
4. Defense in Depth
5. No hardcoded secrets
6. Dependency awareness
7. Errors do not leak internals

## Finish Gate
- No hardcoded secrets
- All user input validated
- Authz checks on sensitive operations
- Errors do not expose internals

## 실행할 코드 (Finish Gate 자동화)
경로는 이 스킬 폴더 기준이다. 커밋·배포·PR 전에 반드시 실행한다.

```bash
python scripts/scan_secrets.py <repo_dir>
```
- 키 형식(Anthropic/OpenAI, AWS, GitHub, Slack, Google, 결제 live 키), 비밀번호가 든 DB URL, `api_key = "..."` 형태 할당, git에 올라간 `.env`를 찾는다. 출력은 값을 가린다.
- exit 1이면 커밋하지 않는다. 키를 환경 변수로 옮기고, 이미 커밋된 키는 **폐기 후 재발급**한다(히스토리에서 지워도 노출된 것으로 본다).
- 사용자 입력 검증·권한 확인·에러 메시지 노출 여부는 코드로 판정할 수 없으니 직접 리뷰한다.
