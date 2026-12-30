# -*- coding: utf-8 -*-
"""
16일차 TEP 실습 준비 파일 (실습 1–7과 추가 파일이 함께 씁니다)

노트북 맨 위의 준비 칸이 이 파일을 실행합니다. 하는 일은 두 가지입니다. 고칠 필요는 없습니다.
  1. 데이터/TEP 폴더의 자료 44개를 읽는다.
  2. 실습마다 만든 함수를 모두 준비한다. 그래서 어느 파일이든 혼자 실행된다.
"""
# ═════════ 라이브러리와 한글 글꼴 ═════════
import os, base64, hashlib, json, time, warnings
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
from scipy import stats

# ═════════ 자료 읽기 ═════════
DATA = Path(__file__).resolve().parent.parent / "데이터" / "TEP"
if len(list(DATA.glob("d*.dat"))) < 44:
    raise FileNotFoundError(f"자료를 찾을 수 없습니다: {DATA}\n압축을 모두 풀고, 학생판 폴더를 통째로 옮긴 뒤 다시 실행하세요.")

TAGS = {
        "XMEAS1": "A 공급 유량",
        "XMEAS2": "D 공급 유량",
        "XMEAS3": "E 공급 유량",
        "XMEAS4": "A·C 공급 유량",
        "XMEAS5": "재순환 유량",
        "XMEAS6": "반응기 투입 유량",
        "XMEAS7": "반응기 압력",
        "XMEAS8": "반응기 수위",
        "XMEAS9": "반응기 온도",
        "XMEAS10": "퍼지 유량",
        "XMEAS11": "분리기 온도",
        "XMEAS12": "분리기 수위",
        "XMEAS13": "분리기 압력",
        "XMEAS14": "분리기 하부 유량",
        "XMEAS15": "스트리퍼 수위",
        "XMEAS16": "스트리퍼 압력",
        "XMEAS17": "스트리퍼 하부 유량",
        "XMEAS18": "스트리퍼 온도",
        "XMEAS19": "스트리퍼 스팀 유량",
        "XMEAS20": "압축기 동력",
        "XMEAS21": "반응기 냉각수 출구 온도",
        "XMEAS22": "분리기 냉각수 출구 온도",
        "XMEAS23": "반응기 투입 A 농도",
        "XMEAS24": "반응기 투입 B 농도",
        "XMEAS25": "반응기 투입 C 농도",
        "XMEAS26": "반응기 투입 D 농도",
        "XMEAS27": "반응기 투입 E 농도",
        "XMEAS28": "반응기 투입 F 농도",
        "XMEAS29": "퍼지 A 농도",
        "XMEAS30": "퍼지 B 농도",
        "XMEAS31": "퍼지 C 농도",
        "XMEAS32": "퍼지 D 농도",
        "XMEAS33": "퍼지 E 농도",
        "XMEAS34": "퍼지 F 농도",
        "XMEAS35": "퍼지 G 농도",
        "XMEAS36": "퍼지 H 농도",
        "XMEAS37": "제품 D 농도",
        "XMEAS38": "제품 E 농도",
        "XMEAS39": "제품 F 농도",
        "XMEAS40": "제품 G 농도",
        "XMEAS41": "제품 H 농도",
        "XMV1": "D 공급 밸브",
        "XMV2": "E 공급 밸브",
        "XMV3": "A 공급 밸브",
        "XMV4": "A·C 공급 밸브",
        "XMV5": "압축기 재순환 밸브",
        "XMV6": "퍼지 밸브",
        "XMV7": "분리기 하부 밸브",
        "XMV8": "스트리퍼 하부 밸브",
        "XMV9": "스트리퍼 스팀 밸브",
        "XMV10": "반응기 냉각수 밸브",
        "XMV11": "응축기 냉각수 밸브"}
COLS = list(TAGS)

def read_dat(name):
    """TEP 자료 파일 하나를 읽어 변수 이름을 붙인다."""
    a = np.loadtxt(DATA / name)
    if a.shape[0] == 52: a = a.T                          # d00.dat만 행과 열이 바뀌어 저장돼 있다
    return pd.DataFrame(a, columns=COLS)

