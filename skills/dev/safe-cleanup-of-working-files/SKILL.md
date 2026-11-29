---
name: safe-cleanup-of-working-files
description: 테스트 잔여물, 임시 출력, 옛 빌드를 프로젝트·공유 폴더에서 지울 때 사용. 먼저 크기·정체와 함께 목록을 보이고 승인받은 것만 되돌릴 수 있게 옮기고, cleanup.py로 SAFE/REVIEW 분류, _to_delete/로 이동, 되돌리기, 설치 빌드 백업을 하고, 지운 뒤 프로젝트가 그대로 돌아가는지 확인한다.
license: MIT
---

# Safe Cleanup of Working Files

정리는 공간을 비우는 일이 아니라 **아무것도 잃지 않고** 공간을 비우는 일이다. 지운 다음에야 필요했다는 걸 알면 늦다.

**고정할 것**: 지우기 전에 목록을 보이고 승인받는다, 원본·릴리스·인계 문서·최종 결과는 목록에 올리지 않는다, 지우지 않고 옮긴다(되돌릴 수 있게), 안전 검사를 우회하지 않는다.
**변수로 둘 것**: 오래됨 기준(`--older-days`), SAFE/REVIEW 패턴 목록, 옮길 위치, 기록 파일.

## 절차

1. **목록**: 후보를 크기와 정체와 함께 나열한다. 지우기 전에 대상을 직접 확인한다.
2. **나누기**: 확실히 버려도 되는 것(SAFE: 다시 만들 수 있는 캐시·임시 파일)과 아직 필요할 수 있는 것(REVIEW: 빌드·출력 폴더, 오래된 로그·영상·압축 파일)을 나눈다. REVIEW는 항목별 명시적 승인 없이 옮기지 않는다.
3. **옮기기**: 승인된 것만 `_to_delete/<시각>/`로 옮긴다. 비우는 건 사용자가 한다. 안전 검사가 막으면 우회하지 말고 정확한 경로를 사용자에게 준다.
4. **백업**: 설치·배포된 빌드를 교체하기 전에는 `.bak` 사본을 두고 되돌리는 방법을 적는다.
5. **기록**: 옮긴 것과 확보한 용량을 progress.md에 남긴다.
6. **받는 그대로 확인**: 아래 의도 이탈 제거.

## 의도 이탈 제거

- **받는 그대로**: 정리한 뒤 사용자가 받는 것은 줄어든 폴더가 아니라 **여전히 돌아가는 프로젝트**다. 옮긴 뒤 프로젝트의 빌드·테스트·실행 명령을 한 번 돌려 전과 같이 되는지 확인하고, 설치된 빌드를 바꿨으면 호스트(DAW, 브라우저)에서 실제로 열어 본다. 안 되면 `cleanup.py undo`로 되돌린다.
- 승인 목록에 없던 것이 옮겨졌거나, 보호 대상(원본, 릴리스, 인계 문서, `.env`)이 목록에 올라왔으면 이탈이다. `→ 없앰`(되돌림) 또는 `→ 명세에 추가: 이유`.
- 사람이 먼저 찾은 "지우면 안 되는데 목록에 오른 것"은 `PROTECT`/`PROTECT_FILES` 패턴에 더한다.

## 검사

경로는 이 스킬 폴더 기준이다.

```bash
python scripts/cleanup.py scan <dir> [--older-days 14]   # 1·2단계: 목록과 크기, SAFE/REVIEW 분류 (삭제 없음)
python scripts/cleanup.py apply <dir>/cleanup-plan.json  # 3·5단계: 승인 후 SAFE만 _to_delete/로 이동 + progress.md 기록
python scripts/cleanup.py apply <plan> --include-review  # REVIEW까지 이동 (사용자가 항목을 승인한 경우에만)
python scripts/cleanup.py undo <dir>/_to_delete/<시각>    # 되돌리기
python scripts/cleanup.py backup <설치된 빌드 경로>        # 4단계: .bak 사본과 복원 방법
```

| 항목 | 동작 |
|---|---|
| 캐시·임시 파일(`__pycache__`, `.pytest_cache`, `*.tmp`, `.DS_Store` 등) | SAFE로 분류 |
| 빌드·출력 폴더, 오래된 로그·영상·압축 파일, `node_modules` | REVIEW로 분류, `--include-review` 없이는 옮기지 않음 |
| raw/, src/, release/, docs/, progress.md, CLAUDE.md, README, 최종본(final·최종), 설치 파일(.vst3·.exe·.msi·.dmg), .env, package.json, `*.lock` | 목록에 올리지 않음 |
| 이동이 권한·잠금으로 막힘 | [BLOCKED]로 표시, 우회하지 않음 |
| 삭제 | 하지 않음. `_to_delete/`를 비우는 건 사용자 |

- `scan` 결과를 사용자에게 그대로 보여 주고 승인을 받은 뒤에만 `apply`한다.
