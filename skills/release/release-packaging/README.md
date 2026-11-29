# release-packaging

프로그램·플러그인·웹 앱의 새 버전을 빌드해 배포하거나 판매 페이지·GitHub Release에 올릴 때 사용. 버전을 한 곳에서 올리고, 변경 기록을 쓰고, 깨끗한 상태에서 빌드하고, 체크섬과 서명을 붙인 뒤, release_check.py로 버전 일치·변경 기록·파일 이름·체크섬·아카이브 안의 비밀값과 잡동사니·서명·설치 시험을 검사한다.

## 적용 전 / 후

<picture>
  <source media="(max-width: 700px)" srcset="docs/compare-narrow.png">
  <img src="docs/compare-wide.png" width="100%" alt="release-packaging 적용 전과 후 비교. 아래에 같은 내용을 글로 적었습니다.">
</picture>

**같은 요청:** WarmSaturator 1.3.0을 빌드해서 판매 페이지에 올려 줘.

### 적용 전: 손으로 올린 릴리스

package.json과 CMake만 1.3.0으로 올리고 빌드했다. 설치 프로그램 스크립트와 앱 안의 버전은 1.2.0 그대로, 변경 기록도 없다. 압축 파일에는 .env와 개발 PC 경로가 들어갔다.

예제: [`examples/before/CHANGELOG.md`](examples/before/CHANGELOG.md), [`examples/before/installer/WarmSaturator.iss`](examples/before/installer/WarmSaturator.iss)

```console
$ python3 examples/make_examples.py > /dev/null && python3 scripts/release_check.py examples/before --version 1.3.0 --install-cmd "unzip -q {artifact} -d {tmp} && python3 {tmp}/app/main.py --version"
version: 1.3.0
  CMakeLists.txt                             1.3.0      ok
  package.json                               1.3.0      ok
  src/warmsat/__init__.py                    1.2.0      MISMATCH
  installer/WarmSaturator.iss                1.2.0      MISMATCH
  WarmSaturator-Setup.exe (ProductVersion)   1.2.0      MISMATCH
  WarmSaturator-Setup.exe: 1 item(s), 434 bytes
  WarmSaturator-win64.zip: 5 item(s), 762 bytes
  install WarmSaturator-win64.zip: exit 0, output: WarmSaturator 1.2.0
[WARN] checksum: no SHA256SUMS; customers cannot check the download
[WARN] signature: WarmSaturator-Setup.exe has no certificate table (unsigned; SmartScreen will warn)
[WARN] junk: WarmSaturator-win64.zip contains .DS_Store, app/__pycache__/
[WARN] abs-path: WarmSaturator-win64.zip / app/config.json: C:\\Users\\chjo
[WARN] license: WarmSaturator-win64.zip has no LICENSE / NOTICE inside
[FAIL] version: src/warmsat/__init__.py says 1.2.0, release is 1.3.0
[FAIL] version: installer/WarmSaturator.iss says 1.2.0, release is 1.3.0
[FAIL] version: WarmSaturator-Setup.exe (ProductVersion) says 1.2.0, release is 1.3.0
[FAIL] changelog: CHANGELOG.md has no entry for 1.3.0 (top entry: ## 1.2.0)
[FAIL] artifact: WarmSaturator-Setup.exe does not carry 1.3.0 in its name (stale build or unversioned download)
[FAIL] artifact: WarmSaturator-win64.zip does not carry 1.3.0 in its name (stale build or unversioned download)
[FAIL] secret: WarmSaturator-win64.zip contains app/.env
[FAIL] install: WarmSaturator-win64.zip installed, but it reports 'WarmSaturator 1.2.0', not 1.3.0
result: FAIL (8 fail, 5 warn)
```

→ exit **1**

### 적용 후: 한 곳에서 올리고 검사한 릴리스

모든 버전이 1.3.0, 변경 기록에 추가·수정·알려진 문제, 파일 이름에 버전, 서명한 뒤 만든 SHA256SUMS. 압축 파일을 풀어 실행하면 1.3.0이라고 답한다.

예제: [`examples/after/CHANGELOG.md`](examples/after/CHANGELOG.md)

```console
$ python3 scripts/release_check.py examples/after --version 1.3.0 --install-cmd "unzip -q {artifact} -d {tmp} && python3 {tmp}/app/main.py --version"
version: 1.3.0
  CMakeLists.txt                                   1.3.0      ok
  package.json                                     1.3.0      ok
  src/warmsat/__init__.py                          1.3.0      ok
  installer/WarmSaturator.iss                      1.3.0      ok
  WarmSaturator-1.3.0-Setup.exe (ProductVersion)   1.3.0      ok
  WarmSaturator-1.3.0-Setup.exe: certificate table present (validity: signtool verify /pa)
  WarmSaturator-1.3.0-Setup.exe: 1 item(s), 442 bytes
  WarmSaturator-1.3.0-win64.zip: 3 item(s), 464 bytes
  install WarmSaturator-1.3.0-win64.zip: exit 0, output: WarmSaturator 1.3.0
result: PASS (0 fail, 0 warn)
```

→ exit **0**

### 달라진 점

- 버전이 다섯 곳에서 1.3.0으로 같아졌다. 전에는 설치 스크립트, 앱 코드, 실행 파일이 1.2.0이었다.
- 압축을 풀어 실행하면 1.3.0이라고 답한다. 전에는 새 버전을 판다고 하고 옛 버전이 설치됐다.
- 압축 파일에서 .env(키 문자열), 개발 PC 경로, .DS_Store, __pycache__가 빠지고 LICENSE가 들어갔다.
- 파일 이름에 버전이 붙고, SHA256SUMS로 고객이 내려받은 파일을 확인할 수 있다. 설치 파일은 서명 테이블을 갖는다(예제 파일은 헤더만 있는 시험용).

### 직접 비교하기

저장소 루트에서:

```bash
cd skills/release/release-packaging
python3 examples/make_examples.py > /dev/null && python3 scripts/release_check.py examples/before --version 1.3.0 --install-cmd "unzip -q {artifact} -d {tmp} && python3 {tmp}/app/main.py --version"
python3 scripts/release_check.py examples/after --version 1.3.0 --install-cmd "unzip -q {artifact} -d {tmp} && python3 {tmp}/app/main.py --version"
```

## 설치

```bash
npx skills add chjogit/agent_skills --skill release-packaging
```

`-g`를 붙이면 모든 프로젝트에 설치됩니다. 폴더 전체(SKILL.md, scripts/, examples/)가 복사되어 검사 코드를 바로 쓸 수 있습니다.
Node가 없으면 이 폴더(`release-packaging/`)를 `~/.claude/skills/` (모든 프로젝트) 또는 `.claude/skills/` (한 프로젝트)에 복사합니다.

## 구성

- `SKILL.md`
- `docs/`
- `examples/`
- `scripts/`

---

<sub>이 README와 비교 그림은 저장소 루트에서 <code>python tools/before-after/build.py release-packaging</code>로 다시 만듭니다. 예제를 고친 뒤 실행하세요. 위 출력은 실제 실행 결과입니다.</sub>
