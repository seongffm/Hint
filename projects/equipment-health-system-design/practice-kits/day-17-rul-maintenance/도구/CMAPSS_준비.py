# -*- coding: utf-8 -*-
"""
17일차 C-MAPSS 실습 준비 파일 (실습 1–5의 기초 코드가 함께 씁니다)

노트북 맨 위의 준비 칸이 이 파일을 실행합니다. 하는 일은 세 가지입니다. 고칠 필요는 없습니다.
  1. 데이터/CMAPSS 폴더의 자료를 읽는다.
  2. 비용, 준비 기간처럼 강사가 정한 가정과 시범에서 쓰는 값을 정한다.
  3. 실습마다 설명에 나오는 함수를 모두 준비한다. 그래서 어느 파일이든 혼자 실행된다.
"""
# ═════════ 라이브러리와 한글 글꼴 ═════════
import os, time, warnings
os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "3")        # TensorFlow 안내문 줄이기
os.environ.setdefault("TF_ENABLE_ONEDNN_OPTS", "0")
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm
from pathlib import Path
from matplotlib.colors import LinearSegmentedColormap
from IPython.display import display, Markdown
warnings.filterwarnings("ignore")

def set_korean_font():
    """PC에 있는 한글 글꼴을 고른다. Colab이면 나눔글꼴을 설치한다."""
    def find():
        have = {f.name for f in fm.fontManager.ttflist}
        return next((n for n in ("Malgun Gothic", "AppleGothic", "NanumGothic") if n in have), None)
    name = find()
    if name is None and "COLAB_RELEASE_TAG" in os.environ:
        os.system("apt-get -qq install -y fonts-nanum > /dev/null 2>&1")
        for p in Path("/usr/share/fonts/truetype/nanum").glob("*.ttf"):
            fm.fontManager.addfont(str(p))
        name = find()
    if name:
        plt.rcParams["font.family"] = name
    return name

FONT = set_korean_font()
plt.rcParams.update({"axes.unicode_minus": False, "figure.dpi": 100, "axes.grid": True, "grid.color": "#e7e7e7",
                     "grid.linewidth": 0.8, "axes.axisbelow": True, "axes.edgecolor": "#c2c2c2",
                     "axes.spines.top": False, "axes.spines.right": False, "axes.titlelocation": "left",
                     "axes.titleweight": "bold", "axes.labelcolor": "#666666",
                     "xtick.color": "#666666", "ytick.color": "#666666"})
BLUES = LinearSegmentedColormap.from_list("blue", ["#ffffff", "#9dc8f7", "#257de0", "#0e3d7e"])      # 표를 그림으로 그릴 때
BLUE, ORANGE, RED, GRAY = "#257de0", "#f47230", "#dc3c3d", "#666666"
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import Ridge
from sklearn.ensemble import RandomForestRegressor
MODEL_COLOR = {"출발점": BLUE}          # 모델마다의 색

# ═════════ 자료 읽기 ═════════
DATA = Path(__file__).resolve().parent.parent / "데이터" / "CMAPSS"
if not all((DATA / f"{n}_FD001.txt").exists() for n in ("train", "test")):
    raise FileNotFoundError(f"자료를 찾을 수 없습니다: {DATA}\n압축을 모두 풀고, 학생판 폴더를 통째로 옮긴 뒤 다시 실행하세요.")

NAMES = {
        "s1": "팬 입구 온도",
        "s2": "저압압축기 출구 온도",
        "s3": "고압압축기 출구 온도",
        "s4": "저압터빈 출구 온도",
        "s5": "팬 입구 압력",
        "s6": "바이패스 덕트 압력",
        "s7": "고압압축기 출구 압력",
        "s8": "팬 회전수",
        "s9": "코어 회전수",
        "s10": "엔진 압력비",
        "s11": "고압압축기 출구 정압",
        "s12": "연료유량 비율",
        "s13": "보정 팬 회전수",
        "s14": "보정 코어 회전수",
        "s15": "바이패스비",
        "s16": "연료·공기비",
        "s17": "블리드 엔탈피",
        "s18": "요구 팬 회전수",
        "s19": "보정 요구 팬 회전수",
        "s20": "고압터빈 냉각공기",
        "s21": "저압터빈 냉각공기"}
