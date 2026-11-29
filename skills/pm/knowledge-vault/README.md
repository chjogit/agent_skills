# knowledge-vault

Obsidian 같은 마크다운 노트 보관함(Second Brain)에 노트를 쓰거나 옮기거나 정리할 때 사용. 위키링크·임베드·속성(frontmatter)을 맞게 쓰고, vault_lint.py로 깨진 링크, 이름이 겹쳐 애매한 링크, 닫히지 않은 속성, 빠진 필수 속성, 고아 노트를 검사한다.

## 적용 전 / 후

<picture>
  <source media="(max-width: 700px)" srcset="docs/compare-narrow.png">
  <img src="docs/compare-wide.png" width="100%" alt="knowledge-vault 적용 전과 후 비교. 아래에 같은 내용을 글로 적었습니다.">
</picture>

**같은 요청:** Obsidian 보관함의 VocalTuner 노트들 정리해 줘.

### 적용 전: 앱에서는 대충 열리는 보관함

'라이선스'라는 노트가 두 폴더에 있어 링크가 어느 쪽으로 갈지 모른다. 없는 노트와 없는 그림을 가리키고, 속성 하나는 닫히지 않았다.

예제: [`examples/before/vault/projects/VocalTuner.md`](examples/before/vault/projects/VocalTuner.md)

```console
$ python3 scripts/vault_lint.py examples/before/vault --require tags,created
notes 5, files 0, links 4, orphans 3
[FAIL] areas/라이선스.md: missing property 'tags'
[FAIL] areas/라이선스.md: missing property 'created'
[FAIL] projects/VocalTuner.md:5: [[라이선스]] matches 2 notes: projects/라이선스.md, areas/라이선스.md
[FAIL] projects/VocalTuner.md:6: [[판매 페이지 v2]] points to no note
[FAIL] projects/VocalTuner.md:7: embed ![[screen.png]] has no file
[FAIL] projects/라이선스.md: frontmatter opens with --- and never closes
[FAIL] projects/라이선스.md: missing property 'tags'
[FAIL] projects/라이선스.md: missing property 'created'
[WARN] projects/VocalTuner.md: created '11/29' is not YYYY-MM-DD
[WARN] areas/라이선스.md: orphan (no links in or out)
[WARN] areas/회의 메모.md: orphan (no links in or out)
[WARN] projects/라이선스.md: orphan (no links in or out)
result: FAIL (8 fail, 4 warn)
```

→ exit **1**

### 적용 후: 링크를 따라가면 답이 나오는 보관함

겹친 이름은 '라이선스 정책'과 날짜 붙은 '라이선스 정책 2025'로 나눠 서로 링크했다. 없는 초안은 링크 대신 '아직 없음'으로 적었다.

예제: [`examples/after/vault/projects/VocalTuner.md`](examples/after/vault/projects/VocalTuner.md)

```console
$ python3 scripts/vault_lint.py examples/after/vault --require tags,created
notes 5, files 1, links 6, orphans 0
result: PASS (0 fail, 0 warn)
```

→ exit **0**

### 달라진 점

- FAIL 8개가 0개로: 애매한 링크, 없는 노트·그림, 닫히지 않은 속성, 빠진 속성을 고쳤다.
- 고아 노트 3개가 0개로: 모든 노트가 링크로 이어진다.
- 지난 정책은 지우지 않고 날짜 붙은 노트로 옮겼다.

### 직접 비교하기

저장소 루트에서:

```bash
cd skills/pm/knowledge-vault
python3 scripts/vault_lint.py examples/before/vault --require tags,created
python3 scripts/vault_lint.py examples/after/vault --require tags,created
```

## 설치

```bash
npx skills add chjogit/agent_skills --skill knowledge-vault
```

`-g`를 붙이면 모든 프로젝트에 설치됩니다. 폴더 전체(SKILL.md, scripts/, examples/)가 복사되어 검사 코드를 바로 쓸 수 있습니다.
Node가 없으면 이 폴더(`knowledge-vault/`)를 `~/.claude/skills/` (모든 프로젝트) 또는 `.claude/skills/` (한 프로젝트)에 복사합니다.

## 구성

- `SKILL.md`
- `docs/`
- `examples/`
- `scripts/`

---

<sub>이 README와 비교 그림은 저장소 루트에서 <code>python tools/before-after/build.py knowledge-vault</code>로 다시 만듭니다. 예제를 고친 뒤 실행하세요. 위 출력은 실제 실행 결과입니다.</sub>
