---
name: 3d-intentional
description: 3D 에셋·씬(Blender, Unity, 웹 3D)을 만들거나 고칠 때 사용. 모든 요소가 서사·상호작용·공간 이해에 쓰이게 하고, 비파괴 작업(모디파이어·파라미터·지오메트리 노드)으로 되돌릴 수 있게 남기며, 메쉬 흐름을 기능(변형·정적)에 맞춘 뒤 blend_topology.py·blend_budget.py로 검사한다.
license: MIT
---

# 3D Intentional

**고정할 것**: 각 오브젝트의 역할(서사·상호작용·공간 이해), 변형 여부, 예산(삼각형·머티리얼·텍스처), 재질 언어.
**변수로 둘 것**: 세부 형태 값, 모디파이어 파라미터, 노드 입력값, 텍스처 해상도.

## Principles
- Every mesh has a reason to exist.
- Performance budget first.
- Consistent material language.
- Lighting that supports the mood, not decoration.
- No random geometry or "cool" effects without purpose.

## 1. 비파괴 작업: 결과보다 과정을 남긴다

모델링 결과물만 남으면 "어떻게, 왜 이렇게 만들었나"를 설명할 수 없고, 고칠 때 처음부터 다시 만든다.

- **생성기는 적용하지 않고 살려 둔다**: Subdivision, Mirror, Array, Bevel, Solidify, Boolean은 모디파이어 스택으로 둔다. 적용은 내보내기 직전, 내보내기용 사본에서만 한다.
- 반복·배치·변형 규칙은 **지오메트리 노드**로 만들고, 바꿀 값(개수, 간격, 높이, 시드)은 그룹 입력으로 뺀다. 입력 이름은 의미로 짓는다(`창문_간격`, `층수`).
- 꼭 적용해야 했다면 저차 원본을 `_src` 접미사로 숨긴 컬렉션에 남긴다.
- 모디파이어 순서도 설계다: 보통 Mirror → Array → Boolean → Bevel → Subdivision → (변형) Armature.

## 2. 기능에 맞는 메쉬 흐름 (Topology)

메쉬 선(엣지 루프)은 그 부분이 **무엇을 하는지**를 따른다.

| 부분 | 규칙 |
|---|---|
| **변형되는 메쉬**(리깅된 몸·얼굴, 셰이프 키) | 사각면만. 관절(팔꿈치·무릎·손가락)에는 굽힘 방향으로 엣지 루프 2~3줄. 눈·입은 동심원 루프. 6갈래 이상 극점은 움직이는 곳 밖으로 |
| **서브디비전할 하드서피스** | 사각면 위주, 모서리에 지지 루프 또는 Bevel 모디파이어. 곡면의 n-각형 금지 |
| **정적인 평면 패널** | 평평한 면의 n-각형·삼각형 허용. 실루엣을 만드는 곳에만 면을 쓴다 |
| **공통** | 한 엣지를 세 면 이상이 공유하지 않는다(비다양체). 떨어진 점·선, 면적 0인 면 없음 |

## 3. 실행할 코드

경로는 이 스킬 폴더 기준이다. 에셋을 Unity·웹으로 넘기기 전에 두 스크립트를 실행한다. GUI 없이 돈다. Blender 대신 `pip install bpy`로 받은 모듈로 `python scripts/<script>.py scene.blend -- ...`처럼 돌려도 된다.

```bash
blender -b scene.blend --python-exit-code 1 -P scripts/blend_topology.py -- [--deform Body,Face] [--dense 20000]
blender -b scene.blend --python-exit-code 1 -P scripts/blend_budget.py -- --max-tris 100000 --max-mats 10 --max-tex 2048
```

**blend_topology.py** — 변형 여부는 Armature 모디파이어·부모, 셰이프 키, `--deform` 목록으로 판단한다.

| 항목 | 판정 |
|---|---|
| 변형 메쉬의 n-각형 | FAIL |
| 변형 메쉬의 삼각형 10% 초과, 6갈래 이상 극점 | WARN |
| 세 면 이상이 공유하는 엣지(비다양체) | FAIL |
| 떨어진 점·선, 면적 0인 면 | WARN |
| 정적 메쉬의 n-각형 10% 초과 | WARN |
| 면 `--dense`개 이상인데 모디파이어·노드가 없음(생성기를 적용해 버린 흔적) | WARN |
| Subdivision 렌더 단계 3 초과 | WARN |

오브젝트마다 살아 있는 모디파이어 스택과 지오메트리 노드 그룹을 출력한다. 보고할 때 이 목록을 같이 붙인다.

**blend_budget.py** — 삼각형 수(모디파이어 적용 후, 상위 10개 오브젝트), 사용 중인 머티리얼 수, 텍스처 크기·2의 거듭제곱 여부·누락 파일, 적용 안 된 회전/스케일, 사용자 0인 데이터 블록.
- 기본값은 실시간 에셋 기준이다. 아바타는 `--max-tris 70000`, 모바일·웹은 더 낮게, 오프라인 렌더는 높게 잡는다.
- FAIL이면 데시메이트·머티리얼 통합·텍스처 축소 후 다시 돌린다. 각 메시가 존재하는 이유(서사·상호작용·공간 이해)는 직접 판단한다.
