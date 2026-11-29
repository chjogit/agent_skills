# explainable-modeling

분류·회귀·예측 모델이나 AI 판단 로직(LLM 에이전트 포함)을 만들거나 고를 때 사용. 단순한 기준 모델부터 시작해 복잡도를 올릴 때마다 성능 개선을 숫자로 남기고(model_ladder.py), 예측마다 근거(변수 기여도·추론 경로·출처)를 함께 내보내는지 검사한다(check_explain.py).

## 적용 전 / 후

<picture>
  <source media="(max-width: 700px)" srcset="docs/compare-narrow.png">
  <img src="docs/compare-wide.png" width="100%" alt="explainable-modeling 적용 전과 후 비교. 아래에 같은 내용을 글로 적었습니다.">
</picture>

**같은 요청:** 당뇨 진행도(scikit-learn diabetes)를 예측하는 모델을 만들어 줘.

### 적용 전: 바로 GBM, 예측값만

기준 모델 없이 GBM 하나를 골랐다. 더 단순한 모델보다 나은지 알 수 없고, 예측마다 이유가 없다.

예제: [`examples/before/predictions.jsonl`](examples/before/predictions.jsonl)

```console
$ python3 scripts/model_ladder.py examples/before/ladder.json
metric: rmse (lower is better), min_gain 2%
 #  name                   complexity     score  gain vs best prev  note
 0  GBM                    ensemble       57.86                  —
best score: GBM  recommended (simplest within 2% of best): GBM
[FAIL] ladder needs at least a baseline and one candidate
[FAIL] step 0 'GBM' is ensemble: start with a rule or linear baseline
[FAIL] chosen 'GBM' is ensemble: add 'explain' (shap, tree contributions, attention/evidence) so each prediction can say why
result: FAIL (3 fail, 0 warn)
```

→ exit **1**

```console
$ python3 scripts/check_explain.py examples/before/predictions.jsonl
records: 6  with contributions: 0  with reasoning+evidence: 0
[FAIL] 0: prediction without reasons (add contributions, or steps + evidence)
[FAIL] 1: prediction without reasons (add contributions, or steps + evidence)
[FAIL] 2: prediction without reasons (add contributions, or steps + evidence)
[FAIL] 3: prediction without reasons (add contributions, or steps + evidence)
[FAIL] 4: prediction without reasons (add contributions, or steps + evidence)
[FAIL] ... and 1 more
result: FAIL (6 fail, 0 warn)
```

→ exit **1**

### 적용 후: 기준 모델부터 올린 사다리

평균 → 선형 → 트리 → GBM을 5겹 교차검증으로 비교했다. 이 데이터에서는 선형회귀가 가장 좋았고, 예측마다 변수 기여도를 낸다.

예제: [`examples/after/predictions.jsonl`](examples/after/predictions.jsonl)

```console
$ python3 scripts/model_ladder.py examples/after/ladder.json
metric: rmse (lower is better), min_gain 2%
 #  name                   complexity     score  gain vs best prev  note
 0  평균 예측              constant       76.93                  —
 1  선형회귀               linear         54.53             +29.1%
 2  결정트리               tree           64.48             -18.2%  not justified
 3  GBM                    ensemble       57.86              -6.1%  not justified
best score: 선형회귀  recommended (simplest within 2% of best): 선형회귀
[WARN] step 2 '결정트리': gain -18.2% < min_gain 2%; extra complexity not justified
[WARN] step 3 'GBM': gain -6.1% < min_gain 2%; extra complexity not justified
result: PASS (0 fail, 2 warn)
```

→ exit **0**

```console
$ python3 scripts/check_explain.py examples/after/predictions.jsonl
records: 6  with contributions: 5  with reasoning+evidence: 1
result: PASS (0 fail, 0 warn)
```

→ exit **0**

### 달라진 점

- 실제 점수로 보면 GBM(RMSE 57.86)이 선형회귀(54.53)보다 나빴다. 복잡한 모델을 고를 근거가 없었다.
- 예측 하나하나가 '기준값 152 + 변수별 기여도 = 예측값'으로 설명된다.
- LLM 판단에는 추론 단계와 출처(evidence)를 요구한다.

### 직접 비교하기

저장소 루트에서:

```bash
cd skills/data/explainable-modeling
python3 scripts/model_ladder.py examples/before/ladder.json
python3 scripts/check_explain.py examples/before/predictions.jsonl
python3 scripts/model_ladder.py examples/after/ladder.json
python3 scripts/check_explain.py examples/after/predictions.jsonl
```

## 설치

```bash
npx skills add chjogit/agent_skills --skill explainable-modeling
```

`-g`를 붙이면 모든 프로젝트에 설치됩니다. 폴더 전체(SKILL.md, scripts/, examples/)가 복사되어 검사 코드를 바로 쓸 수 있습니다.
Node가 없으면 이 폴더(`explainable-modeling/`)를 `~/.claude/skills/` (모든 프로젝트) 또는 `.claude/skills/` (한 프로젝트)에 복사합니다.

## 구성

- `SKILL.md`
- `docs/`
- `examples/`
- `scripts/`

---

<sub>이 README와 비교 그림은 저장소 루트에서 <code>python tools/before-after/build.py explainable-modeling</code>로 다시 만듭니다. 예제를 고친 뒤 실행하세요. 위 출력은 실제 실행 결과입니다.</sub>