SENSORS = list(NAMES)
def read_cmapss(file):
    """빈칸으로 나뉜 원본 표를 읽어 열 이름을 붙인다."""
    return pd.read_csv(DATA / file, sep=r"\s+", header=None, names=["엔진", "사이클", "운전1", "운전2", "운전3"] + SENSORS)

runs = read_cmapss("train_FD001.txt")                      # 고장 날 때까지 운전한 엔진 100대

# ═════════ 가정과 시범에서 쓰는 값 ═════════
LEAD, REPAIR = 21, 3                                       # 부품 조달, 정비에 걸리는 사이클 (교재 p.60의 가정)
NEED = LEAD + REPAIR                                       # 발주부터 정비 완료까지 필요한 사이클
COST_FAIL, COST_PLAN = 8000, 1500                          # 운전 중 고장 1건, 계획 정비 1건 (만원)
GOAL_FAIL, GOAL_SAVE = 0, 0.30                             # 목표: 운전 중 고장 0대, 정기 교체보다 비용 30% 이상 절감
현상 = "같은 기종인데도 엔진마다 수명이 128사이클에서 362사이클까지 다르다. 정해진 주기로 교체하면 일찍 버리거나 늦게 교체한다."
손실 = "운전 중 고장은 1건에 8,000만 원, 너무 이른 정비는 남은 수명을 버리는 손실이다."
필요한_결정 = "정비 담당자가 엔진마다 부품을 발주할 시점을 정한다."
CAP = 125                                                  # 남은 수명의 상한
SCORED = ["s2", "s3", "s4", "s7", "s8", "s11", "s12", "s13", "s15", "s17", "s20", "s21"]      # 실습 2에서 상관이 0.6을 넘은 센서
OUT = Path("내결과/CMAPSS")

# ═════════ 실습 1에서 만든 것 ═════════
life = runs.groupby("엔진")["사이클"].max()                                      # 엔진별 수명
runs["RUL"] = runs["엔진"].map(life) - runs["사이클"]       # 남은 수명
runs["y"] = runs["RUL"].clip(upper=CAP)                    # 상한을 둔 정답

# ═════════ 실습 2에서 만든 것 ═════════
engines = np.arange(1, 101)
np.random.default_rng(42).shuffle(engines)
TEST_ENGINES, OPEN_ENGINES = engines[80:], engines[:80]
opened = runs[runs["엔진"].isin(OPEN_ENGINES)]                                 # 지금부터 볼 수 있는 엔진 80대
flat = [s for s in SENSORS if opened[s].std() < 0.01]                          # 거의 변하지 않는 센서
live = [s for s in SENSORS if s not in flat]

def look(number):
    """엔진 한 대의 센서를 모두 그린다. 옅은 선은 잰 값, 진한 선은 최근 10사이클 평균."""
    d = opened[opened["엔진"] == number]
    if d.empty: print("시험 엔진이거나 없는 번호입니다. 다른 번호를 넣으세요. 예:", sorted(int(e) for e in OPEN_ENGINES)[:8]); return
    fig, axes = plt.subplots(3, 5, figsize=(14, 6.4), sharex=True, constrained_layout=True)
    for ax in axes.flat[len(live):]: ax.axis("off")
    for ax, s in zip(axes.flat, live):
        ax.plot(d["사이클"], d[s], color="#9dc8f7", lw=0.8); ax.plot(d["사이클"], d[s].rolling(10).mean(), color=BLUE, lw=2)
        ax.set_title(f"{s} {NAMES[s]}", fontsize=9.5); ax.tick_params(labelsize=8); ax.ticklabel_format(axis="y", useOffset=False)
    fig.suptitle(f"엔진 {number}번 (수명 {len(d)}사이클)", x=0.01, ha="left", weight="bold"); plt.show()

def sensor_score(d, s):
    corr = np.mean([np.corrcoef(g["사이클"], g[s])[0, 1] for _, g in d.groupby("엔진")])
    early, late = d.loc[d["사이클"] <= 30, s], d.loc[d["RUL"] < 10, s]
    return corr, (late.mean() - early.mean()) / early.std()

