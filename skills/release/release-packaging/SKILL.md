---
name: release-packaging
description: 프로그램·플러그인·웹 앱의 새 버전을 빌드해 배포하거나 판매 페이지·GitHub Release에 올릴 때 사용. 버전을 한 곳에서 올리고, 변경 기록을 쓰고, 깨끗한 상태에서 빌드하고, 체크섬과 서명을 붙인 뒤, release_check.py로 버전 일치·변경 기록·파일 이름·체크섬·아카이브 안의 비밀값과 잡동사니·서명·설치 시험을 검사한다.
license: MIT
---

# Release Packaging

릴리스는 고객이 받는 그대로가 결과물이다. 내 컴퓨터에서 돌던 것이 아니라 **다운로드한 파일을 풀어서 설치했을 때** 맞는 버전이 돌아야 한다.

**고정할 것**: 버전 번호 하나(모든 곳에서 같음), 변경 기록, 파일 이름 규칙(`이름-버전-플랫폼.확장자`), 체크섬, 서명, 되돌리기 방법.
**변수로 둘 것**: 빌드 도구, 설치 프로그램 종류, 배포 채널.

## 1. 버전

- 형식은 `주.부.수` (SemVer): 호환이 깨지면 주, 기능 추가는 부, 수정만 있으면 수.
- **올리는 곳을 하나로**: `VERSION` 파일이나 `package.json` 하나를 원본으로 두고, 빌드 스크립트가 나머지(CMake, Inno Setup `.iss`, `__version__`, 플러그인 `moduleinfo.json`, 실행 파일의 ProductVersion)를 거기서 읽게 한다. 손으로 여러 곳을 고치면 반드시 하나가 남는다.
- 같은 버전 번호로 다른 파일을 다시 내지 않는다. 고치면 수 번호를 올린다.

## 2. 절차

1. **변경 기록**: `CHANGELOG.md`에 `## 1.3.0` 항목. `### 추가 / ### 수정 / ### 알려진 문제`. 고객이 읽는 말로(“96 kHz에서 톤이 밝아지던 문제 수정”).
2. **버전 올리기**: 원본 한 곳을 바꾸고 커밋, 태그 `v1.3.0`.
3. **깨끗한 빌드**: 작업 폴더가 아니라 태그를 새로 받은 곳에서(`git worktree add`, CI). 빌드 산출물만 `dist/`로.
4. **서명**: Windows는 `signtool sign /tr <타임스탬프 서버> /fd sha256`, macOS는 `codesign` + `notarytool`. 서명하지 않으면 고객 화면에 SmartScreen·Gatekeeper 경고가 뜬다.
5. **체크섬**: 서명한 **뒤에** `SHA256SUMS.txt`를 만든다(`release_check.py --write-sums`). 서명 전에 만들면 해시가 맞지 않는다.
6. **검사**:
   ```bash
   python scripts/release_check.py . --version 1.3.0 --install-cmd "unzip -q {artifact} -d {tmp} && {tmp}/app --version"
   ```
   `--version`은 **지금 내보내려는 번호**를 적는다. 빼면 가장 많이 나온 값을 기준으로 삼는데, 올리다 만 경우에는 옛 번호가 기준이 될 수 있다.
7. **올리기**: `gh release create v1.3.0 dist/* --notes-file <변경 기록 발췌>`. 판매 페이지(BISTUSSHOP 등)에는 버전, 날짜, 체크섬, 시스템 요구 사항, 변경 기록 링크를 같이 둔다.
8. **되돌리기 준비**: 바로 전 버전 파일과 링크를 남겨 둔다. 문제가 생기면 다운로드 링크를 전 버전으로 돌리고, 고친 뒤 수 번호를 올려 다시 낸다.

## 3. 아카이브에 들어가면 안 되는 것

| 종류 | 예 | 왜 |
|---|---|---|
| 비밀값 | `.env`, `*.pem`, `id_rsa`, API 키 문자열 | 한 번 배포되면 회수할 수 없다. 키를 바로 폐기하고 새로 발급 |
| 저장소 | `.git/` | 소스 전체와 기록이 같이 나간다 |
| 내 컴퓨터 경로 | `C:\Users\<이름>\…`, `/Users/<이름>/…` | 고객 컴퓨터에서 안 열리고, 이름이 드러난다 |
| 잡동사니 | `.DS_Store`, `__pycache__`, `node_modules`, `*.log` | 용량, 신뢰도 |
| 빠지면 안 되는 것 | `LICENSE`, 제3자 고지(`NOTICE`) | 라이선스 의무 |

## 4. 의도 이탈 제거

- **받는 그대로**: 올린 뒤 판매 페이지나 Release 페이지에서 **실제로 내려받아**, 체크섬을 비교하고, 깨끗한 컴퓨터(또는 새 사용자 계정·VM)에서 설치하고, 프로그램 안의 버전 표시와 변경 기록의 첫 항목을 직접 확인한다. 플러그인이면 DAW에서 다시 스캔해 새 버전이 잡히는지 본다.
- 요청에 없던 변경(설치 경로 변경, 새 권한 요구, 기본 설정 초기화)이 들어갔으면 이탈이다. 되돌리거나 변경 기록의 "변경" 항목에 명시한다.
- 고객이 먼저 찾은 문제(예: 설치 뒤 옛 버전이 뜸)는 `release_check.py`에 그 경우를 잡는 검사를 더한다. 예: `--install-cmd`의 버전 확인이 바로 그 경우다.

## 5. 검사

```bash
python scripts/release_check.py <프로젝트> [--dist dist] --version X.Y.Z [--previous 이전dist] [--expect-signed]
                                 [--install-cmd "... {artifact} ... {tmp} ..."] [--write-sums]
```

| 항목 | 판정 |
|---|---|
| 버전 불일치: package.json, pyproject, setup.cfg, Cargo, CMakeLists(project·juce_add_plugin), `.iss`, `__version__`, VERSION, moduleinfo.json, git 태그, 실행 파일 ProductVersion | FAIL |
| 변경 기록에 이 버전 항목이 없음, 비었음, TODO/TBD | FAIL |
| `dist`가 비었음, 파일 이름에 버전이 없음(예전 빌드) | FAIL |
| SHA256SUMS가 있는데 해시가 다르거나 빠진 파일 | FAIL |
| 아카이브 안의 비밀값, `.git` | FAIL |
| 설치 시험 실패, 설치한 프로그램이 다른 버전을 말함 | FAIL |
| `--expect-signed`인데 Windows 실행 파일에 인증서 테이블 없음 | FAIL |
| SHA256SUMS 없음, 서명 없음, 잡동사니, 내 컴퓨터 경로, LICENSE 없음, 전 버전보다 25% 넘게 커짐, X.Y.Z 아님 | WARN |

서명 검사는 인증서 테이블이 **있는지만** 본다. 유효한지는 Windows에서 `signtool verify /pa /v`, macOS에서 `spctl -a -vv`로 확인한다.
