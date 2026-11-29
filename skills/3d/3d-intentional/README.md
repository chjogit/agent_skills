# 3d-intentional

3D 에셋·씬(Blender, Unity, 웹 3D)을 만들거나 고칠 때 사용. 모든 요소가 서사·상호작용·공간 이해에 쓰이게 하고, 비파괴 작업(모디파이어·파라미터·지오메트리 노드)으로 되돌릴 수 있게 남기며, 메쉬 흐름을 기능(변형·정적)에 맞춘 뒤 blend_topology.py·blend_budget.py로 검사한다.

## 적용 전 / 후

<picture>
  <source media="(max-width: 700px)" srcset="docs/compare-narrow.png">
  <img src="docs/compare-wide.png" width="100%" alt="3d-intentional 적용 전과 후 비교. 아래에 같은 내용을 글로 적었습니다.">
</picture>

**같은 요청:** 리깅할 팔, 바닥, 지느러미 소품 세 개를 모델링해 줘.

### 적용 전: 결과만 남은 모델

팔 끝을 16각형 면으로 막아 굽히면 찌그러진다. 바닥은 Subdivision을 적용해 버려 2만 5천 면이 남았고, 지느러미는 한 엣지를 세 면이 공유한다.

예제: [`examples/before.blend`](examples/before.blend)

```console
$ python3 scripts/blend_topology.py examples/before.blend
object                      faces   ngon    tri  pole6+  stack
Arm                            18      2      0       0  armature  [deforming]
Ground                     25,600      0      0       0  —
Fin                             3      0      3       0  —
live modifier stacks: 1 objects; geometry-node groups: none
[WARN] Ground: 25,600 faces and no modifiers. If Subdivision/Mirror/Array/Bevel was applied, rebuild it as a live modifier or keep the low-poly source
[WARN] Fin: 1 loose vertices/edges (Mesh > Clean Up > Delete Loose)
[FAIL] Arm: 2 n-gons on a deforming mesh; they pinch when it bends. Use quads with edge loops around joints
[FAIL] Fin: 1 edges shared by 3+ faces (non-manifold); breaks normals, booleans, baking and printing
result: FAIL
```

→ exit **1**

```console
$ python3 scripts/blend_budget.py examples/before.blend -- --max-tris 20000
triangles: 51,263 (budget 20,000)
      51,200  Ground
          60  Arm
           3  Fin
materials in use: 0 (budget 10)
[FAIL] triangles 51,263 > 20,000
result: FAIL
```

→ exit **1**

### 적용 후: 과정이 남은 모델

팔은 사각면만, 굽는 곳에 엣지 루프를 쌓았다. 바닥은 10×10 원본에 Subdivision을 살려 두고, 지느러미 두께는 Solidify 모디파이어로 준다.

예제: [`examples/after.blend`](examples/after.blend)

```console
$ python3 scripts/blend_topology.py examples/after.blend
object                      faces   ngon    tri  pole6+  stack
Arm                            30      0      0       0  subsurf, armature  [deforming]
Ground                        100      0      0       0  subsurf
Fin                             1      0      0       0  solidify
live modifier stacks: 3 objects; geometry-node groups: none
result: PASS
```

→ exit **0**

```console
$ python3 scripts/blend_budget.py examples/after.blend -- --max-tris 20000
triangles: 3,452 (budget 20,000)
       3,200  Ground
         240  Arm
          12  Fin
materials in use: 0 (budget 10)
result: PASS
```

→ exit **0**

### 달라진 점

- 변형 메쉬의 n-각형 2개와 비다양체 엣지 1개가 없어졌다.
- 바닥의 원본 면 수가 25,600에서 100으로 줄었다. 디테일은 모디파이어 값 하나로 바꾼다.
- 살아 있는 모디파이어 스택이 1개에서 3개로 늘었다. 고칠 때 처음부터 다시 만들지 않는다.
- 웹용 예산(삼각형 2만 개) 안에 든다: 51,263개에서 3,452개로 줄었다.

### 직접 비교하기

저장소 루트에서:

```bash
cd skills/3d/3d-intentional
python3 scripts/blend_topology.py examples/before.blend
python3 scripts/blend_budget.py examples/before.blend -- --max-tris 20000
python3 scripts/blend_topology.py examples/after.blend
python3 scripts/blend_budget.py examples/after.blend -- --max-tris 20000
```

## 설치

```bash
npx skills add chjogit/agent_skills --skill 3d-intentional
```

`-g`를 붙이면 모든 프로젝트에 설치됩니다. 폴더 전체(SKILL.md, scripts/, examples/)가 복사되어 검사 코드를 바로 쓸 수 있습니다.
Node가 없으면 이 폴더(`3d-intentional/`)를 `~/.claude/skills/` (모든 프로젝트) 또는 `.claude/skills/` (한 프로젝트)에 복사합니다.

## 구성

- `SKILL.md`
- `docs/`
- `examples/`
- `scripts/`

---

<sub>이 README와 비교 그림은 저장소 루트에서 <code>python tools/before-after/build.py 3d-intentional</code>로 다시 만듭니다. 예제를 고친 뒤 실행하세요. 위 출력은 실제 실행 결과입니다.</sub>
