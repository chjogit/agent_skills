# mcp-server-check

MCP 서버를 만들거나 고칠 때, 또는 남이 만든 MCP 서버를 붙이기 전에 사용. 도구 이름·설명·입력 스키마를 모델이 고를 수 있게 쓰고, mcp_probe.py로 실제 클라이언트처럼 접속해 initialize, stdout 오염, 알 수 없는 요청 처리, 도구 목록 토큰 비용, 응답 크기·속도를 검사한다.

## 적용 전 / 후

<picture>
  <source media="(max-width: 700px)" srcset="docs/compare-narrow.png">
  <img src="docs/compare-wide.png" width="100%" alt="mcp-server-check 적용 전과 후 비교. 아래에 같은 내용을 글로 적었습니다.">
</picture>

**같은 요청:** 노트 검색 MCP 서버를 만들었어. Claude에 붙여도 되는지 봐 줘.

### 적용 전: 사람이 터미널에서 돌려 보기만 한 서버

시작할 때 stdout에 로그를 찍고, 도구 이름에 공백이 있고, 모르는 요청에는 답하지 않는다. 없는 노트를 부르면 예외로 죽는다.

예제: [`examples/before/server.py`](examples/before/server.py)

```console
$ python3 scripts/mcp_probe.py --timeout 2 -- python3 examples/before/server.py
server ?  protocol ?  init_ms 24  tools 2  list_tokens 54
[FAIL] initialize result has no protocolVersion
[FAIL] initialize result has no serverInfo
[FAIL] tool name 'Search Notes' is not [A-Za-z0-9_-]{1,64}
[FAIL] Search Notes: inputSchema is not an object schema
[FAIL] read_note: no description (the model picks tools by it)
[FAIL] no answer to an unknown method (should be error -32601)
[FAIL] no answer to tools/call of an unknown tool (crashed or hung?)
[FAIL] 1 non-JSON-RPC line(s) on stdout, first: notes server started
[FAIL] server exited with 1 during the session
[WARN] Search Notes: description only 6 chars
result: FAIL (9 fail, 1 warn)
```

→ exit **1**

### 적용 후: 모델이 고르고 실패해도 이어지는 서버

로그는 stderr로, 도구마다 무엇을 돌려주는지 설명과 입력 스키마, 실패는 isError로 답한다. 대표 호출 하나의 크기와 속도도 잰다.

예제: [`examples/after/server.py`](examples/after/server.py)

```console
$ python3 scripts/mcp_probe.py --call search_notes '{"query": "kiri"}' -- python3 examples/after/server.py
call search_notes: ok  ~16 tokens  0 ms
server notes 1.0.0  protocol 2025-06-18  init_ms 15  tools 2  list_tokens 120
result: PASS (0 fail, 0 warn)
```

→ exit **0**

### 달라진 점

- FAIL 9개가 0개로: stdout 로그, 이름 형식, 스키마, 설명, 오류 응답, 서버 종료를 고쳤다.
- 도구 목록은 약 120토큰, 대표 호출 답은 약 16토큰이다.
- 없는 도구를 불러도 서버가 죽지 않고 isError로 답한다.

### 직접 비교하기

저장소 루트에서:

```bash
cd skills/dev/mcp-server-check
python3 scripts/mcp_probe.py --timeout 2 -- python3 examples/before/server.py
python3 scripts/mcp_probe.py --call search_notes '{"query": "kiri"}' -- python3 examples/after/server.py
```

## 설치

```bash
npx skills add chjogit/agent_skills --skill mcp-server-check
```

`-g`를 붙이면 모든 프로젝트에 설치됩니다. 폴더 전체(SKILL.md, scripts/, examples/)가 복사되어 검사 코드를 바로 쓸 수 있습니다.
Node가 없으면 이 폴더(`mcp-server-check/`)를 `~/.claude/skills/` (모든 프로젝트) 또는 `.claude/skills/` (한 프로젝트)에 복사합니다.

## 구성

- `SKILL.md`
- `docs/`
- `examples/`
- `scripts/`

---

<sub>이 README와 비교 그림은 저장소 루트에서 <code>python tools/before-after/build.py mcp-server-check</code>로 다시 만듭니다. 예제를 고친 뒤 실행하세요. 위 출력은 실제 실행 결과입니다.</sub>
