"""박리(Exfoliation) 불량 예측을 재현 가능한 방식으로 다시 수행한다.

원본 CSV의 두 번째 행을 실제 컬럼명으로 사용한다. 동일한 20개 입력
프로필은 학습과 시험에 함께 들어가지 않도록 그룹 분할한다. 실제 시간이나
lot 식별자는 없으므로, 이 분할은 임시 검증이며 현장 적용을 뜻하지 않는다.

실행:
    python 재현가능_분석_파이프라인.py
    python 재현가능_분석_파이프라인.py --output-root C:\\temp\\diecasting_check
"""

from __future__ import annotations

import argparse
import hashlib
import json
import platform
import sys
from datetime import datetime, timezone
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import sklearn
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    average_precision_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import StratifiedGroupKFold
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier


SEED = 42
TARGET = "target_exfoliation"
LAB_DIR = Path(__file__).resolve().parents[1]
RAW_PATH = LAB_DIR / "Data" / "원본 데이터 (Cavity 단위)" / "DieCasting_Quality_Raw_Data.csv"

FEATURES = [
    "Velocity_1",
    "Velocity_2",
    "Velocity_3",
    "High_Velocity",
    "Cylinder_Pressure",
    "Rapid_Rise_Time",
    "Biscuit_Thickness",
    "Clamping_Force",
    "Cycle_Time",
    "Pressure_Rise_Time",
    "Casting_Pressure",
    "Spray_Time",
    "Spray_1_Time",
    "Spray_2_Time",
    "Melting_Furnace_Temp",
    "Air_Pressure",
    "Coolant_Temp",
    "Coolant_Pressure",
    "Factory_Temp",
    "Factory_Humidity",
]

MODEL_SPECS = [
    ("logistic_regression", "로지스틱 회귀"),
    ("decision_tree", "의사결정나무"),
    ("random_forest", "랜덤 포레스트"),
    ("gradient_boosting", "그래디언트 부스팅"),
]
CONDITIONS = [
    ("no_augmentation", "미증강"),
    ("random_oversampling", "무작위 과표집"),
]


