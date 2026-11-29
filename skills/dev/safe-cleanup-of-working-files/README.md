# safe-cleanup-of-working-files

테스트 잔여물, 임시 출력, 옛 빌드를 프로젝트·공유 폴더에서 지울 때 사용. 먼저 크기·정체와 함께 목록을 보이고 승인받은 것만 되돌릴 수 있게 옮기고, cleanup.py로 SAFE/REVIEW 분류, _to_delete/로 이동, 되돌리기, 설치 빌드 백업을 하고, 지운 뒤 프로젝트가 그대로 돌아가는지 확인한다.

## 적용 전 / 후

<picture>
  <source media="(max-width: 700px)" srcset="docs/compare-narrow.png">
  <img src="docs/compare-wide.png" width="100%" alt="safe-cleanup-of-working-files 적용 전과 후 비교. 아래에 같은 내용을 글로 적었습니다.">
</picture>

**같은 요청:** 작업 폴더의 테스트 잔여물과 임시 파일을 정리해 줘.

### 적용 전: 확인 없이 지우는 정리

흔한 방식은 out/, renders/, 로그를 폴더째 rm -rf 하는 것이다. 이 폴더라면 out/ 안의 최종본 final-shorts-ep12.mp4도 같이 사라진다. 되돌릴 방법도 없다.

```console
$ find examples/workspace -type f | sort
examples/workspace/.pytest_cache/v/lastfailed
examples/workspace/cache.tmp
examples/workspace/out/final-shorts-ep12.mp4
examples/workspace/progress.md
examples/workspace/render.log
examples/workspace/renders/draft-01.mp4
examples/workspace/renders/draft-02.mp4
examples/workspace/src/render.py
examples/workspace/test-results/report.html
```

→ exit **0**

### 적용 후: 목록부터 보여 주고, 승인받고, 되돌릴 수 있게

scan은 아무것도 지우지 않는다. 다시 만들 수 있는 것(SAFE)과 확인이 필요한 것(REVIEW)을 나누고, 최종본이 든 폴더는 통째로 올리지 않는다.

```console
$ python3 scripts/cleanup.py scan examples/workspace --older-days 0 --out examples/cleanup-plan.json
SAFE (3 items, 29B)
       14B  test-results  [regenerable cache]
       12B  cache.tmp  [temp/editor file]
        3B  .pytest_cache  [regenerable cache]
REVIEW (2 items, 68.4KB)  -- needs explicit approval
    68.4KB  renders  [build/output folder (old)]
       11B  render.log  [older than 0 days]
PROTECTED inside candidate folders (folder not listed whole; its other files were checked one by one)
  out/  keeps out/final-shorts-ep12.mp4
plan: examples/cleanup-plan.json  (nothing deleted)
```

→ exit **0**

### 달라진 점

- 최종본이 든 out/은 후보에서 빠지고 'PROTECTED'로 따로 표시된다.
- REVIEW 항목은 --include-review로 명시적으로 승인해야 옮겨진다.
- apply는 지우지 않고 _to_delete/<시각>/으로 옮긴다. undo 한 번으로 되돌릴 수 있다.

### 직접 비교하기

저장소 루트에서:

```bash
cd skills/dev/safe-cleanup-of-working-files
find examples/workspace -type f | sort
python3 scripts/cleanup.py scan examples/workspace --older-days 0 --out examples/cleanup-plan.json
```

## 설치

```bash
npx skills add chjogit/agent_skills --skill safe-cleanup-of-working-files
```

`-g`를 붙이면 모든 프로젝트에 설치됩니다. 폴더 전체(SKILL.md, scripts/, examples/)가 복사되어 검사 코드를 바로 쓸 수 있습니다.
Node가 없으면 이 폴더(`safe-cleanup-of-working-files/`)를 `~/.claude/skills/` (모든 프로젝트) 또는 `.claude/skills/` (한 프로젝트)에 복사합니다.

## 구성

- `SKILL.md`
- `docs/`
- `examples/`
- `scripts/`

---

<sub>이 README와 비교 그림은 저장소 루트에서 <code>python tools/before-after/build.py safe-cleanup-of-working-files</code>로 다시 만듭니다. 예제를 고친 뒤 실행하세요. 위 출력은 실제 실행 결과입니다.</sub>
