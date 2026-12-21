"""`reliability` 패키지 기반의 모형자동차 ALT 교육용 함수 모음.

공개 함수는 데이터 준비, 분포 비교, 동일 형상모수 검정, 기본 ALT 적합,
개선안 분석, 3 V 사용조건 시각화, 모델 JSON 저장의 7개다. 무고장 보증시험은 포함하지 않는다.
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any

import matplotlib.font_manager as fm
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from reliability.ALT_fitters import Fit_Weibull_Power
from reliability.Distributions import Weibull_Distribution
from reliability.Fitters import (
    Fit_Exponential_1P,
    Fit_Loglogistic_2P,
    Fit_Lognormal_2P,
    Fit_Weibull_2P,
)
from scipy.optimize import minimize
from scipy.stats import chi2, norm

__all__ = [
    "load_alt_data",
    "compare_distributions",
    "weibull_parameter_table",
    "test_common_shape",
    "fit_alt_model",
    "analyze_improvement",
    "b_life_condition_table",
    "plot_b10_ci_comparison",
    "plot_candidate_probability",
    "plot_alt_probability",
    "plot_life_stress",
    "plot_3v_result",
    "save_model_results",
]


def load_alt_data(
    file_path: str | Path,
    sheet_name: str | int,
    improvement_col: str | None = None,
) -> pd.DataFrame:
    """
    ## 작업
    Excel에서 ALT 데이터를 불러오고 분석 가능한 형태로 정리한다.

    ## 입력
    - `file_path`: Excel 파일 경로
    - `sheet_name`: 분석할 시트 이름 또는 순서
    - `improvement_col`: 개선 여부 컬럼명. 기본분석은 `None`

    ## 출력
    - `DataFrame`: `volt`, `time`, `improved`, `event` 컬럼
    """
    raw = pd.read_excel(file_path, sheet_name=sheet_name, engine="openpyxl")
    columns = {str(c).strip().lower(): c for c in raw.columns}
    missing = [c for c in ("volt", "time") if c not in columns]
    if missing:
        raise ValueError(f"필수 컬럼이 없습니다: {missing}")
    data = pd.DataFrame(
        {
            "volt": pd.to_numeric(raw[columns["volt"]], errors="coerce"),
            "time": pd.to_numeric(raw[columns["time"]], errors="coerce"),
        }
    )
    if improvement_col is None:
        data["improved"] = 0
    else:
        if improvement_col not in raw.columns:
            raise ValueError(f"개선 여부 컬럼이 없습니다: {improvement_col}")
        data["improved"] = pd.to_numeric(raw[improvement_col], errors="coerce")
    data = data.dropna(subset=["volt", "time", "improved"]).copy()
    if data.empty or (data[["volt", "time"]] <= 0).any().any():
        raise ValueError("volt와 time이 0보다 큰 유효 데이터가 필요합니다.")
    if not set(data["improved"].unique()).issubset({0, 1}):
        raise ValueError("improved는 0(개선 전) 또는 1(개선 후)이어야 합니다.")
    data["improved"] = data["improved"].astype(int)
    data["event"] = 1
    return data.reset_index(drop=True)[["volt", "time", "improved", "event"]]


def compare_distributions(data: pd.DataFrame) -> pd.DataFrame:
    """
    ## 작업
    전압별 Weibull, Lognormal, Loglogistic, Exponential 분포를
    `reliability` 패키지로 적합하고 AD 통계량과 로그우도를 비교한다.

    ## 입력
    - `data`: `volt`, `time` 컬럼을 포함한 ALT DataFrame

    ## 출력
    - `DataFrame`: 전압, 분포, AD 통계량, 로그우도, 추정모수
    """
    _validate_frame(data)
    fitters = [
        ("Weibull", Fit_Weibull_2P),
        ("Lognormal", Fit_Lognormal_2P),
        ("Loglogistic", Fit_Loglogistic_2P),
        ("Exponential", Fit_Exponential_1P),
    ]
    rows = []
    for voltage, group in data.groupby("volt", sort=True):
        failures = group["time"].to_numpy(float)
        for distribution, fitter in fitters:
            fit = fitter(failures=failures, show_probability_plot=False, print_results=False)
            rows.append(
                {
                    "volt": float(voltage),
                    "distribution": distribution,
                    "AD": float(fit.AD),
                    "log_likelihood": float(fit.loglik),
                    "parameters": _format_parameters(distribution, fit),
                }
            )
    return pd.DataFrame(rows).sort_values(["volt", "AD"]).reset_index(drop=True)


def weibull_parameter_table(data: pd.DataFrame) -> pd.DataFrame:
    """
    ## 작업
    전압별 Weibull 분포를 독립적으로 적합하여 척도모수, 형상모수,
    AD 통계량과 로그우도를 표로 정리한다.

    ## 입력
    - data: volt, time 컬럼을 포함한 ALT DataFrame

    ## 출력
    - DataFrame: 전압, 시료 수, 척도모수 alpha, 형상모수 beta,
      AD 통계량, 로그우도
    """
    _validate_frame(data)
    rows = []
    for voltage, group in data.groupby("volt", sort=True):
        failures = group["time"].to_numpy(float)
        fit = Fit_Weibull_2P(
            failures=failures,
            show_probability_plot=False,
            print_results=False,
        )
        rows.append(
            {
                "volt": float(voltage),
                "sample_size": int(len(failures)),
                "scale_alpha": float(fit.alpha),
                "shape_beta": float(fit.beta),
                "AD": float(fit.AD),
                "log_likelihood": float(fit.loglik),
            }
        )
    return pd.DataFrame(rows)


def test_common_shape(data: pd.DataFrame, alpha: float = 0.05) -> dict[str, Any]:
    """
    ## 작업
    전압별 Weibull 형상모수가 동일한지 우도비 검정한다.

    ## 입력
    - `data`: ALT DataFrame
    - `alpha`: 유의수준. 기본값 0.05

    ## 출력
    - `dict`: 카이제곱 통계량, 자유도, p-value, 공통 형상모수,
      공통 형상모수 적용 가능 여부
    """
    _validate_frame(data)
    if not 0 < alpha < 1:
        raise ValueError("alpha는 0과 1 사이여야 합니다.")
    levels = np.sort(data["volt"].unique())
    if len(levels) < 2:
        raise ValueError("검정에는 2개 이상의 전압이 필요합니다.")
    separate_ll = 0.0
    log_etas, betas = [], []
    for voltage in levels:
        fit = Fit_Weibull_2P(
            failures=data.loc[data["volt"] == voltage, "time"].to_numpy(float),
            show_probability_plot=False,
            print_results=False,
        )
        separate_ll += float(fit.loglik)
        log_etas.append(math.log(float(fit.alpha)))
        betas.append(float(fit.beta))
    initial = np.array(log_etas + [math.log(float(np.mean(betas)))])
    objective = lambda p: _common_shape_nll(p, data, levels)
    fit = minimize(objective, initial, method="L-BFGS-B", bounds=[(None, None)] * len(levels) + [(-4, 4)])
    if not fit.success:
        raise RuntimeError(f"공통 형상모수 모형 적합 실패: {fit.message}")
    statistic = max(0.0, 2 * (separate_ll + float(fit.fun)))
    df = len(levels) - 1
    p_value = float(chi2.sf(statistic, df))
    return {
        "statistic": statistic,
        "df": int(df),
        "p_value": p_value,
        "common_beta": math.exp(float(fit.x[-1])),
        "common_shape": bool(p_value >= alpha),
        "interpretation": "공통 형상모수 가정 가능" if p_value >= alpha else "전압별 형상모수 차이 검토 필요",
    }


def fit_alt_model(
    data: pd.DataFrame,
    use_voltage: float = 3.0,
    confidence: float = 0.95,
) -> dict[str, Any]:
    """
    ## 작업
    `reliability.Fit_Weibull_Power`로 ALT 모형을 적합하고
    실사용조건의 B1, B10, B50과 신뢰구간을 계산한다.

    ## 입력
    - `data`: 개선 전 ALT DataFrame
    - `use_voltage`: 실사용 전압. 기본값 3 V
    - `confidence`: 신뢰수준. 기본값 0.95

    ## 출력
    - `dict`: `a`, `n`, `beta`, 사용조건 척도모수·평균수명,
      B1·B10·B50 및 신뢰구간, `reliability` 적합객체
    """
    _validate_frame(data)
    _validate_options(use_voltage, confidence)
    fit = Fit_Weibull_Power(
        failures=data["time"].to_numpy(float),
        failure_stress=data["volt"].to_numpy(float),
        use_level_stress=use_voltage,
        CI=confidence,
        optimizer="best",
        show_probability_plot=False,
        show_life_stress_plot=False,
        print_results=False,
    )
    params = np.array([math.log(float(fit.a)), float(fit.n), math.log(float(fit.beta))])
    objective = lambda p: _power_nll(p, data, improvement=False)
    covariance = np.linalg.pinv(_hessian(objective, params))
    return {
        "analysis": "baseline",
        "use_voltage": float(use_voltage),
        "confidence": float(confidence),
        "parameters": {"a": float(fit.a), "n": float(fit.n), "beta": float(fit.beta)},
        "eta_use": float(fit.alpha_at_use_stress),
        "mean_life_use": float(fit.mean_life),
        "quantiles": _quantile_table(params, covariance, use_voltage, 0, confidence),
        "covariance": covariance,
        "fit_object": fit,
        "distribution_use": fit.distribution_at_use_stress,
        "note": f"{use_voltage:g} V 실측값이 아닌 ALT 외삽 결과",
    }


def analyze_improvement(
    data: pd.DataFrame,
    use_voltage: float = 3.0,
    confidence: float = 0.95,
) -> dict[str, Any]:
    """
    ## 작업
    개선 여부를 포함한 Weibull–Power ALT 공동모형을 적합하고
    개선 전·후 수명과 개선 효과의 통계적 유의성을 비교한다.

    ## 입력
    - `data`: `volt`, `time`, `improved` 컬럼을 포함한 DataFrame
    - `use_voltage`: 실사용 전압. 기본값 3 V
    - `confidence`: 신뢰수준. 기본값 0.95

    ## 출력
    - `dict`: 모형계수, 개선 수명배율, Wald·우도비 검정,
      사용조건의 개선 전·후 B1·B10·B50과 신뢰구간
    """
    _validate_frame(data, require_improvement=True)
    _validate_options(use_voltage, confidence)
    if set(data["improved"].unique()) != {0, 1}:
        raise ValueError("개선안 분석에는 improved=0과 1 데이터가 모두 필요합니다.")
    restricted = Fit_Weibull_Power(
        failures=data["time"].to_numpy(float),
        failure_stress=data["volt"].to_numpy(float),
        use_level_stress=use_voltage,
        CI=confidence,
        optimizer="best",
        show_probability_plot=False,
        show_life_stress_plot=False,
        print_results=False,
    )
    median0 = float(data.loc[data["improved"] == 0, "time"].median())
    median1 = float(data.loc[data["improved"] == 1, "time"].median())
    initial = np.array([math.log(float(restricted.a)), float(restricted.n), math.log(median1 / median0), math.log(float(restricted.beta))])
    objective = lambda p: _power_nll(p, data, improvement=True)
    fit = minimize(objective, initial, method="L-BFGS-B", bounds=[(None, None)] * 3 + [(-4, 4)])
    if not fit.success:
        raise RuntimeError(f"개선안 ALT 모형 적합 실패: {fit.message}")
    params = fit.x
    covariance = np.linalg.pinv(_hessian(objective, params))
    b0, n_value, gamma, log_beta = params
    beta = math.exp(float(log_beta))
    gamma_se = math.sqrt(max(0.0, float(covariance[2, 2])))
    wald_z = float(gamma / gamma_se)
    full_ll = -float(fit.fun)
    lr_statistic = max(0.0, 2 * (full_ll - float(restricted.loglik)))
    eta0 = math.exp(float(b0 + n_value * math.log(use_voltage)))
    eta1 = math.exp(float(b0 + n_value * math.log(use_voltage) + gamma))
    return {
        "analysis": "improvement",
        "use_voltage": float(use_voltage),
        "confidence": float(confidence),
        "parameters": {"a": math.exp(float(b0)), "n": float(n_value), "gamma": float(gamma), "beta": beta},
        "life_ratio": math.exp(float(gamma)),
        "tests": {
            "wald_z": wald_z,
            "wald_p_value": float(2 * norm.sf(abs(wald_z))),
            "lr_statistic": lr_statistic,
            "lr_p_value": float(chi2.sf(lr_statistic, 1)),
            "significant_0_05": bool(chi2.sf(lr_statistic, 1) < 0.05),
        },
        "eta_use": {"before": eta0, "after": eta1},
        "quantiles": {
            "before": _quantile_table(params, covariance, use_voltage, 0, confidence),
            "after": _quantile_table(params, covariance, use_voltage, 1, confidence),
        },
        "distributions_use": {
            "before": Weibull_Distribution(alpha=eta0, beta=beta),
            "after": Weibull_Distribution(alpha=eta1, beta=beta),
        },
        "covariance": covariance,
        "restricted_fit_object": restricted,
        "note": f"{use_voltage:g} V 실측값이 아닌 ALT 외삽 결과",
    }



def plot_candidate_probability(
    data: pd.DataFrame,
    output_path: str | Path,
) -> Path:
    """
    ## 작업
    전압별 고장시간에 Weibull, Lognormal, Exponential, Loglogistic 분포를
    적합하고 각 분포의 전용 확률지에 관측점과 적합선을 표시한다.

    ## 입력
    - data: volt, time 컬럼을 포함한 ALT DataFrame
    - output_path: 정사각형 2×2 확률도 PNG 저장 경로

    ## 출력
    - Path: 저장된 PNG 파일 경로
    """
    _validate_frame(data)
    _set_font()
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)

    fitters = [
        ("Weibull", "Weibull 분포", Fit_Weibull_2P),
        ("Lognormal", "로그정규 분포", Fit_Lognormal_2P),
        ("Exponential", "지수 분포", Fit_Exponential_1P),
        ("Loglogistic", "로그로지스틱 분포", Fit_Loglogistic_2P),
    ]
    levels = np.sort(data["volt"].unique())
    palette = ["#2F7DB8", "#CB3E38", "#2A8C62", "#7650A8", "#E87722"]
    markers = ["o", "s", "D", "^", "P"]
    colors = {float(v): palette[i % len(palette)] for i, v in enumerate(levels)}
    marker_map = {float(v): markers[i % len(markers)] for i, v in enumerate(levels)}
    p_grid = np.linspace(0.01, 0.99, 350)
    probability_ticks = np.array([0.01, 0.03, 0.05, 0.10, 0.20, 0.30, 0.50, 0.70, 0.90, 0.95, 0.99])

    def transform(distribution: str, probabilities: np.ndarray) -> np.ndarray:
        if distribution == "Weibull":
            return np.log(-np.log1p(-probabilities))
        if distribution == "Lognormal":
            return norm.ppf(probabilities)
        if distribution == "Exponential":
            return -np.log1p(-probabilities)
        return np.log(probabilities / (1 - probabilities))

    def fitted_quantile(distribution: str, fit: Any, probabilities: np.ndarray) -> np.ndarray:
        if distribution == "Weibull":
            return float(fit.alpha) * (-np.log1p(-probabilities)) ** (1 / float(fit.beta))
        if distribution == "Lognormal":
            return np.exp(float(fit.mu) + float(fit.sigma) * norm.ppf(probabilities))
        if distribution == "Exponential":
            return -np.log1p(-probabilities) / float(fit.Lambda)
        return float(fit.alpha) * (probabilities / (1 - probabilities)) ** (1 / float(fit.beta))

    fig, axes = plt.subplots(2, 2, figsize=(10, 10))
    for ax, (distribution, title, fitter) in zip(axes.flat, fitters):
        for voltage in levels:
            failures = np.sort(data.loc[data["volt"] == voltage, "time"].to_numpy(float))
            ranks = np.arange(1, len(failures) + 1)
            median_rank = (ranks - 0.3) / (len(failures) + 0.4)
            fit = fitter(failures=failures, show_probability_plot=False, print_results=False)
            color = colors[float(voltage)]
            ax.scatter(
                failures,
                transform(distribution, median_rank),
                s=42,
                color=color,
                marker=marker_map[float(voltage)],
                edgecolor="white",
                linewidth=0.7,
                zorder=3,
            )
            ax.plot(
                fitted_quantile(distribution, fit, p_grid),
                transform(distribution, p_grid),
                color=color,
                linewidth=2.2,
                label=f"{voltage:g} V",
            )
        if distribution != "Exponential":
            ax.set_xscale("log")
            ax.set_xlabel("고장시간(분, 로그축)")
        else:
            ax.set_xlabel("고장시간(분)")
        ax.set_yticks(transform(distribution, probability_ticks))
        ax.set_yticklabels([f"{p:g}" for p in probability_ticks * 100])
        ax.set_ylabel("누적 고장확률(%)")
        ax.set_title(title, color="#0B3B6D", fontweight="bold")
        ax.grid(which="both", alpha=0.22)
        ax.spines[["top", "right"]].set_visible(False)
        ax.set_box_aspect(1)
    axes[0, 0].legend(frameon=False, loc="lower right")
    fig.suptitle(
        "후보 수명분포 4종 확률도 적합 결과",
        fontsize=18,
        fontweight="bold",
        color="#0B3B6D",
    )
    fig.tight_layout(rect=(0, 0, 1, 0.97))
    fig.savefig(output, dpi=200, facecolor="white")
    plt.close(fig)
    return output


def _prediction_band_at_voltage(
    result: dict[str, Any],
    probabilities: np.ndarray,
    voltage: float,
    improved: int = 0,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    parameters = result["parameters"]
    if result["analysis"] == "baseline":
        theta = np.array([math.log(parameters["a"]), parameters["n"], math.log(parameters["beta"])])
    else:
        theta = np.array([math.log(parameters["a"]), parameters["n"], parameters["gamma"], math.log(parameters["beta"])])
    covariance = np.asarray(result["covariance"], float)
    beta = float(parameters["beta"])
    z_value = float(norm.ppf(0.5 + result["confidence"] / 2))
    estimates, lowers, uppers = [], [], []
    for probability in probabilities:
        q = -math.log1p(-float(probability))
        gamma = float(theta[2]) if len(theta) == 4 else 0.0
        log_life = float(theta[0] + theta[1] * math.log(voltage) + gamma * improved + math.log(q) / beta)
        gradient = np.zeros(len(theta))
        gradient[0] = 1.0
        gradient[1] = math.log(voltage)
        gradient[-1] = -math.log(q) / beta
        if len(theta) == 4:
            gradient[2] = improved
        standard_error = math.sqrt(max(0.0, float(gradient @ covariance @ gradient)))
        estimates.append(math.exp(log_life))
        lowers.append(math.exp(log_life - z_value * standard_error))
        uppers.append(math.exp(log_life + z_value * standard_error))
    return np.asarray(estimates), np.asarray(lowers), np.asarray(uppers)


def b_life_condition_table(
    result: dict[str, Any],
    voltages: tuple[float, ...] | list[float] = (7.5, 3.0),
    probability: float = 0.10,
) -> pd.DataFrame:
    """
    ## 작업
    지정 전압에서 개선 전·후 B수명 점추정치와 신뢰구간을 계산한다.

    ## 입력
    - result: analyze_improvement() 결과
    - voltages: 비교할 전압 목록
    - probability: 누적 고장확률. 기본값 0.10(B10)

    ## 출력
    - DataFrame: 전압, 개선 상태, B수명 점추정치와 신뢰구간
    """
    if result.get("analysis") != "improvement":
        raise ValueError("analyze_improvement() 결과가 필요합니다.")
    if not 0 < probability < 1:
        raise ValueError("probability는 0과 1 사이여야 합니다.")
    rows = []
    for voltage in voltages:
        if float(voltage) <= 0:
            raise ValueError("전압은 0보다 커야 합니다.")
        for state, improved in [("before", 0), ("after", 1)]:
            estimate, lower, upper = _prediction_band_at_voltage(
                result,
                np.array([probability]),
                float(voltage),
                improved=improved,
            )
            rows.append(
                {
                    "voltage": float(voltage),
                    "state": state,
                    "probability": float(probability),
                    "estimate": float(estimate[0]),
                    "lower": float(lower[0]),
                    "upper": float(upper[0]),
                }
            )
    return pd.DataFrame(rows)


def plot_b10_ci_comparison(
    result: dict[str, Any],
    output_path: str | Path,
    voltages: tuple[float, ...] | list[float] = (7.5, 3.0),
    title: str = "개선 전·후 B10 신뢰구간 비교",
    target_at_use_voltage: float | None = 1600.0,
    figsize: tuple[float, float] = (12, 6),
) -> tuple[Path, pd.DataFrame]:
    """
    ## 작업
    각 전압을 독립된 패널로 구성하여 개선 전·후 B10 점추정치와
    95% 신뢰구간을 비교한다.

    ## 입력
    - result: analyze_improvement() 결과
    - output_path: PNG 저장 경로
    - voltages: 비교할 전압 목록. 기본값 7.5 V와 3 V
    - title: 그림 제목
    - target_at_use_voltage: 사용조건의 목표 B10. None이면 표시하지 않음
    - figsize: 그림 크기. 기본값 12×6

    ## 출력
    - Path: 저장된 PNG 파일
    - DataFrame: 전압별 개선 전·후 B10 및 신뢰구간 겹침 폭
    """
    table = b_life_condition_table(result, voltages=voltages, probability=0.10)
    _set_font()
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)

    figure, axes = plt.subplots(1, len(voltages), figsize=figsize, squeeze=False)
    axes = axes.ravel()
    colors = {"before": "#0B3B6D", "after": "#E87722"}
    labels = {"before": "개선 전", "after": "개선 후"}
    summary_rows = []

    for axis, voltage in zip(axes, voltages):
        subset = table.loc[np.isclose(table["voltage"], float(voltage))].set_index("state")
        before = subset.loc["before"]
        after = subset.loc["after"]
        overlap = max(
            0.0,
            min(float(before["upper"]), float(after["upper"]))
            - max(float(before["lower"]), float(after["lower"])),
        )
        summary_rows.append(
            {
                "voltage": float(voltage),
                "before_estimate": float(before["estimate"]),
                "before_lower": float(before["lower"]),
                "before_upper": float(before["upper"]),
                "after_estimate": float(after["estimate"]),
                "after_lower": float(after["lower"]),
                "after_upper": float(after["upper"]),
                "ci_overlap": overlap,
            }
        )

        for y_position, state in [(1, "before"), (0, "after")]:
            row = subset.loc[state]
            estimate = float(row["estimate"])
            lower = float(row["lower"])
            upper = float(row["upper"])
            axis.errorbar(
                estimate,
                y_position,
                xerr=[[estimate - lower], [upper - estimate]],
                fmt="o",
                capsize=7,
                capthick=1.6,
                elinewidth=2.2,
                markersize=9,
                color=colors[state],
                label=labels[state],
                zorder=3,
            )
            axis.annotate(
                f"{estimate:,.1f}분\n({lower:,.1f}~{upper:,.1f})",
                (estimate, y_position),
                xytext=(0, 15),
                textcoords="offset points",
                ha="center",
                color=colors[state],
                fontsize=9,
            )

        minimum = min(float(before["lower"]), float(after["lower"]))
        maximum = max(float(before["upper"]), float(after["upper"]))
        width = max(maximum - minimum, maximum * 0.15, 1.0)
        axis.set_xlim(max(0.0, minimum - 0.18 * width), maximum + 0.18 * width)
        axis.set_ylim(-0.45, 1.48)
        axis.set_yticks([0, 1], ["개선 후", "개선 전"])
        axis.set_xlabel("B10 수명(분)")
        axis.set_title(f"{float(voltage):g} V", color="#0B3B6D", fontweight="bold")
        axis.grid(axis="x", alpha=0.22)
        axis.spines[["top", "right", "left"]].set_visible(False)

        if (
            target_at_use_voltage is not None
            and math.isclose(float(voltage), float(result["use_voltage"]))
        ):
            axis.axvline(
                target_at_use_voltage,
                color="#CB3E38",
                linestyle="--",
                linewidth=1.5,
                label=f"목표 B10 {target_at_use_voltage:,.0f}분",
            )

    handles, legend_labels = axes[-1].get_legend_handles_labels()
    unique = dict(zip(legend_labels, handles))
    figure.legend(
        unique.values(),
        unique.keys(),
        frameon=False,
        loc="lower center",
        ncol=max(2, len(unique)),
    )
    figure.suptitle(title, fontsize=18, fontweight="bold", color="#0B3B6D")
    figure.tight_layout(rect=(0, 0.08, 1, 0.94))
    figure.savefig(output, dpi=200, facecolor="white")
    plt.close(figure)
    return output, pd.DataFrame(summary_rows)


def plot_alt_probability(
    result: dict[str, Any],
    data: pd.DataFrame,
    output_path: str | Path,
    title: str = "가속수명모델의 time 확률도",
    figsize: tuple[float, float] = (8, 8),
) -> Path:
    """
    ## 작업
    시험전압별 관측 고장시간과 Weibull–Power 적합선, 95% 신뢰선을
    색상·마커로 구분하고 실사용조건 외삽선을 같은 확률도에 표시한다.
    개선안 모형은 개선 전 시험조건, 개선 후 시험조건 및 실사용조건의
    개선 전·후 외삽선을 함께 표시한다. B10은 점추정치만 표시한다.

    ## 입력
    - result: fit_alt_model() 또는 analyze_improvement() 결과
    - data: 시험전압별 관측 고장시간 DataFrame
    - output_path: 정사각형 PNG 저장 경로
    - title: 그림 제목
    - figsize: 그림 크기. 기본값은 정사각형 8×8

    ## 출력
    - Path: 저장된 PNG 파일 경로
    """
    if result.get("analysis") not in {"baseline", "improvement"}:
        raise ValueError("fit_alt_model() 또는 analyze_improvement() 결과가 필요합니다.")
    _validate_frame(data, require_improvement=result["analysis"] == "improvement")
    _set_font()
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)

    probabilities = np.linspace(0.01, 0.99, 350)
    y = _probability_y(probabilities)
    palette = ["#2F7DB8", "#CB3E38", "#2A8C62", "#E87722"]
    markers = ["o", "s", "D", "^"]
    before_data = data if result["analysis"] == "baseline" else data.loc[data["improved"] == 0]
    before_levels = np.sort(before_data["volt"].unique())
    colors = {float(v): palette[i % len(palette)] for i, v in enumerate(before_levels)}
    marker_map = {float(v): markers[i % len(markers)] for i, v in enumerate(before_levels)}

    fig, ax = plt.subplots(figsize=figsize)

    def add_test_condition(
        subset: pd.DataFrame,
        voltage: float,
        improved: int,
        label: str,
        color: str,
        marker: str,
        linestyle: str = "-",
    ) -> None:
        values = np.sort(subset["time"].to_numpy(float))
        ranks = np.arange(1, len(values) + 1)
        median_rank = (ranks - 0.3) / (len(values) + 0.4)
        ax.scatter(
            values,
            _probability_y(median_rank),
            s=58,
            color=color,
            marker=marker,
            edgecolor="white",
            linewidth=0.8,
            zorder=4,
        )
        estimate, lower, upper = _prediction_band_at_voltage(
            result,
            probabilities,
            float(voltage),
            improved=improved,
        )
        ax.plot(estimate, y, color=color, linewidth=2.8, linestyle=linestyle, label=label)
        ax.plot(lower, y, color=color, linewidth=1.1, linestyle="--", alpha=0.45)
        ax.plot(upper, y, color=color, linewidth=1.1, linestyle="--", alpha=0.45)

    for voltage in before_levels:
        subset = before_data.loc[before_data["volt"] == voltage]
        label = f"{voltage:g} V" if result["analysis"] == "baseline" else f"{voltage:g} V 개선 전"
        add_test_condition(
            subset,
            float(voltage),
            0,
            label,
            colors[float(voltage)],
            marker_map[float(voltage)],
        )

    if result["analysis"] == "improvement":
        after_data = data.loc[data["improved"] == 1]
        for voltage in np.sort(after_data["volt"].unique()):
            subset = after_data.loc[after_data["volt"] == voltage]
            add_test_condition(
                subset,
                float(voltage),
                1,
                f"{voltage:g} V 개선 후",
                "#E87722",
                "^",
                "-",
            )

    use_voltage = float(result["use_voltage"])
    y10 = float(_probability_y(0.10))
    if result["analysis"] == "baseline":
        use_series = [
            ("baseline", 0, f"{use_voltage:g} V 외삽", "#7650A8", result["quantiles"]["B10"]),
        ]
    else:
        use_series = [
            ("before", 0, f"{use_voltage:g} V 개선 전 외삽", "#7650A8", result["quantiles"]["before"]["B10"]),
            ("after", 1, f"{use_voltage:g} V 개선 후 외삽", "#B54708", result["quantiles"]["after"]["B10"]),
        ]

    for index, (_, improved, label, color, b10) in enumerate(use_series):
        estimate, lower, upper = _prediction_band_at_voltage(
            result,
            probabilities,
            use_voltage,
            improved=improved,
        )
        ax.plot(estimate, y, color=color, linewidth=3.2, linestyle="-.", label=label)
        ax.plot(lower, y, color=color, linewidth=1.2, linestyle="--", alpha=0.5)
        ax.plot(upper, y, color=color, linewidth=1.2, linestyle="--", alpha=0.5)
        ax.scatter([b10["estimate"]], [y10], s=90, color=color, edgecolor="white", zorder=5)
        if result["analysis"] == "baseline":
            offset, alignment = (-12, 34), "right"
        elif index == 0:
            offset, alignment = (-10, 42), "right"
        else:
            offset, alignment = (12, -44), "left"
        ax.annotate(
            f"{label} B10 = {b10['estimate']:,.1f}분",
            (b10["estimate"], y10),
            xytext=offset,
            textcoords="offset points",
            ha=alignment,
            color=color,
            fontweight="bold",
            arrowprops={"arrowstyle": "->", "color": color, "lw": 1.1},
        )

    ticks = np.array([0.01, 0.03, 0.05, 0.10, 0.20, 0.30, 0.50, 0.70, 0.90, 0.95, 0.99])
    ax.set_xscale("log")
    ax.set_yticks(_probability_y(ticks))
    ax.set_yticklabels([f"{p:g}" for p in ticks * 100])
    ax.set_ylim(_probability_y(0.008), _probability_y(0.992))
    ax.set_xlabel("고장시간 time (분, 로그축)")
    ax.set_ylabel("누적 고장확률(%)")
    ax.set_title(title, fontsize=18, fontweight="bold", color="#0B3B6D")
    ax.grid(which="both", alpha=0.22)
    ax.legend(frameon=False, loc="lower right", ncol=2, fontsize=9)
    note = (
        f"시험전압별 Weibull–Power 적합 · {use_voltage:g} V는 모델 외삽"
        if result["analysis"] == "baseline"
        else f"개선 전·후 공동 Weibull–Power 적합 · {use_voltage:g} V는 모델 외삽"
    )
    ax.text(0.99, 0.02, note, transform=ax.transAxes, ha="right", color="#667085", fontsize=9)
    ax.spines[["top", "right"]].set_visible(False)
    if math.isclose(figsize[0], figsize[1]):
        ax.set_box_aspect(1)
    fig.tight_layout()
    fig.savefig(output, dpi=200, facecolor="white")
    plt.close(fig)
    return output


def plot_life_stress(
    result: dict[str, Any],
    data: pd.DataFrame,
    output_path: str | Path,
    title: str = "전압–수명 관계와 사용조건 수명 예측",
    figsize: tuple[float, float] = (8, 8),
) -> Path:
    """
    ## 작업
    전압별 B1·B10·B50 수명곡선과 관측 고장시간을 표시한다.
    관측값은 시험전압별 색상·마커로 구분하며 사용조건 B10 신뢰구간은 표시하지 않는다.

    ## 입력
    - result: fit_alt_model()의 기본 ALT 결과
    - data: 시험전압별 관측 고장시간 DataFrame
    - output_path: 정사각형 PNG 저장 경로
    - title: 그림 제목
    - figsize: 그림 크기. 기본값은 정사각형 8×8

    ## 출력
    - Path: 저장된 PNG 파일 경로
    """
    _validate_frame(data)
    if result.get("analysis") != "baseline":
        raise ValueError("기본 ALT 결과에는 fit_alt_model() 결과가 필요합니다.")
    _set_font()
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)

    use_voltage = float(result["use_voltage"])
    maximum_voltage = float(data["volt"].max())
    voltage_grid = np.linspace(use_voltage, maximum_voltage + 0.3, 260)
    parameters = result["parameters"]
    beta = float(parameters["beta"])

    def b_life(probability: float, voltage: np.ndarray | float) -> np.ndarray:
        eta = float(parameters["a"]) * np.asarray(voltage, float) ** float(parameters["n"])
        return eta * (-math.log1p(-probability)) ** (1 / beta)

    fig, ax = plt.subplots(figsize=figsize)
    for probability, label, style, color in [
        (0.01, "B1", ":", "#E87722"),
        (0.10, "B10", "-", "#CB3E38"),
        (0.50, "B50", "-", "#0B3B6D"),
    ]:
        ax.plot(
            voltage_grid,
            b_life(probability, voltage_grid),
            linestyle=style,
            color=color,
            linewidth=2.8,
            label=label,
        )

    levels = np.sort(data["volt"].unique())
    palette = ["#2F7DB8", "#CB3E38", "#2A8C62", "#E87722"]
    markers = ["o", "s", "D", "^"]
    for index, voltage in enumerate(levels):
        subset = data.loc[data["volt"] == voltage]
        ax.scatter(
            subset["volt"],
            subset["time"],
            s=58,
            alpha=0.80,
            color=palette[index % len(palette)],
            marker=markers[index % len(markers)],
            edgecolor="white",
            linewidth=0.8,
            label=f"{voltage:g} V 관측",
            zorder=4,
        )

    ax.axvline(
        use_voltage,
        color="#7650A8",
        linestyle="--",
        linewidth=1.6,
        label=f"{use_voltage:g} V 사용조건",
    )
    ax.annotate(
        f"{use_voltage:g} V는 시험점 밖 외삽",
        (use_voltage, float(result["quantiles"]["B10"]["estimate"])),
        xytext=(16, 24),
        textcoords="offset points",
        color="#7650A8",
        arrowprops={"arrowstyle": "->", "color": "#7650A8", "lw": 1.1},
    )
    ax.set_yscale("log")
    ax.set_xlabel("전압(V)")
    ax.set_ylabel("수명시간(분, 로그축)")
    ax.set_title(title, fontsize=18, fontweight="bold", color="#0B3B6D")
    ax.grid(which="both", alpha=0.22)
    ax.legend(frameon=False, ncol=2)
    ax.spines[["top", "right"]].set_visible(False)
    if math.isclose(figsize[0], figsize[1]):
        ax.set_box_aspect(1)
    fig.tight_layout()
    fig.savefig(output, dpi=200, facecolor="white")
    plt.close(fig)
    return output


def save_model_results(
    output_dir: str | Path,
    baseline_result: dict[str, Any] | None = None,
    grease_result: dict[str, Any] | None = None,
    motor_result: dict[str, Any] | None = None,
    context: dict[str, Any] | None = None,
) -> dict[str, Path]:
    """
    ## 작업
    기본·구리스·모터 ALT 결과를 JSON으로 저장하고 통합 결과를 갱신한다.

    ## 입력
    - `output_dir`: 모델 JSON 저장 폴더
    - `baseline_result`: `fit_alt_model()`의 기본모델 결과
    - `grease_result`: `analyze_improvement()`의 구리스 결과
    - `motor_result`: `analyze_improvement()`의 모터 변경 결과
    - `context`: 입력 파일, 분포 비교, 형상모수 검정 등 추가 근거

    ## 출력
    - `dict`: 생성 또는 갱신된 모델 JSON의 이름과 경로

    `reliability` 적합객체와 분포객체는 제외하고 재현에 필요한
    계수·공분산·수명예측·검정 결과만 JSON으로 저장한다.
    """
    directory = Path(output_dir)
    directory.mkdir(parents=True, exist_ok=True)
    combined_path = directory / "00_ALT_모델_추정결과_통합.json"
    previous_context: dict[str, Any] = {}
    previous_models: dict[str, Any] = {}
    if combined_path.exists():
        with combined_path.open("r", encoding="utf-8") as file:
            previous = json.load(file)
        previous_context = previous.get("context", {})
        previous_models = previous.get("models", {})
    combined = {
        "schema_version": "3.0",
        "analysis_scope": "기본 ALT 분석과 구리스·모터 개선효과 검증",
        "excluded_scope": "무고장 보증시험 시간 산출",
        "context": previous_context,
        "models": previous_models,
    }
    combined["context"].update(_json_safe(context or {}))

    specifications = [
        ("baseline", "baseline_weibull_power", baseline_result, "01_개선전_기본_ALT_모델.json"),
        ("grease", "grease_weibull_power_with_improvement_covariate", grease_result, "02_개선안1_구리스_ALT_모델.json"),
        ("motor", "motor_weibull_power_with_improvement_covariate", motor_result, "03_개선안2_모터_ALT_모델.json"),
    ]
    outputs: dict[str, Path] = {}
    for key, model_id, result, filename in specifications:
        if result is None:
            continue
        clean_result = _json_safe(result)
        payload = {
            "schema_version": "3.0",
            "model_id": model_id,
            "analysis_scope": combined["analysis_scope"],
            "excluded_scope": combined["excluded_scope"],
            "context": combined["context"],
            "result": clean_result,
        }
        path = directory / filename
        _write_json(path, payload)
        outputs[key] = path
        combined["models"][key] = clean_result

    _write_json(combined_path, combined)
    alias_path = directory / "ALT_모델_추정결과.json"
    _write_json(alias_path, combined)
    outputs["combined"] = combined_path
    outputs["compatibility_alias"] = alias_path
    return outputs


def plot_3v_result(
    result: dict[str, Any],
    output_path: str | Path,
    comparison_result: dict[str, Any] | None = None,
) -> Path:
    """
    ## 작업
    실사용조건의 Weibull 수명분포와 B10 95% 신뢰구간을 그린다.
    개선안 결과는 개선 전·후 분포를 같은 축에 표시한다.

    ## 입력
    - `result`: `fit_alt_model()` 또는 `analyze_improvement()` 결과
    - `output_path`: PNG 저장 경로
    - `comparison_result`: 추가 비교 결과. 생략 가능

    ## 출력
    - `Path`: 저장된 PNG 파일 경로

    시험전압 관측점은 넣지 않고 실사용조건의 외삽 분포만 표시한다.
    """
    del comparison_result
    if result.get("analysis") not in {"baseline", "improvement"}:
        raise ValueError("fit_alt_model() 또는 analyze_improvement() 결과가 필요합니다.")
    _set_font()
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    p = np.linspace(0.005, 0.995, 700)
    y = _probability_y(p)
    fig, ax = plt.subplots(figsize=(8, 8))
    if result["analysis"] == "baseline":
        series = [("기본 ALT", result["distribution_use"], result["quantiles"], "#0B3B6D")]
    else:
        series = [
            ("개선 전", result["distributions_use"]["before"], result["quantiles"]["before"], "#0B3B6D"),
            ("개선 후", result["distributions_use"]["after"], result["quantiles"]["after"], "#E87722"),
        ]
    for label, distribution, quantiles, color in series:
        ax.plot(distribution.quantile(p), y, color=color, linewidth=4, label=label)
        b10 = quantiles["B10"]
        y10 = float(_probability_y(0.10))
        ax.axvspan(b10["lower"], b10["upper"], color=color, alpha=0.09)
        ax.axvline(b10["estimate"], color=color, linestyle="--", linewidth=1.8)
        ax.scatter([b10["estimate"]], [y10], s=95, color=color, edgecolor="white", zorder=5)
        ax.annotate(
            f"{label} B10 {b10['estimate']:,.1f}분\n95% CI {b10['lower']:,.1f}~{b10['upper']:,.1f}분",
            (b10["estimate"], y10), xytext=(8, 18 if label != "개선 후" else -48),
            textcoords="offset points", fontsize=12, color=color,
        )
    ticks = np.array([0.01, 0.02, 0.03, 0.05, 0.10, 0.20, 0.30, 0.50, 0.70, 0.90, 0.95, 0.99])
    ax.set_xscale("log")
    ax.set_yticks(_probability_y(ticks))
    ax.set_yticklabels([f"{v:g}" for v in ticks * 100])
    ax.set_ylim(_probability_y(0.008), _probability_y(0.992))
    ax.set_xlabel("수명 time (분, 로그축)", fontsize=15)
    ax.set_ylabel("누적 고장확률 (%)", fontsize=15)
    ax.set_title(f"{result['use_voltage']:g} V 실사용조건 Weibull 수명분포", fontsize=24, fontweight="bold", color="#0B3B6D")
    ax.text(0.99, 0.03, result["note"], transform=ax.transAxes, ha="right", color="#667085", fontsize=11)
    ax.grid(which="both", alpha=0.25)
    ax.legend(frameon=False, fontsize=13)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(output, dpi=200, facecolor="white")
    plt.close(fig)
    return output



def _json_safe(value: Any) -> Any:
    excluded = {
        "fit_object",
        "distribution_use",
        "restricted_fit_object",
        "distributions_use",
    }
    if isinstance(value, dict):
        return {str(key): _json_safe(item) for key, item in value.items() if key not in excluded}
    if isinstance(value, (list, tuple)):
        return [_json_safe(item) for item in value]
    if isinstance(value, np.ndarray):
        return value.tolist()
    if isinstance(value, np.generic):
        return value.item()
    if isinstance(value, pd.DataFrame):
        return value.to_dict(orient="records")
    if isinstance(value, pd.Series):
        return value.to_dict()
    if isinstance(value, Path):
        return str(value)
    if value is None or isinstance(value, (str, int, float, bool)):
        return value
    return str(value)


def _write_json(path: Path, data: dict[str, Any]) -> None:
    with path.open("w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=2)
        file.write("\n")


def _validate_frame(data: pd.DataFrame, require_improvement: bool = False) -> None:
    required = {"volt", "time"} | ({"improved"} if require_improvement else set())
    missing = required - set(data.columns)
    if missing or data.empty:
        raise ValueError(f"필수 컬럼 또는 데이터가 없습니다: {sorted(missing)}")
    if (data[["volt", "time"]] <= 0).any().any():
        raise ValueError("volt와 time은 0보다 커야 합니다.")


def _validate_options(use_voltage: float, confidence: float) -> None:
    if use_voltage <= 0 or not 0 < confidence < 1:
        raise ValueError("use_voltage>0, 0<confidence<1 조건이 필요합니다.")


def _format_parameters(distribution: str, fit: Any) -> str:
    if distribution in {"Weibull", "Loglogistic"}:
        return f"alpha={fit.alpha:.6g}, beta={fit.beta:.6g}"
    if distribution == "Lognormal":
        return f"mu={fit.mu:.6g}, sigma={fit.sigma:.6g}"
    return f"Lambda={fit.Lambda:.6g}"


def _common_shape_nll(params: np.ndarray, data: pd.DataFrame, levels: np.ndarray) -> float:
    index = {float(level): i for i, level in enumerate(levels)}
    beta = math.exp(float(params[-1]))
    log_time = np.log(data["time"].to_numpy(float))
    log_eta = params[np.array([index[float(v)] for v in data["volt"]], dtype=int)]
    z = np.clip(beta * (log_time - log_eta), -745, 700)
    return -float(np.sum(math.log(beta) - log_eta + (beta - 1) * (log_time - log_eta) - np.exp(z)))


def _power_nll(params: np.ndarray, data: pd.DataFrame, improvement: bool) -> float:
    b0, n_value = params[:2]
    gamma = float(params[2]) if improvement else 0.0
    beta = math.exp(float(params[-1]))
    log_time = np.log(data["time"].to_numpy(float))
    log_eta = b0 + n_value * np.log(data["volt"].to_numpy(float))
    if improvement:
        log_eta += gamma * data["improved"].to_numpy(float)
    z = np.clip(beta * (log_time - log_eta), -745, 700)
    return -float(np.sum(math.log(beta) - log_eta + (beta - 1) * (log_time - log_eta) - np.exp(z)))


def _hessian(func: Any, point: np.ndarray) -> np.ndarray:
    point = np.asarray(point, float)
    size = len(point)
    step = 1e-4 * np.maximum(1, np.abs(point))
    hessian = np.zeros((size, size))
    center = func(point)
    for i in range(size):
        ei = np.zeros(size); ei[i] = step[i]
        hessian[i, i] = (func(point + ei) - 2 * center + func(point - ei)) / step[i] ** 2
        for j in range(i + 1, size):
            ej = np.zeros(size); ej[j] = step[j]
            value = (func(point + ei + ej) - func(point + ei - ej) - func(point - ei + ej) + func(point - ei - ej)) / (4 * step[i] * step[j])
            hessian[i, j] = hessian[j, i] = value
    return hessian


def _quantile_table(params: np.ndarray, covariance: np.ndarray, voltage: float, improved: int, confidence: float) -> dict[str, dict[str, float]]:
    return {label: _quantile_ci(params, covariance, voltage, improved, p, confidence) for label, p in {"B1": 0.01, "B10": 0.10, "B50": 0.50}.items()}


def _quantile_ci(params: np.ndarray, covariance: np.ndarray, voltage: float, improved: int, p: float, confidence: float) -> dict[str, float]:
    has_improvement = len(params) == 4
    beta = math.exp(float(params[-1]))
    gamma = float(params[2]) if has_improvement else 0.0
    q = -math.log(1 - p)
    log_life = float(params[0] + params[1] * math.log(voltage) + gamma * improved + math.log(q) / beta)
    gradient = np.zeros(len(params)); gradient[0] = 1; gradient[1] = math.log(voltage); gradient[-1] = -math.log(q) / beta
    if has_improvement:
        gradient[2] = improved
    se = math.sqrt(max(0, float(gradient @ covariance @ gradient)))
    z = float(norm.ppf(0.5 + confidence / 2))
    return {"probability": p, "estimate": math.exp(log_life), "lower": math.exp(log_life - z * se), "upper": math.exp(log_life + z * se), "log_standard_error": se}


def _probability_y(probability: np.ndarray | float) -> np.ndarray:
    return np.log(-np.log1p(-np.asarray(probability, float)))


def _set_font() -> None:
    available = {font.name for font in fm.fontManager.ttflist}
    for name in ("Hyundai Sans Head KR", "Hyundai Sans Text KR", "Malgun Gothic", "Arial"):
        if name in available:
            plt.rcParams["font.family"] = name
            break
    plt.rcParams["axes.unicode_minus"] = False