def csv_write(frame: pd.DataFrame, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    frame.to_csv(path, index=False, encoding="utf-8-sig")


def text_write(text: str, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.rstrip() + "\n", encoding="utf-8")


def json_write(value: object, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(value, ensure_ascii=False, indent=2, default=str) + "\n",
        encoding="utf-8",
    )


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for block in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def read_records() -> tuple[pd.DataFrame, dict[str, object]]:
    """원본의 장식용 첫 줄을 건너뛰고 분석 레코드를 만든다."""
    if not RAW_PATH.exists():
        raise FileNotFoundError(f"원본 CSV가 없습니다: {RAW_PATH}")

    raw = pd.read_csv(RAW_PATH, header=1)
    raw.columns = raw.columns.astype(str).str.strip()
    required = {"id", "Shot", "Exfoliation_1", "Exfoliation_2", *FEATURES}
    missing = sorted(required - set(raw.columns))
    if missing:
        raise ValueError(f"원본 CSV에 필수 열이 없습니다: {missing}")

    numeric_columns = ["id", "Shot", "Exfoliation_1", "Exfoliation_2", *FEATURES]
    for column in numeric_columns:
        raw[column] = pd.to_numeric(raw[column], errors="coerce")
    if raw["id"].isna().any() or raw["Shot"].isna().any():
        raise ValueError("id 또는 Shot에 숫자로 바꿀 수 없는 값이 있습니다.")

    records = raw[["id", "Shot", *FEATURES]].copy()
    # 기존 산출물의 정의와 맞춰, 0이 아닌 박리 코드는 불량으로 본다.
    records[TARGET] = (
        (raw["Exfoliation_1"].fillna(0) != 0)
        | (raw["Exfoliation_2"].fillna(0) != 0)
    ).astype(int)

    # 수치가 같은 입력은 같은 그룹으로 묶는다. 그 결과 시험 성능이 과대평가되는
    # 직접적인 중복 입력 누수를 막는다.
    profile_values = records[FEATURES].astype("string").fillna("<MISSING>")
    profile_key = profile_values.agg("\x1e".join, axis=1)
    profile_code, _ = pd.factorize(profile_key, sort=False)
    records["feature_profile_group"] = profile_code.astype(int)

    quality = {
        "raw_rows": int(len(raw)),
        "record_rows": int(len(records)),
        "unique_id_count": int(records["id"].nunique()),
        "unique_shot_counter_count": int(records["Shot"].nunique()),
        "unique_feature_profile_count": int(records["feature_profile_group"].nunique()),
        "positive_count": int(records[TARGET].sum()),
        "positive_rate": float(records[TARGET].mean()),
        "missing_by_feature": {
            key: int(value) for key, value in records[FEATURES].isna().sum().items() if value
        },
        "exfoliation_1_codes": sorted(
            int(value) for value in raw["Exfoliation_1"].dropna().unique()
        ),
        "exfoliation_2_codes": sorted(
            int(value) for value in raw["Exfoliation_2"].dropna().unique()
        ),
    }
    return records, quality


def make_split(records: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, dict[str, object]]:
    """입력 프로필 그룹을 넘나들지 않는 약 80:20 층화 holdout을 만든다."""
    y = records[TARGET]
    groups = records["feature_profile_group"]
    splitter = StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=SEED)
    candidates = list(splitter.split(records[FEATURES], y, groups))

    overall_rate = float(y.mean())
    train_index, test_index = min(
        candidates,
        key=lambda indices: (
            abs(len(indices[1]) / len(records) - 0.20)
            + abs(float(y.iloc[indices[1]].mean()) - overall_rate)
        ),
    )
    train_records = records.iloc[train_index].copy().reset_index(drop=True)
    test_records = records.iloc[test_index].copy().reset_index(drop=True)

    overlap = set(train_records["feature_profile_group"]) & set(test_records["feature_profile_group"])
    if overlap:
        raise AssertionError("학습과 시험에 같은 입력 프로필이 섞였습니다.")

    manifest = pd.concat(
        [
            train_records[["id", "Shot", TARGET, "feature_profile_group"]].assign(split="train"),
            test_records[["id", "Shot", TARGET, "feature_profile_group"]].assign(split="test"),
        ],
        ignore_index=True,
    )
    split_info = {
        "method": "StratifiedGroupKFold",
        "n_splits": 5,
        "random_state": SEED,
        "group_definition": "20개 모델 입력값이 완전히 같은 레코드",
        "train_rows": int(len(train_records)),
        "test_rows": int(len(test_records)),
        "train_positive_count": int(train_records[TARGET].sum()),
        "test_positive_count": int(test_records[TARGET].sum()),
        "train_positive_rate": float(train_records[TARGET].mean()),
        "test_positive_rate": float(test_records[TARGET].mean()),
        "profile_overlap_count": 0,
    }
    return train_records, test_records, manifest, split_info


def prepare_estimator(model_id: str, condition_id: str):
    """대표 분류모델과 불균형 처리 방식을 고정된 파라미터로 만든다."""
    class_weight = "balanced" if condition_id == "no_augmentation" else None
    if model_id == "logistic_regression":
        return LogisticRegression(
            max_iter=3000,
            class_weight=class_weight,
            random_state=SEED,
        )
    if model_id == "decision_tree":
        return DecisionTreeClassifier(
            max_depth=6,
            min_samples_leaf=10,
            class_weight=class_weight,
            random_state=SEED,
        )
    if model_id == "random_forest":
        return RandomForestClassifier(
            n_estimators=300,
            min_samples_leaf=2,
            class_weight=class_weight,
            random_state=SEED,
            # Windows 제한 환경에서도 같은 결과를 재현하도록 단일 작업으로 고정한다.
            n_jobs=1,
        )
    if model_id == "gradient_boosting":
        return GradientBoostingClassifier(
            n_estimators=200,
            learning_rate=0.05,
            max_depth=3,
            random_state=SEED,
        )
    raise ValueError(f"알 수 없는 모델: {model_id}")


def oversample_minority(
    features: np.ndarray, labels: np.ndarray, rng: np.random.Generator
) -> tuple[np.ndarray, np.ndarray]:
    """훈련 데이터의 소수 클래스만 무작위 복원추출로 늘린다."""
    positive = np.flatnonzero(labels == 1)
    negative = np.flatnonzero(labels == 0)
    if len(positive) == 0 or len(negative) == 0:
        raise ValueError("과표집에는 두 클래스가 모두 필요합니다.")
    if len(positive) >= len(negative):
        return features, labels
    added = rng.choice(positive, size=len(negative) - len(positive), replace=True)
    selected = np.concatenate([np.arange(len(labels)), added])
    rng.shuffle(selected)
    return features[selected], labels[selected]


