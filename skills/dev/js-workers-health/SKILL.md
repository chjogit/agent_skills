---
name: js-workers-health
description: JavaScript·TypeScript 코드, 특히 Cloudflare Workers를 새로 쓰거나 리팩터링·리뷰할 때 사용("워커 코드 봐줘", "JS 코드 상태 검사"). 조용히 삼키는 오류, 긴 함수·깊은 중첩을 고치고, Workers 런타임 규칙(await 안 한 fetch는 ctx.waitUntil로, 요청 사이에 공유되는 모듈 변수 금지, Node 전용 모듈·process.env 금지, 모듈 수준 타이머 금지, wrangler의 compatibility_date와 비밀값)을 js_health.mjs로 검사한다.
license: MIT
---

# JS · Workers Health

`clean-code-agent`의 원칙(이름이 의도를 말한다, 함수는 한 가지 일, 실패는 드러낸다)을 JavaScript·TypeScript에 그대로 쓴다.
여기에 **Workers 런타임에서만 터지는 실수**를 더한다. 로컬 Node에서는 잘 돌다가 배포한 뒤에야 드러나는 것들이다.

**고정할 것**: 외부 동작(경로, 응답 코드, 응답 본문 형식), 바인딩 이름(`env.X`), 오류가 드러나는 방식, wrangler의 compatibility_date.
**변수로 둘 것**: 내부 함수 나누기, 이름, 라이브러리, 한도 값(`--max-lines`, `--max-depth`, `--max-params`).

## 원칙

| 원칙 | 구체적으로 |
|---|---|
| 실패는 드러낸다 | 빈 `catch {}`, `.catch(() => {})` 금지. 무시해도 되면 이유를 주석과 로그로 남긴다 |
| 응답 뒤의 일은 `ctx.waitUntil`로 | 로그·지표처럼 응답을 기다리게 할 필요 없는 일도 `await`하지 않으면 응답 뒤 취소될 수 있다 |
| 요청 사이에 상태를 두지 않는다 | 모듈 수준 `let`·`var`를 핸들러에서 바꾸면 같은 isolate의 다른 요청, 다른 사용자에게 샌다. 상태는 KV·D1·Durable Object에 |
| 값은 `env`에서 | `process.env`가 아니라 `fetch(request, env, ctx)`의 `env`. 비밀값은 `wrangler secret put`, `[vars]`에 적지 않는다 |
| Node 전용 모듈 없이 | `fs`, `child_process`, `net`은 없다. 필요한 Node API는 `compatibility_flags = ["nodejs_compat"]`로 되는 것만 |
| 주기 작업은 Cron Trigger로 | 모듈 수준 `setInterval`은 돌지 않는다 |
| 입력은 400, 서버 문제는 5xx | `request.json()`은 try 안에서. 잘못된 JSON은 400. 맨 위 `try/catch`가 짧은 오류 응답을 돌려준다 |
| JSON 응답은 `Response.json` | content-type을 빠뜨리지 않는다 |
| 런타임 버전을 고정한다 | `compatibility_date`를 적고, 400일 넘으면 변경 사항을 읽고 올린다 |

## 절차

1. 핸들러 시그니처와 바인딩부터 쓴다: `fetch(request, env, ctx)`, wrangler의 `[vars]`·바인딩·비밀값 이름.
2. 경로마다 함수를 하나씩(`handleOrder`), `fetch`는 나누어 보내고 오류를 받는 일만.
3. 쓴 뒤 `js_health.mjs`를 돌려 FAIL을 고친다.
4. 리팩터링이면 동작을 고정한다: `wrangler dev`나 테스트로 대표 요청 몇 개를 정하고, 바꿀 때마다 `clean-code-agent`의 `code_health.py same "<전 명령>" "<후 명령>"`으로 출력과 종료 코드가 같은지 본다.
5. 보안은 `security-first`의 `review_rules.py`(innerHTML, 값으로 만든 SQL, 서명 확인 없는 JWT 등)를 같이 돌린다.

## 의도 이탈 제거

- **받는 그대로**: 사용자는 코드가 아니라 **배포된 Worker의 응답**을 받는다. `wrangler dev`(가능하면 `--remote`)로 띄워 정상 요청, 잘못된 JSON, 외부 API 실패를 각각 보내고 상태 코드와 본문을 본다. 두 요청을 연달아 보내 앞 요청의 값이 뒤 요청에 남지 않는지 확인한다.
- 요청에 없던 것(디버그 경로, 스택 트레이스가 든 응답, 넓은 CORS, 남은 `console.log` 개인정보)은 `→ 없앰` 또는 `→ 명세에 추가: 이유`.
- 사람이 먼저 찾은 런타임 실수는 그 종류를 잡는 규칙을 `js_health.mjs`에 더한다.

## 검사

경로는 이 스킬 폴더 기준이다. Node 18+와 TypeScript 컴파일러(`npm install -g typescript`, 또는 프로젝트의 `node_modules/typescript`)가 필요하다. JS와 TS 모두 읽는다.

```bash
node scripts/js_health.mjs <파일|폴더> [--max-lines 40] [--max-depth 3] [--max-params 5] [--today YYYY-MM-DD]
```

| 항목 | 판정 |
|---|---|
| 빈 catch, 오류를 버리는 `.catch(() => {})` | FAIL |
| 함수 길이 2×`--max-lines` 초과, 중첩 `--max-depth`+2 이상 | FAIL (한 단계 아래는 WARN) |
| (Worker) await·return·`ctx.waitUntil` 없이 부른 `fetch()`나 같은 파일의 async 함수 | FAIL |
| (Worker) 핸들러 안에서 바꾸는 모듈 수준 `let`·`var` | FAIL |
| (Worker) `fs`·`child_process`·`net` 등 Node 전용 import, `process.env.X` | FAIL |
| (Worker) 모듈 수준 `setInterval`·`setTimeout` | FAIL |
| (wrangler) `compatibility_date` 없음, `[vars]`에 KEY·SECRET·TOKEN·PASSWORD 이름의 값 | FAIL |
| 매개변수 5개 초과, `==`·`!=`, `var`, try 밖 `request.json()`, try 없는 fetch 핸들러, content-type 없는 JSON 응답 | WARN |
| `compatibility_date` 400일 초과, 옛 `node_compat` | WARN |

- Worker 판정: 파일에 `export default { fetch … }`나 `addEventListener('fetch', …)`가 있으면 Worker 규칙을 함께 적용한다. 그 밖의 JS·TS 파일에는 공통 규칙만.
- 같은 파일 안에서 선언한 async 함수만 안다. 다른 파일에서 가져온 async 함수의 떠 있는 호출은 사람이 본다.
