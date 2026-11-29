"""Rebuild examples/after/ladder.json and predictions.jsonl from scikit-learn's diabetes data.
Usage: python examples/make_examples.py   (needs scikit-learn)"""
import json, os
from sklearn.datasets import load_diabetes
from sklearn.dummy import DummyRegressor
from sklearn.ensemble import GradientBoostingRegressor
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import KFold, cross_val_score
from sklearn.tree import DecisionTreeRegressor

here = os.path.dirname(os.path.abspath(__file__))
X, y = load_diabetes(return_X_y=True, as_frame=True)
kf = KFold(5, shuffle=True, random_state=0)
steps = []
for name, cx, model, reason in [
    ("평균 예측", "constant", DummyRegressor(), None),
    ("선형회귀", "linear", LinearRegression(), "변수별 효과 반영"),
    ("결정트리", "tree", DecisionTreeRegressor(max_depth=4, random_state=0), "비선형 구간 확인"),
    ("GBM", "ensemble", GradientBoostingRegressor(random_state=0), "상호작용 반영"),
]:
    s = -cross_val_score(model, X, y, cv=kf, scoring="neg_root_mean_squared_error")
    step = {"name": name, "complexity": cx, "score": round(s.mean(), 2), "folds": [round(v, 2) for v in s]}
    if reason:
        step["reason"] = reason
    steps.append(step)
steps[1]["chosen"] = True
json.dump({"metric": "rmse", "higher_is_better": False, "min_gain": 0.02, "steps": steps},
          open(os.path.join(here, "after", "ladder.json"), "w"), ensure_ascii=False, indent=1)
lr = LinearRegression().fit(X, y)
with open(os.path.join(here, "after", "predictions.jsonl"), "w") as f:
    for i in range(5):
        row = X.iloc[i]
        contrib = {k: round(float(lr.coef_[j] * row[k]), 3) for j, k in enumerate(X.columns)}
        f.write(json.dumps({"id": i, "prediction": round(float(lr.predict(X.iloc[[i]])[0]), 3),
                            "base_value": round(float(lr.intercept_), 3), "contributions": contrib}) + "\n")
    f.write(json.dumps({"id": "q1", "prediction": "유지", "steps": ["선형회귀가 GBM보다 RMSE 3.3 낮음"],
                        "evidence": ["examples/after/ladder.json"]}, ensure_ascii=False) + "\n")