def importance_frame(estimator, feature_names: list[str]) -> pd.DataFrame:
    if hasattr(estimator, "feature_importances_"):
        importance = np.asarray(estimator.feature_importances_)
        frame = pd.DataFrame({"feature": feature_names, "importance": importance})
    elif hasattr(estimator, "coef_"):
        coefficient = np.asarray(estimator.coef_).ravel()
        frame = pd.DataFrame(
            {
                "feature": feature_names,
                "coefficient": coefficient,
                "importance": np.abs(coefficient),
            }
        )
    else:
        frame = pd.DataFrame({"feature": feature_names, "importance": np.nan})
    return frame.sort_values("importance", ascending=False, ignore_index=True)


def fit_and_evaluate(
    model_id: str,
    model_name: str,
    condition_id: str,
    condition_name: str,
    train_records: pd.DataFrame,
    test_records: pd.DataFrame,
    model_root: Path,
) -> dict[str, object]:
    """전처리는 train에만 fit하고, test에는 transform과 평가만 한다."""
    has_scaler = model_id == "logistic_regression"
    steps = [("imputer", SimpleImputer(strategy="median"))]
    if has_scaler:
        steps.append(("scaler", StandardScaler()))
    preprocessor = Pipeline(steps)

    x_train = train_records[FEATURES]
    y_train = train_records[TARGET].to_numpy(dtype=int)
    x_test = test_records[FEATURES]
    y_test = test_records[TARGET].to_numpy(dtype=int)
    x_train_ready = preprocessor.fit_transform(x_train)
    x_test_ready = preprocessor.transform(x_test)

    estimator = prepare_estimator(model_id, condition_id)
    x_fit, y_fit = x_train_ready, y_train
    if condition_id == "random_oversampling":
        rng = np.random.default_rng(SEED)
        x_fit, y_fit = oversample_minority(x_train_ready, y_train, rng)

    fit_kwargs: dict[str, object] = {}
    # GradientBoostingClassifier에는 class_weight가 없으므로 미증강 조건에서만
    # train의 소수 클래스에 가중치를 준다.
    if model_id == "gradient_boosting" and condition_id == "no_augmentation":
        negative_count = int((y_fit == 0).sum())
        positive_count = int((y_fit == 1).sum())
        fit_kwargs["sample_weight"] = np.where(
            y_fit == 1, negative_count / positive_count, 1.0
        )
    estimator.fit(x_fit, y_fit, **fit_kwargs)
    pipeline = Pipeline([( "preprocess", preprocessor), ("model", estimator)])

    probability = pipeline.predict_proba(x_test)[:, 1]
    prediction = (probability >= 0.5).astype(int)
    tn, fp, fn, tp = confusion_matrix(y_test, prediction, labels=[0, 1]).ravel()
    metric = {
        "condition": condition_name,
        "condition_id": condition_id,
        "model": model_name,
        "model_id": model_id,
        "accuracy": float(accuracy_score(y_test, prediction)),
        "precision": float(precision_score(y_test, prediction, zero_division=0)),
        "recall": float(recall_score(y_test, prediction, zero_division=0)),
        "f1": float(f1_score(y_test, prediction, zero_division=0)),
        "roc_auc": float(roc_auc_score(y_test, probability)),
        "pr_auc": float(average_precision_score(y_test, probability)),
        "tn": int(tn),
        "fp": int(fp),
        "fn": int(fn),
        "tp": int(tp),
        "train_rows_before_sampling": int(len(y_train)),
        "train_rows_after_sampling": int(len(y_fit)),
    }

    destination = model_root / condition_name / model_name
    destination.mkdir(parents=True, exist_ok=True)
    joblib.dump(pipeline, destination / "model.joblib")
    csv_write(
        pd.DataFrame(
            [[tn, fp], [fn, tp]],
            index=["actual_0", "actual_1"],
            columns=["pred_0", "pred_1"],
        ).reset_index().rename(columns={"index": "actual"}),
        destination / "confusion_matrix.csv",
    )
    csv_write(importance_frame(estimator, FEATURES), destination / "feature_importance.csv")
    json_write(
        {
            "model": model_name,
            "condition": condition_name,
            "random_state": SEED,
            "feature_columns": FEATURES,
            "preprocessing": "SimpleImputer(median)는 train에만 fit",
            "imbalance_method": (
                "훈련 데이터 무작위 과표집"
                if condition_id == "random_oversampling"
                else "class_weight 또는 train sample_weight"
            ),
            "estimator_parameters": estimator.get_params(),
            "metrics": metric,
        },
        destination / "model_metadata.json",
    )
    metric["probability"] = probability
    metric["prediction"] = prediction
    return metric