train = {i: read_dat(f"d{i:02d}.dat") for i in range(22)}       # 학습용. 0번은 정상, 1–21번은 고장
test  = {i: read_dat(f"d{i:02d}_te.dat") for i in range(22)}    # 시험용. 고장은 160행 뒤에 시작
START = 160                                               # 시험 자료에서 고장이 시작되는 행
HOURS = np.arange(960) * 3 / 60                           # 3분 간격 → 시간

# ═════════ 실습 1에서 정한 목표 ═════════
GOAL_MINUTES = 30        # 고장이 시작된 뒤 이 시간 안에 알아챈다
GOAL_FALSE   = 0.01      # 정상 구간의 오경보율

# ═════════ 실습 2에서 만든 함수 ═════════
def change_rank(fault, top=8):
    """고장 뒤 평균 변화와 흔들림 변화가 큰 변수를 그린다."""
    normal, bad = train[0], test[fault].iloc[START:]
    shift  = ((bad.mean() - normal.mean()).abs() / normal.std()).sort_values(ascending=False).head(top)[::-1]
    spread = (bad.std() / normal.std()).sort_values(ascending=False).head(top)[::-1]
    fig, axes = plt.subplots(1, 2, figsize=(12, 3.6), constrained_layout=True)
    for ax, s, title, unit in [(axes[0], shift, "평균이 움직인 크기", "정상 표준편차의 몇 배"),
                               (axes[1], spread, "흔들림이 커진 정도", "정상 흔들림의 몇 배")]:
        ax.barh([f"{t}  {TAGS[t]}" for t in s.index], s.values, color=BLUE, height=0.6)
        for y, v in enumerate(s.values): ax.text(v, y, f" {v:.1f}", va="center", fontsize=9)
        ax.set(title=f"고장 {fault}: {title}", xlabel=unit); ax.grid(axis="y", visible=False); ax.margins(x=0.12)
    plt.show()

def plot_series(fault, tags):
    fig, axes = plt.subplots(len(tags), 1, figsize=(11, 1.75 * len(tags)), sharex=True, constrained_layout=True)
    for ax, t in zip(np.atleast_1d(axes), tags):
        ax.plot(HOURS, test[fault][t], color=BLUE, lw=1.1)
        ax.axvline(START * 3 / 60, color=GRAY, ls="--", lw=1.3)
        ax.set_title(f"{t}  {TAGS[t]}", fontsize=10.5)
    np.atleast_1d(axes)[0].text(START * 3 / 60 + 0.3, 0.88, "고장 시작", transform=np.atleast_1d(axes)[0].get_xaxis_transform(), color=GRAY, fontsize=9)
    np.atleast_1d(axes)[-1].set_xlabel("경과 시간 (h)"); plt.show()

def plot_hist(fault, tags):
    fig, axes = plt.subplots(1, len(tags), figsize=(5.8 * len(tags), 3.3), constrained_layout=True)
    for ax, t in zip(np.atleast_1d(axes), tags):
        a, b = train[0][t], test[fault][t].iloc[START:]
        bins = np.histogram_bin_edges(np.r_[a, b], bins=40)
        ax.hist(a, bins, density=True, color=BLUE, alpha=0.65, label="정상")
        ax.hist(b, bins, density=True, color=ORANGE, alpha=0.65, label=f"고장 {fault}")
        ax.set(title=f"{t}  {TAGS[t]}", ylabel="밀도"); ax.legend(frameon=False)
    plt.show()

# ═════════ 실습 3에서 만든 함수 ═════════
def spc_limits(x, method="s"):
    """정상 자료 x로 중심선, 하한, 상한, σ를 구한다."""
    x = np.asarray(x, float)
    if method == "MR":
        sigma = np.abs(np.diff(x)).mean() / 1.128        # 8일차 공식: 평균 이동범위 / 1.128
    else:
        sigma = x.std(ddof=1)                            # 정상 자료 전체의 표준편차
    return x.mean(), x.mean() - 3 * sigma, x.mean() + 3 * sigma, sigma

