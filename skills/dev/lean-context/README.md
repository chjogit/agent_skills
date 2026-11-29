# lean-context

토큰을 아끼고 싶을 때, 긴 테스트·빌드 로그나 명령 출력을 에이전트가 읽기 전에, 또는 답이 장황하다는 말을 들었을 때 사용. trim_log.py로 로그를 실패 블록·경고 한 번·요약 줄만 남기게 줄이고, 답은 결론 먼저, 군말 없이 쓴다.

## 적용 전 / 후

<picture>
  <source media="(max-width: 700px)" srcset="docs/compare-narrow.png">
  <img src="docs/compare-wide.png" width="100%" alt="lean-context 적용 전과 후 비교. 아래에 같은 내용을 글로 적었습니다.">
</picture>

**같은 요청:** 테스트 돌려 보고 뭐가 깨졌는지 알려 줘.

### 적용 전: 로그를 통째로 읽는다

391줄, 약 6,000토큰. 대부분은 통과한 테스트 310줄과 같은 경고 48줄이다. 실패 2개는 그 사이에 묻혀 있다.

예제: [`examples/pytest.log`](examples/pytest.log)

```console
$ wc -l examples/pytest.log
391 examples/pytest.log
```

→ exit **0**

```console
$ grep -c PASSED examples/pytest.log
309
```

→ exit **0**

### 적용 후: 다음 행동을 정하는 줄만 읽는다

실패 블록 두 개(기대값과 실제값, 파일:줄), 경고는 한 줄에 횟수, 요약 한 줄. 같은 로그에서 약 270토큰.

```console
$ python3 scripts/trim_log.py examples/pytest.log
tests/test_coupon.py::test_coupon_07 FAILED [ 22%]
…
tests/test_pricing.py::test_pricing_18 FAILED [ 75%]
…
    def test_coupon_07():
        cart = Cart(items=[Item("plugin", 49.00)])
        cart.apply("WELCOME10")
>       assert cart.total == 44.10
E       assert 49.0 == 44.1
E        +  where 49.0 = <Cart items=1>.total
…
tests/test_coupon.py:88: AssertionError
____________________________ test_pricing_18 ____________________________
…
    def test_pricing_18():
        price = localized_price(49.00, "KRW")
>       assert price == "₩65,000"
E       AssertionError: assert '₩64,999' == '₩65,000'
…
tests/test_pricing.py:142: AssertionError
…
src/shop/money.py:12: DeprecationWarning: float money is deprecated; use Decimal   (×48)
…
  warnings.warn(msg, DeprecationWarning)
-- Docs: https://docs.pytest.org/en/stable/how-to/capture-warnings.html
…
FAILED tests/test_coupon.py::test_coupon_07 - assert 49.0 == 44.1
FAILED tests/test_pricing.py::test_pricing_18 - AssertionError: assert '₩64,999' == '₩65,000'
============ 2 failed, 310 passed, 48 warnings in 6.42s ============
kept 29 of 391 lines, ~6042 -> ~272 tokens
```

→ exit **0**

### 달라진 점

- 읽는 양이 391줄에서 29줄로, 약 6,042토큰에서 약 272토큰으로 줄었다.
- 같은 DeprecationWarning 48줄이 한 줄 (×48)로 남았다.
- 실패한 두 테스트의 파일:줄, 기대값, 실제값은 그대로 남았다.

### 직접 비교하기

저장소 루트에서:

```bash
cd skills/dev/lean-context
wc -l examples/pytest.log
grep -c PASSED examples/pytest.log
python3 scripts/trim_log.py examples/pytest.log
```

## 설치

```bash
npx skills add chjogit/agent_skills --skill lean-context
```

`-g`를 붙이면 모든 프로젝트에 설치됩니다. 폴더 전체(SKILL.md, scripts/, examples/)가 복사되어 검사 코드를 바로 쓸 수 있습니다.
Node가 없으면 이 폴더(`lean-context/`)를 `~/.claude/skills/` (모든 프로젝트) 또는 `.claude/skills/` (한 프로젝트)에 복사합니다.

## 구성

- `SKILL.md`
- `docs/`
- `examples/`
- `scripts/`

---

<sub>이 README와 비교 그림은 저장소 루트에서 <code>python tools/before-after/build.py lean-context</code>로 다시 만듭니다. 예제를 고친 뒤 실행하세요. 위 출력은 실제 실행 결과입니다.</sub>