# ═════════ 실습 3에서 만든 것 ═════════
TRAIN_ENGINES, VALID_ENGINES = OPEN_ENGINES[:60], OPEN_ENGINES[60:]
train, valid, test = (runs[runs["엔진"].isin(e)] for e in (TRAIN_ENGINES, VALID_ENGINES, TEST_ENGINES))
WINDOW, FEATURES = 30, ["현재값", "평균", "기울기"]                                # 묶음 하나의 사이클 수, 요약 세 가지
def make_input(data):
    """엔진마다 최근 30사이클씩 잘라 묶는다. 한 사이클씩 옮겨 가며 되풀이한다."""
    out = []
    for e, g in data.groupby("엔진"):
        w = np.lib.stride_tricks.sliding_window_view(g[live].values, WINDOW, axis=0).transpose(0, 2, 1)      # (묶음, 30사이클, 센서)
        k = slice(WINDOW - 1, None)                                            # 묶음의 마지막 사이클이 '지금'이다
        out.append({"엔진": np.full(len(w), e), "사이클": g["사이클"].values[k], "RUL": g["RUL"].values[k] if "RUL" in g else np.full(len(w), np.nan), "묶음": w})
    D = {k: np.concatenate([o[k] for o in out]) for k in out[0]}
    D["y"] = np.minimum(D["RUL"], CAP)                                         # 상한을 둔 정답
    return D

def block(D, sensors, window):
    """묶음에서 고른 센서와 최근 window사이클만 꺼낸다"""
    return D["묶음"][:, -window:][:, :, [live.index(s) for s in sensors]]

def table(D, sensors, features, window):
    """묶음마다 센서별 현재값, 평균, 기울기를 구해 옆으로 붙인다"""
    w = block(D, sensors, window); t = np.arange(window) - (window - 1) / 2
    summary = {"현재값": w[:, -1], "평균": w.mean(axis=1), "기울기": np.tensordot(w, t, axes=(1, 0)) / (t ** 2).sum()}
    return np.hstack([summary[f] for f in features])

def score(pred, D):
    """점수 네 가지. PHM08은 늦은 예측에 더 큰 벌점을 주는 점수로, 추가 파일에서 쓴다."""
    p, y = np.clip(pred, 0, CAP), D["y"]; e, near = p - y, D["RUL"] <= 50
    return {"RMSE": np.sqrt((e ** 2).mean()), "고장이 가까울 때 RMSE": np.sqrt((e[near] ** 2).mean()), "늦은 예측": (e[near] > 10).mean(),
            "PHM08": np.where(e < 0, np.exp(-e / 13) - 1, np.exp(e / 10) - 1).mean()}

def show(preds, D, cols=("RMSE", "고장이 가까울 때 RMSE", "늦은 예측")):
    """모델마다의 점수표를 보여 준다"""
    t = pd.DataFrame({n: score(p, D) for n, p in preds.items()}).T[list(cols)]
    display(t.style.format({"RMSE": "{:.1f}", "고장이 가까울 때 RMSE": "{:.1f}", "늦은 예측": "{:.0%}", "PHM08": "{:.2f}"})); return t
new_ridge = lambda: make_pipeline(StandardScaler(), Ridge(alpha=1.0))
new_rf    = lambda **k: RandomForestRegressor(**{"n_estimators": 100, "random_state": 0, "n_jobs": 1, **k})

def my_model(sensors, features, window, kind):
    """고른 센서, 요약, 길이로 모델을 학습하고, 남은 수명을 예측하는 함수를 돌려준다"""
    model = (new_ridge() if kind == "선형 회귀" else new_rf()).fit(table(tr, sensors, features, window), tr["y"])
    predict = lambda D: model.predict(table(D, sensors, features, window))
    predict.model = model                                                      # 나중에 모델 속을 들여다볼 때 쓴다
    return predict

def valid_score(f):
    """검증 엔진 20대의 점수"""
    return {k: v for k, v in score(f(va), va).items() if k != "PHM08"}

# 예측구간
LEVEL, CUTS = 90, [25, 50, 75, 100]                                            # 구간의 수준(%), 예측값을 다섯 칸으로 나누는 자리
clip = lambda p: np.clip(p, 0, CAP)                                            # 남은 수명은 0과 상한 사이