def first_alarm(out, run=3):
    """고장 시작 뒤 run점이 연속으로 벗어날 때까지 걸린 시간(분). 없으면 None."""
    count = 0
    for k, v in enumerate(np.asarray(out)[START:]):
        count = count + 1 if v else 0
        if count == run:
            return k * 3
    return None

def score(out_fault, out_normal):
    """감지율(고장 구간에서 벗어난 비율), 첫 경보(분), 오경보율(정상 자료에서 벗어난 비율)"""
    return {"감지율": float(np.mean(out_fault[START:])), "첫 경보(분)": first_alarm(out_fault),
            "오경보율": float(np.mean(out_normal))}

def show_chart(y, cl, lcl, ucl, out, title, ylabel):
    fig, ax = plt.subplots(figsize=(11, 3.3), constrained_layout=True)
    ax.plot(HOURS, y, color=BLUE, lw=1.0, zorder=2)
    ax.scatter(HOURS[out], np.asarray(y)[out], s=12, color=RED, zorder=3, label="한계를 벗어난 점")
    for v, name in [(ucl, "UCL"), (cl, "CL"), (lcl, "LCL")]:
        if v is None: continue
        narrow = lcl is not None and np.max(ucl - lcl) < 0.15 * np.ptp(y)     # 한계선 사이가 좁으면 글자가 겹친다
        v = np.broadcast_to(v, len(HOURS))
        ax.plot(HOURS, v, color=GRAY, ls="-" if name == "CL" else "--", lw=1.3, zorder=1)
        if not (narrow and name == "CL"):
            ax.text(HOURS[-1] + 0.4, v[-1], name, va={"UCL": "bottom", "LCL": "top"}.get(name, "center") if narrow else "center", fontsize=9, color=GRAY)
    ax.axvline(START * 3 / 60, color=GRAY, lw=1, ls=":")
    ax.text(START * 3 / 60 - 0.3, 0.93, "고장 시작", ha="right", transform=ax.get_xaxis_transform(), color=GRAY, fontsize=9)
    ax.set(title=title, xlabel="경과 시간 (h)", ylabel=ylabel); ax.legend(frameon=False, loc="upper right", bbox_to_anchor=(1, 1.16))
    plt.show()

def report(r, name=""):
    t = "없음" if r["첫 경보(분)"] is None else f"{r['첫 경보(분)']}분 뒤"
    print(f"{name}감지율 {r['감지율']:.1%} | 첫 경보 {t} | 정상 자료 오경보율 {r['오경보율']:.1%}")

def i_chart(fault, tag, method="s", plot=True):
    """개별값 관리도. method='MR'이면 8일차 공식, 's'이면 전체 표준편차."""
    cl, lcl, ucl, _ = spc_limits(train[0][tag], method)
    out = lambda d: ((d[tag] < lcl) | (d[tag] > ucl)).values
    r = score(out(test[fault]), out(test[0]))
    if plot:
        show_chart(test[fault][tag].values, cl, lcl, ucl, out(test[fault]), f"고장 {fault} · {tag} {TAGS[tag]} · 개별값 관리도(σ = {method})", TAGS[tag])
        report(r)
    return r

def ewma(x, start, lam=0.2):
    """EWMA 통계량. z0 = start(정상 평균)"""
    z, out = start, []
    for v in np.asarray(x, float):
        z = lam * v + (1 - lam) * z
        out.append(z)
    return np.array(out)

def ewma_chart(fault, tag, lam=0.2, plot=True):
    mu, _, _, sg = spc_limits(train[0][tag], "s")
    t = np.arange(1, 961)
    half = 3 * sg * np.sqrt(lam / (2 - lam) * (1 - (1 - lam) ** (2 * t)))     # 8일차 p.92
    z = {k: ewma(test[k][tag], mu, lam) for k in (fault, 0)}
    out = {k: np.abs(v - mu) > half for k, v in z.items()}
    r = score(out[fault], out[0])
    if plot:
        show_chart(z[fault], mu, mu - half, mu + half, out[fault], f"고장 {fault} · {tag} {TAGS[tag]} · EWMA 관리도(λ = {lam})", "EWMA")
        report(r)
    return r

