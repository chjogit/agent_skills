---
name: safe-cleanup-of-working-files
description: 테스트 잔여물, 임시 출력, 옛 빌드를 지울 때 먼저 목록을 보이고 승인받고 되돌릴 수 있게 한다. Use when deleting test leftovers, temp outputs or old builds from a project or shared folder.
license: MIT
---

# Safe Cleanup of Working Files

1. 후보를 크기와 정체와 함께 나열한다. 지우기 전에 대상을 직접 확인한다.
2. 확실히 버려도 되는 것과 아직 필요할 수 있는 것(원본, 릴리스 산출물, 인계 문서, 최종 결과)을 나눈다. 후자는 명시적 승인 없이 지우지 않는다.
3. 승인된 것만 지운다. 안전 검사가 삭제를 막으면 우회하지 말고 정확한 목록과 경로를 사용자에게 주어 직접 지우게 한다.
4. 설치·배포된 빌드를 교체하기 전에는 .bak 사본을 두고 되돌리는 방법을 적는다.
5. 지운 것과 확보한 용량을 progress.md에 기록한다.

## 실행할 코드
경로는 이 스킬 폴더 기준이다.

```bash
python scripts/cleanup.py scan <dir> [--older-days 14]   # 1·2단계: 목록과 크기, SAFE/REVIEW 분류 (삭제 없음)
python scripts/cleanup.py apply <dir>/cleanup-plan.json  # 3·5단계: 승인 후 SAFE만 _to_delete/로 이동 + progress.md 기록
python scripts/cleanup.py apply <plan> --include-review  # REVIEW까지 이동 (사용자가 항목을 승인한 경우에만)
python scripts/cleanup.py undo <dir>/_to_delete/<시각>    # 되돌리기
python scripts/cleanup.py backup <설치된 빌드 경로>        # 4단계: .bak 사본과 복원 방법
```
- `scan` 결과를 사용자에게 그대로 보여 주고 승인을 받은 뒤에만 `apply`한다.
- SAFE: 다시 만들 수 있는 캐시·임시 파일. REVIEW: 빌드·출력 폴더, 오래된 로그·영상·압축 파일. raw/, src/, release/, docs/, progress.md, CLAUDE.md, README, 최종본(final·최종), 설치 파일(.vst3·.exe), .env는 목록에 아예 올리지 않는다.
- `apply`는 지우지 않고 `_to_delete/<시각>/`로 옮긴다. 비우는 건 사용자가 한다. 이동이 막히면 [BLOCKED]로 표시되니 우회하지 말고 그 경로를 사용자에게 준다.
