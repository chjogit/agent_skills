---
name: explainable-modeling
description: 분류·회귀·예측 모델이나 AI 판단 로직(LLM 에이전트 포함)을 만들거나 고를 때 사용. 단순한 기준 모델부터 시작해 복잡도를 올릴 때마다 성능 개선을 숫자로 남기고(model_ladder.py), 예측마다 근거(변수 기여도·추론 경로·출처)를 함께 내보내는지 검사한다(check_explain.py).
license: MIT
---

# Explainable Modeling

모델이 "왜 그 답을 냈는가"에 답하지 못하면, 결과가 맞아도 쓰기 어렵다. 이 스킬은 **두 가지를 고정한다.**

1. **복잡도를 올릴 때마다 근거를 숫자로 남긴다.** 기준 모델보다 나아진 만큼만 복잡해진다.
2. **예측마다 근거를 같이 내보낸다.** 변수 기여도, 추론 단계, 참고한 출처.

**고정할 것**: 평가 지표, 검증 방식(같은 분할·같은 기간), 최소 개선 폭, 설명 필드 형식.
**변수로 둘 것**: 알고리즘, 하이퍼파라미터, 피처 조합, 프롬프트.

## 1. 기준 모델부터: 복잡도 사다리

1. **0단계는 규칙 또는 선형 모델**이다. 평균·직전 값·이동평균 같은 상수·규칙 모델, 또는 선형·로지스틱 회귀.
2. 한 칸씩 올린다: 규칙 → 선형 → 트리 → 앙상블(GBM 등) → 신경망 → LLM.
3. 올릴 때마다 `ladder.json`에 한 줄을 남긴다: 이름, 복잡도, 점수, **왜 올렸는가**(무엇이 부족했나).
4. 개선 폭이 `min_gain`(기본 상대 2%)보다 작으면 그 칸은 정당화되지 않는다. 최종 선택은 **최고 점수에서 `min_gain` 이내인 모델 중 가장 단순한 것**이다.
5. 교차검증 점수(`folds`)가 있으면 개선 폭이 점수 흔들림(표준편차)보다 작은지도 본다.

```json
{
  "metric": "rmse", "higher_is_better": false, "min_gain": 0.02,
  "steps": [
    {"name": "직전 값", "complexity": "rule", "score": 4.10},
    {"name": "선형회귀", "complexity": "linear", "score": 3.20, "reason": "추세·계절성 반영 필요"},
    {"name": "LightGBM", "complexity": "ensemble", "score": 2.70, "reason": "금리×업종 상호작용이 선형으로 안 잡힘",
     "folds": [2.6, 2.8, 2.7], "explain": "shap", "chosen": true}
  ]
}
```

```bash
python scripts/model_ladder.py ladder.json
```

## 2. 예측마다 근거를 내보낸다

- **정형 데이터 모델**: 예측값 옆에 변수 기여도를 담는다(SHAP, 선형 계수×값, 트리 기여도). `base_value`가 있으면 `base_value + 기여도 합 = 예측값`이 맞아야 한다.
- **LLM·에이전트 판단**: 결론 옆에 추론 단계(`steps`)와 참고한 근거(`evidence`: 문서 id, 표, 수치)를 담는다.
- 상위 기여 변수 3~5개만 사람에게 보여 주고, 전체는 파일로 남긴다.

```json
{"id": "005930", "prediction": 0.71, "base_value": 0.40,
 "contributions": {"PER_rel": 0.18, "momentum_3m": 0.09, "debt_ratio": 0.04}}
{"id": "q-12", "prediction": "매수 의견 유지", "steps": ["실적 컨센서스 대비 +8%", "업종 평균 PER 하회"],
 "evidence": ["core.financials:005930:2026Q3", "rag.news:8812"]}
```

```bash
python scripts/check_explain.py predictions.jsonl [--min-features 1] [--tol 0.01]
```

CSV도 된다: `contrib_<변수>` 열을 기여도로, `base_value`·`prediction` 열을 그대로 읽는다.

## 3. 의도 이탈 제거

- **받는 그대로**: 받는 사람은 학습 노트북이 아니라 **예측 하나와 그 근거**를 본다(에이전트 답변, 리포트, 화면의 점수). 실제 입력 몇 개로 예측을 내 그 화면 그대로 읽어 보고, 근거만 보고 왜 그 답인지 설명할 수 있는지, 출처를 따라가면 그 값이 실제로 있는지 확인한다.
- 요청에 없던 것(지어낸 수치, 출처 없는 문장, 쓰지 않은 변수의 기여도, 사다리를 건너뛴 복잡한 모델)이 보이면 `→ 없앰` 또는 `→ 명세에 추가: 이유`.
- 사람이 먼저 찾은 엉뚱한 근거(예: 날짜 열이 1위 기여도)는 그 종류를 잡는 검사를 `check_explain.py`에 더한다.

## 4. KIC에서 쓸 때

- 수익률·리스크 회귀, 등급 분류처럼 Neon `core` 데이터로 학습하는 모델은 사다리를 먼저 채운다. 데이터 탐색과 결측치 규칙은 `kic-data-explore-clean`을 따른다.
- 에이전트 답변은 `evidence`에 `스키마.테이블:키` 형식으로 출처를 남긴다. 숫자를 만들지 않는다.

## 검사

경로는 이 스킬 폴더 기준이다.

```bash
python scripts/model_ladder.py ladder.json
python scripts/check_explain.py predictions.jsonl [--min-features 1] [--tol 0.01]
```

| 항목 | 도구 | 판정 |
|---|---|---|
| 0단계가 규칙·선형이 아님 | `model_ladder.py` | FAIL |
| 복잡도를 올린 칸에 이유 없음 | `model_ladder.py` | FAIL |
| 개선 폭이 `min_gain` 미만인 칸 | `model_ladder.py` | WARN |
| 개선 폭이 교차검증 표준편차보다 작음 | `model_ladder.py` | WARN |
| 선택한 모델이 "최고 점수에서 `min_gain` 이내 중 가장 단순한 것"이 아님 | `model_ladder.py` | FAIL |
| 트리 이상 복잡도를 골랐는데 `explain` 방식 없음 | `model_ladder.py` | FAIL |
| 근거 필드(contributions / steps+evidence) 없는 예측 | `check_explain.py` | FAIL |
| `base_value + 기여도 합`이 예측값과 다름 | `check_explain.py` | WARN |
| LLM 판단에 단계는 있는데 출처 없음 | `check_explain.py` | FAIL |

검증 비교(A/B) 자체는 `test/independent-verification`의 `verify.py ab`로 하고, 그 결과 점수를 사다리에 옮긴다.