MU, SD = train[0].mean(), train[0].std()
R_INV = np.linalg.pinv(((train[0] - MU) / SD).corr().values)
n, p = train[0].shape
T2_LIMIT = p * (n - 1) * (n + 1) / (n * (n - p)) * stats.f.ppf(0.99, p, n - p)

def t2(d):
    z = ((d - MU) / SD).values
    return np.einsum("ij,jk,ik->i", z, R_INV, z)

def t2_chart(fault, plot=True):
    y, y0 = t2(test[fault]), t2(test[0])
    r = score(y > T2_LIMIT, y0 > T2_LIMIT)
    if plot:
        show_chart(np.log10(y), None, None, np.log10(T2_LIMIT), y > T2_LIMIT, f"고장 {fault} · T² 관리도(변수 52개 전체)", "T²의 상용로그")
        report(r)
    return r

def first_movers(fault, top=6):
    """관리한계를 먼저 벗어난 순서로 변수를 보여 준다. 정상 자료 오경보율이 1%를 넘는 변수는 뺀다."""
    rows = []
    for tag in COLS:
        r = i_chart(fault, tag, plot=False)
        if r["오경보율"] <= GOAL_FALSE and r["첫 경보(분)"] is not None:
            rows.append({"변수": f"{tag} {TAGS[tag]}", "첫 경보(분)": r["첫 경보(분)"], "감지율": r["감지율"]})
    d = pd.DataFrame(rows, columns=["변수", "첫 경보(분)", "감지율"]).sort_values(["첫 경보(분)", "감지율"], ascending=[True, False]).head(top)
    display(d.assign(감지율=d["감지율"].map("{:.0%}".format)).set_index("변수"))

# ═════════ 실습 4에서 만든 함수 ═════════
CAUSES = {int(k): v for k, v in json.loads(base64.b64decode("eyIxIjogIkHCt0Mg6rO16riJIOybkOujjOydmCBBL0Mg67mE7JyoIOuzgO2ZlCIsICIyIjogIkHCt0Mg6rO16riJIOybkOujjOydmCBCIOyEseu2hCDspp3qsIAiLCAiMyI6ICJEIOybkOujjCDsmKjrj4Qg67OA7ZmUIiwgIjQiOiAi67CY7J2R6riwIOuDieqwgeyImCDsnoXqtawg7Jio64+EIOuzgO2ZlCIsICI1IjogIuydkey2leq4sCDrg4nqsIHsiJgg7J6F6rWsIOyYqOuPhCDrs4DtmZQiLCAiNiI6ICJBIOybkOujjCDqs7XquIkg64GK6rmAIiwgIjciOiAiQcK3QyDqs7XquIkg7JWV66ClIOyggO2VmCIsICI4IjogIkHCt0Mg6rO16riJIOybkOujjCDsobDshLHsnbQg67aI6rec7LmZ7ZWY6rKMIOuzgO2VqCIsICI5IjogIkQg7JuQ66OMIOyYqOuPhOqwgCDrtojqt5zsuZntlZjqsowg67OA7ZWoIiwgIjEwIjogIkMg7JuQ66OMIOyYqOuPhOqwgCDrtojqt5zsuZntlZjqsowg67OA7ZWoIiwgIjExIjogIuuwmOydkeq4sCDrg4nqsIHsiJgg7J6F6rWsIOyYqOuPhOqwgCDrtojqt5zsuZntlZjqsowg67OA7ZWoIiwgIjEyIjogIuydkey2leq4sCDrg4nqsIHsiJgg7J6F6rWsIOyYqOuPhOqwgCDrtojqt5zsuZntlZjqsowg67OA7ZWoIiwgIjEzIjogIuuwmOydkSDsho3rj4TqsIAg7ISc7ISc7Z6IIOuzgO2VqCIsICIxNCI6ICLrsJjsnZHquLAg64OJ6rCB7IiYIOuwuOu4jCDqs6DssKkiLCAiMTUiOiAi7J2R7LaV6riwIOuDieqwgeyImCDrsLjruIwg6rOg7LCpIiwgIjE2IjogIuybkOyduCDruYTqs7XqsJwiLCAiMTciOiAi7JuQ7J24IOu5hOqzteqwnCIsICIxOCI6ICLsm5Dsnbgg67mE6rO16rCcIiwgIjE5IjogIuybkOyduCDruYTqs7XqsJwiLCAiMjAiOiAi7JuQ7J24IOu5hOqzteqwnCIsICIyMSI6ICJBwrdDIOqzteq4iSDrsLjruIzqsIAg7ZWcIOychOy5mOyXkCDqs6DsoJXrkKgifQ==").decode()).items()}
def fault_table():
    """고장 21건마다 가장 잘 잡은 변수와 T² 결과를 정리한다."""
    rows = []
    for f in range(1, 22):
        best = max((r["감지율"], tag, r["첫 경보(분)"]) for tag in COLS
                   for r in [i_chart(f, tag, plot=False)] if r["오경보율"] <= GOAL_FALSE)
        r2 = t2_chart(f, plot=False)
        rows.append({"고장": f, "공개된 원인": CAUSES[f], "가장 잘 잡은 변수": f"{best[1]} {TAGS[best[1]]}",
                     "개별값 감지율": best[0], "T² 감지율": r2["감지율"], "T² 첫 경보(분)": r2["첫 경보(분)"]})
    d = pd.DataFrame(rows).set_index("고장")
    d["T² 첫 경보(분)"] = d["T² 첫 경보(분)"].astype("Int64")
    return d