def write_eda(records: pd.DataFrame, quality: dict[str, object], destination: Path) -> None:
    correlations = records[[*FEATURES, TARGET]].corr(numeric_only=True)[TARGET].drop(TARGET)
    correlation_frame = (
        correlations.rename("correlation")
        .rename_axis("feature")
        .reset_index()
        .assign(abs_correlation=lambda item: item["correlation"].abs())
        .sort_values("abs_correlation", ascending=False, ignore_index=True)
    )
    csv_write(correlation_frame, destination / "top_correlations.csv")
    quality_rows = [
        ("분석 레코드 수", quality["record_rows"]),
        ("양성(불량) 수", quality["positive_count"]),
        ("양성 비율", f"{quality['positive_rate']:.4%}"),
        ("고유 입력 프로필 수", quality["unique_feature_profile_count"]),
        ("Factory_Temp 결측", quality["missing_by_feature"].get("Factory_Temp", 0)),
        ("Factory_Humidity 결측", quality["missing_by_feature"].get("Factory_Humidity", 0)),
        ("Exfoliation_1 코드", ", ".join(map(str, quality["exfoliation_1_codes"]))),
        ("Exfoliation_2 코드", ", ".join(map(str, quality["exfoliation_2_codes"]))),
    ]
    csv_write(pd.DataFrame(quality_rows, columns=["항목", "값"]), destination / "데이터_품질_요약.csv")


def write_explanations(
    metrics: pd.DataFrame,
    split_info: dict[str, object],
    quality: dict[str, object],
    destination: Path,
) -> None:
    ranked = metrics.sort_values(["f1", "recall", "precision"], ascending=False, ignore_index=True)
    candidate = ranked.iloc[0]
    baseline = 1.0 - float(split_info["test_positive_rate"])
    text_write(
        f"""[비전공자용 결과 설명]

1. 무엇을 비교했나
- 대표 분류모델 4종을 미증강과 무작위 과표집 조건에서 비교했습니다.
- 비교 모델은 로지스틱 회귀, 의사결정나무, 랜덤 포레스트, 그래디언트 부스팅입니다.
- 시험 자료에는 불량 {split_info['test_positive_count']}건이 포함됐습니다.

2. 현재 결과의 가장 높은 후보
- 후보: {candidate['condition']} / {candidate['model']}
- 불량 발견률(Recall): {candidate['recall']:.2%}
- 균형점수(F1): {candidate['f1']:.4f}
- 불량 미검출: {int(candidate['fn'])}건
- 정상 오탐: {int(candidate['fp'])}건

3. 해석 방법
- Accuracy만 보지 마십시오. 정상만 예측해도 Accuracy는 {baseline:.2%}입니다.
- 점수가 높아도 불량 미검출과 정상 오탐을 함께 확인해야 합니다.
- 이 결과는 검사 우선순위를 정하는 보조 정보일 뿐입니다.

4. 현재 적용 판단
- 라인 자동 판정에는 사용하지 마십시오.
- 시간 또는 실제 lot 기준의 새 검증을 마친 뒤 재검토해야 합니다.
- 결함 코드 2의 의미는 데이터 사전으로 확인해야 합니다.
""",
        destination / "비전공자용_결과_설명.txt",
    )
    text_write(
        f"""[점검 및 보완 내역]

1. 기존 문제
- 기존 시험 자료에는 학습 자료와 같은 입력 프로필이 대량 섞여 있었습니다.
- 전처리, 분할, 증강, 학습을 재현할 코드가 없었습니다.
- 기존 모델의 증강 방식과 적용 시점이 기록되지 않았습니다.

2. 이번 보완
- 같은 20개 입력 프로필은 학습과 시험에 함께 들어가지 않도록 분할했습니다.
- 입력 프로필 중복 수는 {split_info['profile_overlap_count']}건입니다.
- 결측치는 train에만 fit한 중앙값 대치로 처리했습니다.
- 과표집은 train에만 적용했습니다.
- 대표 분류모델 4종과 두 불균형 처리 조건을 같은 시험 자료로 비교했습니다.

3. 남은 한계
- 시간 또는 실제 lot 식별자가 없어 미래 생산분 검증은 아직 못 했습니다.
- Factory_Temp와 Factory_Humidity에는 각각 90건의 결측이 있습니다.
- Exfoliation 코드 2의 업무상 의미는 확인이 필요합니다.
- 따라서 현재 결과는 라인 자동 판정 근거가 아닙니다.
""",
        destination / "점검_및_보완_내역.txt",
    )


