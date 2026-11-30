# js-workers-health

JavaScript·TypeScript 코드, 특히 Cloudflare Workers를 새로 쓰거나 리팩터링·리뷰할 때 사용("워커 코드 봐줘", "JS 코드 상태 검사"). 조용히 삼키는 오류, 긴 함수·깊은 중첩을 고치고, Workers 런타임 규칙(await 안 한 fetch는 ctx.waitUntil로, 요청 사이에 공유되는 모듈 변수 금지, Node 전용 모듈·process.env 금지, 모듈 수준 타이머 금지, wrangler의 compatibility_date와 비밀값)을 js_health.mjs로 검사한다.

## 적용 전 / 후

<picture>
  <source media="(max-width: 700px)" srcset="docs/compare-narrow.png">
  <img src="docs/compare-wide.png" width="100%" alt="js-workers-health 적용 전과 후 비교. 아래에 같은 내용을 글로 적었습니다.">
</picture>

**같은 요청:** 주문을 받는 Cloudflare Worker를 만들어 줘.

### 적용 전: 로컬 Node 습관대로 쓴 Worker

요청 수와 마지막 사용자를 모듈 변수에 담고, 로그 전송을 await 없이 던지고, process.env와 fs를 쓰고, 오류는 빈 catch로 삼킨다. wrangler에는 compatibility_date가 없고 토큰이 [vars]에 그대로 있다.

예제: [`examples/before/worker.js`](examples/before/worker.js)

```console
$ node scripts/js_health.mjs examples/before --today 2026-11-30
[FAIL] examples/before/worker.js:2  node-only  import 'node:fs': not available in Workers
[FAIL] examples/before/worker.js:6  global-timer  setInterval at module level: Workers have no long-lived process; use a Cron Trigger or Durable Object alarm
[FAIL] examples/before/worker.js:14  request-state  module-level 'requestCount' changed inside a handler: the isolate is shared across requests (and users)
[FAIL] examples/before/worker.js:16  floating-promise  logVisit() is not awaited, returned or passed to ctx.waitUntil: it may be cancelled
[FAIL] examples/before/worker.js:19  request-state  module-level 'lastUser' changed inside a handler: the isolate is shared across requests (and users)
[FAIL] examples/before/worker.js:23  deep-nesting  nesting depth 5 (limit 3): return early or extract a function
[FAIL] examples/before/worker.js:24  deep-nesting  nesting depth 6 (limit 3): return early or extract a function
[FAIL] examples/before/worker.js:25  process-env  process.env.STOCK_URL: read it from the env binding (env.STOCK_URL)
[FAIL] examples/before/worker.js:26  silent-failure  empty catch: handle it, rethrow, or log why it is safe to ignore
[FAIL] examples/before/worker.js:33  floating-promise  fetch() is not awaited, returned or passed to ctx.waitUntil: it may be cancelled
[FAIL] examples/before/worker.js:33  silent-failure  .catch() drops the error: log it or return an error response
[FAIL] examples/before/wrangler.toml  compat-date  no compatibility_date: pin the runtime behaviour
[FAIL] examples/before/wrangler.toml  secret-in-vars  STOCK_API_TOKEN has a value in vars (committed in plain text): use 'wrangler secret put STOCK_API_TOKEN'
[WARN] examples/before/worker.js:5  var  var: use const, or let when it is reassigned
[WARN] examples/before/worker.js:13  no-top-catch  fetch handler without try/catch: an uncaught error shows the generic error page
[WARN] examples/before/worker.js:17  loose-equality  '==' coerces types: use ===
[WARN] examples/before/worker.js:18  json-body  request.json() outside try: bad JSON becomes a 500, catch it and return 400
[WARN] examples/before/worker.js:22  deep-nesting  nesting depth 4 (limit 3)
[WARN] examples/before/worker.js:31  json-response  JSON body without content-type: use Response.json(value)
[WARN] examples/before/wrangler.toml  node-compat  legacy node_compat: use compatibility_flags = ["nodejs_compat"]
files: 1 (1 worker), configs: 1  result: FAIL (13 fail, 7 warn)
```

→ exit **1**

### 적용 후: Workers 런타임에 맞춘 Worker

상태는 요청 안에만, 로그는 ctx.waitUntil로, 값은 env에서, 잘못된 JSON은 400, 맨 위 try/catch는 짧은 503. 경로마다 함수 하나. 토큰은 wrangler secret으로.

예제: [`examples/after/worker.js`](examples/after/worker.js)

```console
$ node scripts/js_health.mjs examples/after --today 2026-11-30
files: 1 (1 worker), configs: 1  result: PASS (0 fail, 0 warn)
```

→ exit **0**

### 달라진 점

- FAIL 13건이 0건이 되었다: 요청 사이에 새는 모듈 변수 2개, 응답 뒤 취소될 수 있는 호출 2개, 빈 catch 2개, process.env, fs, 모듈 수준 타이머, 깊은 중첩.
- wrangler: compatibility_date를 고정하고, [vars]에 있던 토큰은 wrangler secret으로 옮겼다.
- 6단으로 겹친 if·for를 handleOrder → readOrder·reserve 함수로 나눴다.

### 직접 비교하기

저장소 루트에서:

```bash
cd skills/dev/js-workers-health
node scripts/js_health.mjs examples/before --today 2026-11-30
node scripts/js_health.mjs examples/after --today 2026-11-30
```

## 설치

```bash
npx skills add chjogit/agent_skills --skill js-workers-health
```

`-g`를 붙이면 모든 프로젝트에 설치됩니다. 폴더 전체(SKILL.md, scripts/, examples/)가 복사되어 검사 코드를 바로 쓸 수 있습니다.
Node가 없으면 이 폴더(`js-workers-health/`)를 `~/.claude/skills/` (모든 프로젝트) 또는 `.claude/skills/` (한 프로젝트)에 복사합니다.

## 구성

- `SKILL.md`
- `docs/`
- `examples/`
- `scripts/`

---

<sub>이 README와 비교 그림은 저장소 루트에서 <code>python tools/before-after/build.py js-workers-health</code>로 다시 만듭니다. 예제를 고친 뒤 실행하세요. 위 출력은 실제 실행 결과입니다.</sub>