# ═════════ 실습 5에서 만든 함수 ═════════
from sklearn.ensemble import IsolationForest, RandomForestClassifier
CUT = 384                                                                     # 학습 자료 480행의 앞 80%

def make_xy(source, faults, start=0):
    """고장별 자료를 세로로 쌓고 이름표를 붙인다. 정상 자료의 평균과 표준편차로 표준화한다."""
    X = np.concatenate([((source[f].iloc[start:] - MU) / SD).values for f in faults])
    y = np.concatenate([np.full(len(source[f]) - start, f) for f in faults])
    return X.astype("float32"), y

def make_windows(source, faults, window, start=0, stop=None):
    X, y = [], []
    for f in faults:
        a = ((source[f].iloc[start:stop] - MU) / SD).values.astype("float32")
        X.append(np.stack([a[k:k + window] for k in range(len(a) - window + 1)]))
        y.append(np.full(len(a) - window + 1, f - 1))     # 고장 1~21 → 이름표 0~20
    return np.concatenate(X), np.concatenate(y)

def my_iso(fault, tags):
    """고른 변수만 보여 준 Isolation Forest로 고장을 찾는다. 정상 자료만 배운다"""
    model = IsolationForest(n_estimators=200, random_state=0).fit(train[0][tags])
    limit = np.percentile(-model.score_samples(train[0][tags]), 99)          # 정상 점수의 99% 자리가 경보선
    out   = lambda d: -model.score_samples(d[tags]) > limit
    return score(out(test[fault]), out(test[0]))

def my_data(faults, tags, length):
    """고른 고장, 변수, 길이로 학습·검증·시험 자료를 만든다. 이름표는 0, 1, 2 …로 바꾼다"""
    cols, number = [list(COLS).index(t) for t in tags], {f - 1: k for k, f in enumerate(faults)}
    data = []
    for source, start, stop in [(train, 0, CUT), (train, CUT, None), (test, START, None)]:
        W, v = make_windows(source, faults, length, start, stop)
        data.append((W[:, :, cols], np.array([number[k] for k in v])))
    return data

def my_rf(faults, tags, length):
    """내 RandomForest를 만들어 학습·검증 정확도와, 나중에 시험 자료로 채점할 함수를 돌려준다"""
    (X, y), (X_va, y_va), (X_te, y_te) = my_data(faults, tags, length)
    flat  = lambda W: W.reshape(len(W), -1)                                   # 길이 × 변수를 한 줄로 편다
    model = RandomForestClassifier(n_estimators=200, random_state=0, n_jobs=-1).fit(flat(X), y)
    return {"학습 정확도": model.score(flat(X), y), "검증 정확도": model.score(flat(X_va), y_va)}, lambda: (y_te, model.predict(flat(X_te)))