def run(output_root: Path) -> None:
    data_dir = output_root / "Data" / "가공 데이터 (분석 레코드 단위)"
    model_dir = output_root / "model"
    eda_dir = output_root / "results" / "EDA 결과"
    evaluation_dir = output_root / "results" / "모델 평가 결과"
    for directory in [data_dir, model_dir, eda_dir, evaluation_dir]:
        directory.mkdir(parents=True, exist_ok=True)

    records, quality = read_records()
    train_records, test_records, manifest, split_info = make_split(records)
    csv_write(records[["id", "Shot", *FEATURES, TARGET]], data_dir / "diecasting_analysis_records.csv")
    csv_write(train_records[[*FEATURES, TARGET]], data_dir / "train_split.csv")
    csv_write(test_records[[*FEATURES, TARGET]], data_dir / "test_split.csv")
    csv_write(manifest, data_dir / "split_manifest.csv")
    write_eda(records, quality, eda_dir)

    result_rows: list[dict[str, object]] = []
    prediction_frame = test_records[["id", "Shot", TARGET, "feature_profile_group"]].copy()
    for condition_id, condition_name in CONDITIONS:
        for model_id, model_name in MODEL_SPECS:
            result = fit_and_evaluate(
                model_id,
                model_name,
                condition_id,
                condition_name,
                train_records,
                test_records,
                model_dir,
            )
            prediction_frame[f"{condition_id}_{model_id}_probability"] = result.pop("probability")
            prediction_frame[f"{condition_id}_{model_id}_prediction"] = result.pop("prediction")
            result_rows.append(result)

    metrics = pd.DataFrame(result_rows)
    metrics = metrics.sort_values(["f1", "recall", "precision"], ascending=False, ignore_index=True)
    csv_write(metrics, evaluation_dir / "model_metrics.csv")
    json_write(metrics.to_dict(orient="records"), evaluation_dir / "model_metrics.json")
    csv_write(prediction_frame, evaluation_dir / "test_predictions.csv")
    write_explanations(metrics, split_info, quality, evaluation_dir)

    reproducibility = {
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "source_csv": str(RAW_PATH),
        "source_csv_sha256": sha256(RAW_PATH),
        "pipeline_sha256": sha256(Path(__file__).resolve()),
        "target_rule": "Exfoliation_1 또는 Exfoliation_2가 0이 아니면 1",
        "feature_columns": FEATURES,
        "quality": quality,
        "split": split_info,
        "model_families": [name for _, name in MODEL_SPECS],
        "conditions": [name for _, name in CONDITIONS],
        "python": sys.version,
        "platform": platform.platform(),
        "numpy": np.__version__,
        "pandas": pd.__version__,
        "scikit_learn": sklearn.__version__,
        "joblib": joblib.__version__,
    }
    json_write(reproducibility, evaluation_dir / "재현성_정보.json")
    print(f"완료: {output_root}")
    print(metrics[["condition", "model", "recall", "f1", "precision", "roc_auc"]].to_string(index=False))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="박리 불량 재현 분석")
    parser.add_argument(
        "--output-root",
        type=Path,
        default=LAB_DIR,
        help="Data/model/results를 만들 루트 경로",
    )
    arguments = parser.parse_args()
    run(arguments.output_root.resolve())