def make_interval(p, y, level=LEVEL):
    """예측 p와 정답 y의 오차로 구간의 폭을 정한다. 예측을 넣으면 (아래 끝, 위 끝)을 돌려주는 함수를 만든다"""
    p = clip(p); e, k, tail = y - p, np.digitize(p, CUTS), (1 - level / 100) / 2      # 오차 = 정답 − 예측
    width = np.array([np.quantile(e[k == i] if (k == i).sum() >= 20 else e, [tail, 1 - tail]) for i in range(5)])      # 칸마다 양쪽 끝
    return lambda q: tuple(clip(clip(q) + width[np.digitize(clip(q), CUTS)].T))

def valid_interval(p, level=LEVEL):
    """검증 엔진의 구간. 자기 오차를 미리 보지 않도록, 그 엔진을 뺀 나머지 엔진의 오차로 만든다"""
    lo, hi = np.zeros(len(p)), np.zeros(len(p))
    for e in np.unique(va["엔진"]):
        k = va["엔진"] == e; lo[k], hi[k] = make_interval(p[~k], va["y"][~k], level)(p[k])
    return lo, hi

def interval_score(lo, hi, D):
    """구간에 정답이 든 비율과, 고장이 가까울 때(남은 수명 50 이하) 구간의 평균 폭"""
    return {"구간에 든 비율": ((D["y"] >= lo - 1e-9) & (D["y"] <= hi + 1e-9)).mean(), "구간 폭": (hi - lo)[D["RUL"] <= 50].mean()}

# ═════════ 실습 4에서 만든 것 ═════════
def load_tf():
    """TensorFlow를 불러온다. 없는 PC이면 LSTM만 빼고 진행한다."""
    global TF_OK, tf, keras, layers
    try:
        import tensorflow as tf
        from tensorflow import keras
        from tensorflow.keras import layers
        tf.get_logger().setLevel("ERROR"); TF_OK = True
    except Exception:
        TF_OK = False; print("TensorFlow가 없는 PC라 딥러닝은 빼고 진행합니다.")

def my_lstm(sensors, window, units=32, epochs=10, lr=0.003, seed=0):
    """고른 센서, 길이, 뉴런 수, 반복 횟수로 LSTM을 학습한다. (예측 함수, 학습 기록, 모델)을 돌려준다"""
    mean, std = train[sensors].mean().values, train[sensors].std().values      # 크기 맞춤의 기준은 학습 엔진으로만
    cube  = lambda D: ((block(D, sensors, window) - mean) / std).astype("float32")
    keras.utils.set_random_seed(seed)                                          # 난수를 정해 두면 다시 실행해도 비슷한 결과가 나온다
    model = keras.Sequential([layers.Input((window, len(sensors))), layers.LSTM(units), layers.Dense(1)])
    model.compile(optimizer=keras.optimizers.Adam(learning_rate=lr), loss="mse")
    log = model.fit(cube(tr)[::2], tr["y"][::2] / CAP, validation_data=(cube(va), va["y"] / CAP),      # 겹치는 묶음이 많아 하나 걸러 하나만 쓴다
                    epochs=epochs, batch_size=128, verbose=0).history
    return (lambda D: model.predict(cube(D), batch_size=1024, verbose=0).ravel() * CAP), log, model

# ═════════ 실습 5에서 쓰는 것 ═════════
def keep_run(out, run):
    """run번 이어졌을 때만 True"""
    return np.convolve(np.asarray(out).astype(int), np.ones(run, int))[:len(out)] >= run

def make_models():
    """실습 3에서 만든 출발점 모델(센서 14개, 요약 세 가지, 선형 회귀)을 다시 만든다. 이름 → 예측 함수"""
    global tr, va, te
    tr, va, te = make_input(train), make_input(valid), make_input(test)
    return {"출발점": my_model(live, FEATURES, 30, "선형 회귀")}

print("한글 글꼴:", FONT)
print(f"고장까지 운전한 기록: 엔진 {runs['엔진'].nunique()}대, {len(runs):,}행")