# ═════════ 개인 실습의 기록표와 입력 확인 (실습 5, 6) ═════════
def _short(v):
    """기록표 칸에 짧게 적기"""
    if isinstance(v, (list, tuple)): return f"전체 {len(v)}개" if len(v) == len(COLS) else ", ".join(str(t) for t in v)
    return v

def add_record(records, condition, result, keep=None, show=True):
    """해 본 것을 기록표에 한 줄 더한다. 같은 조건을 다시 실행하면 그 줄만 새로 고친다."""
    row = {**{k: _short(v) for k, v in condition.items()}, **result, "_조건": condition, "_채점": keep}
    same = [k for k, r in enumerate(records) if r["_조건"] == condition]
    if same: records[same[0]] = row
    else: records.append(row)
    if show: show_records(records)

def show_records(records):
    """기록표를 보여 준다. 맨 왼쪽이 번호다."""
    d = pd.DataFrame([{k: v for k, v in r.items() if k[0] != "_"} for r in records], index=pd.RangeIndex(1, len(records) + 1, name="번호"))
    for c in d.columns:
        if c.endswith("정확도") or c == "감지율": d[c] = [f"{v:.1%}" for v in d[c]]
        elif c.endswith("오경보율"): d[c] = [f"{v:.1%}" for v in d[c]]
        elif c == "예측 오차": d[c] = [f"{v:.3f}" for v in d[c]]
        elif c == "첫 경보(분)": d[c] = ["없음" if pd.isna(v) else str(int(v)) for v in d[c]]
    display(d)

def clean_number(v, low, high):
    """low와 high 사이의 정수인지 확인한다. 비었거나 틀리면 None"""
    if v is None: return None
    try: n = int(str(v).strip())
    except ValueError: n = None
    if n is None or not low <= n <= high: print(f"{low}부터 {high} 사이의 숫자를 넣으세요. 지금 넣은 값: {v}"); return None
    return n

def clean_tags(v):
    """변수 이름을 확인해 목록으로 돌려준다. "전체"이면 52개. 비었거나 틀리면 None"""
    if v is None: return None
    if isinstance(v, str): v = list(COLS) if v.strip() == "전체" else [v]
    v = [str(t).strip().upper() for t in (v if isinstance(v, (list, tuple, set)) else [v])]
    bad = [t for t in v if t not in COLS]
    if bad or not v: print("없는 변수 이름입니다:", ", ".join(bad) or "(비어 있음)", '| 예: ["XMV11", "XMEAS22"]'); return None
    return [t for t in COLS if t in v]

def clean_faults(v, least=1):
    """고장 번호를 확인해 목록으로 돌려준다. 비었거나 틀리면 None"""
    if v is None: return None
    v = list(v) if isinstance(v, (list, tuple, set)) else [v]
    good = sorted({f for f in v if isinstance(f, int) and 1 <= f <= 21})
    if len(good) != len(set(map(str, v))) or len(good) < least: print(f"고장 번호는 1–21 가운데 {least}개 이상 넣으세요. 지금 넣은 값: {v}"); return None
    return good

def grade_record(records, number):
    """기록표에서 고른 모델을 시험 자료로 채점한다."""
    number = clean_number(number, 1, len(records))
    if number is None: print("기록표의 번호를 넣고 다시 실행하세요."); return
    r = records[number - 1]; names = r["_조건"]["구분할 고장"]; y, guess = r["_채점"]()
    print(f"{number}번 {r['모델']} | 검증 정확도 {r['검증 정확도']:.1%} → 시험 정확도 {np.mean(y == guess):.1%} (찍었을 때 {1 / len(names):.0%})")
    table = np.array([[np.sum((y == a) & (guess == b)) for b in range(len(names))] for a in range(len(names))])
    display(pd.DataFrame(table, index=[f"실제 고장 {f}" for f in names], columns=[f"답: 고장 {f}" for f in names]))

print("한글 글꼴:", FONT, f"| 정상 1건 + 고장 {len(train) - 1}건을 불러왔습니다.")
print("정상 학습 자료:", train[0].shape, "| 고장 4 학습 자료:", train[4].shape, "| 고장 4 시험 자료:", test[4].shape)
