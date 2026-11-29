# robust-testing

테스트를 쓰거나 고칠 때, 기능 구현 뒤 게이트로 사용. 구현이 아니라 사용자에게 보이는 행동을 검사하고 실패하면 무엇이 왜 깨졌는지 말하게 쓴 뒤, brittle_tests.py로 assertion 없는 테스트·호출만 확인하는 테스트·비공개 멤버 검사·sleep을, flaky_runs.py로 여러 번 돌려 결과가 흔들리는 테스트를 잡는다.

## 적용 전 / 후

<picture>
  <source media="(max-width: 700px)" srcset="docs/compare-narrow.png">
  <img src="docs/compare-wide.png" width="100%" alt="robust-testing 적용 전과 후 비교. 아래에 같은 내용을 글로 적었습니다.">
</picture>

**같은 요청:** 장바구니(Cart) 테스트를 써 줘.

### 적용 전: 구현을 따라 쓴 테스트

append가 불렸는지만 보고, 결과를 확인하지 않고, 내부 변수 _items를 들여다보고, sleep으로 기다린다. 세 개 다 통과하지만 계산이 틀려도 통과한다.

예제: [`examples/before/test_cart.py`](examples/before/test_cart.py)

```console
$ python3 scripts/brittle_tests.py examples/before
[BRITTLE] examples/before/test_cart.py:7 test_add_calls_append: only checks that something was called
[BRITTLE] examples/before/test_cart.py:14 test_total_runs: no assertion
[BRITTLE] examples/before/test_cart.py:14 test_total_runs: uses time.sleep (flaky, use a fake clock or wait-for)
[BRITTLE] examples/before/test_cart.py:21 test_items_are_stored: asserts on a private member
findings: 4
```

→ exit **1**

```console
$ cd examples && python3 -m pytest -q before
...                                                                      [100%]
3 passed in 0.51s
```

→ exit **0**

### 적용 후: 행동을 확인하는 테스트

세금 포함 합계, 빈 장바구니, 잘못된 입력 거부. 사용자가 보는 결과만 확인한다.

예제: [`examples/after/test_cart.py`](examples/after/test_cart.py)

```console
$ python3 scripts/brittle_tests.py examples/after
findings: 0
```

→ exit **0**

```console
$ cd examples && python3 -m pytest -q after
....                                                                     [100%]
4 passed in 0.01s
```

→ exit **0**

```console
$ python3 scripts/flaky_runs.py "python3 -m pytest -q -rA -p no:cacheprovider after" --runs 3 --cwd examples
run 1: exit 0, tests seen 4
run 2: exit 0, tests seen 4
run 3: exit 0, tests seen 4
tests: 4, flaky: 0, runs: 3
```

→ exit **0**

### 달라진 점

- 깨지기 쉬운 테스트 4건에서 0건으로 줄었다.
- total()이 틀리면 이제 테스트가 실패한다. 전에는 통과했다.
- sleep 0.5초가 사라졌다.
- 같은 테스트를 세 번 돌려도 결과가 같다(흔들리는 테스트 0건).

### 직접 비교하기

저장소 루트에서:

```bash
cd skills/test/robust-testing
python3 scripts/brittle_tests.py examples/before
cd examples && python3 -m pytest -q before
python3 scripts/brittle_tests.py examples/after
cd examples && python3 -m pytest -q after
python3 scripts/flaky_runs.py "python3 -m pytest -q -rA -p no:cacheprovider after" --runs 3 --cwd examples
```

## 설치

```bash
npx skills add chjogit/agent_skills --skill robust-testing
```

`-g`를 붙이면 모든 프로젝트에 설치됩니다. 폴더 전체(SKILL.md, scripts/, examples/)가 복사되어 검사 코드를 바로 쓸 수 있습니다.
Node가 없으면 이 폴더(`robust-testing/`)를 `~/.claude/skills/` (모든 프로젝트) 또는 `.claude/skills/` (한 프로젝트)에 복사합니다.

## 구성

- `SKILL.md`
- `docs/`
- `examples/`
- `scripts/`

---

<sub>이 README와 비교 그림은 저장소 루트에서 <code>python tools/before-after/build.py robust-testing</code>로 다시 만듭니다. 예제를 고친 뒤 실행하세요. 위 출력은 실제 실행 결과입니다.</sub>
