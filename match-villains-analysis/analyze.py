"""
What do Match Villains players praise and complain about?
Theme analysis of 6,000 Google Play reviews (collected with collect_reviews.py).

Run:  python analyze.py   ->  charts/ + results.json
"""
import json
import os
import warnings
import re
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

warnings.filterwarnings("ignore", message="This pattern is interpreted as a regular expression")

ROOT = Path(__file__).parent
THEME = os.environ.get("CHART_THEME", "")
DARK = THEME in ("dark", "game")
GAME = THEME == "game"
CHARTS = ROOT / "charts" / THEME
CHARTS.mkdir(exist_ok=True)

NEG, POS, NEU = "#e34948", "#257de0", "#9aa0a6"
if DARK:
    NEG, POS, NEU = "#ff3ea5", "#a855f7", "#8b8199"
if GAME:
    NEG, POS, NEU = "#ffb020", "#8b5cf6", "#7d74a8"
INK, INK2, GRID = ("#fff8e7", "#b9b0e0", "#3a2a7a") if GAME else ("#f7f3ff", "#a89bbf", "#2a1d40") if DARK else ("#191919", "#666666", "#e6e6e6")
plt.rcParams.update({
    "font.family": "Geist" if DARK else "Inter", "font.size": 11, "axes.edgecolor": GRID,
    "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK2,
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.8,
    "axes.titleweight": "semibold", "axes.titlesize": 13, "axes.titlecolor": INK,
    "figure.dpi": 150, "savefig.bbox": "tight", "legend.frameon": False,
    "savefig.transparent": DARK, "legend.labelcolor": INK if DARK else "black", "text.color": INK,
})

# Each theme is a set of phrases; I checked random samples of every theme by hand.
THEMES = {
    "Ads don't match the game": r"(not|nothing|isn'?t|wasn'?t)\s+(at all\s+)?(like|what)\b.{0,25}\b(ads?|adds|advert\w*)|fake\s+(ad|ads|add|adds)\b|false\s+advert|misleading|advertis\w*|\b(ads?|adds)\s+(show|shows|showed|shown)|clickbait|bait",
    "Clone of Candy Crush / Royal Match": r"candy\s*crush|royal\s*match|\bcopy\b|knock\s*-?off|rip\s*-?off|same\s+as\s+(every|other|another)|(another|typical|regular|normal|generic|same old)\s+match\s*-?\s*3",
    "Too difficult": r"\bhard\b(?!\s+no)|harder|impossible|difficult|too tough|can'?t\s+(pass|beat|get past|win)|stuck\s+on\s+(level|a level|this level)|rigged|unbeatable",
    "Pay to progress / prices": r"\bpay\b|paying|money|\bcoins?\b|expensive|\bprice|purchase|\bbuy\b|\bspend|cash\s*grab|money\s*grab|greedy",
    "Bugs, crashes, loading": r"crash|freez|\bbugs?\b|buggy|glitch|won'?t\s+(load|open|start)|not\s+(loading|opening)|loading|kick(s|ed)?\s+(me\s+)?out|black screen|\blag",
    "Lives & waiting": r"\blives\b|\bwait(ing)?\b|\btimer\b|run out of",
    "Events, teams, mini games": r"\bevents?\b|\bteams?\b|\brace\b|tournament|contest|mini\s*-?\s*games?|leaderboard|villain pass",
    "No in-game ads (praise)": r"\bno\s+(ads|adds|advert\w*)\b|ad\s*-?\s*free|without\s+(ads|adds)|no annoying ads|(few|not many|minimal)\s+(ads|adds)",
    "Fun, relaxing, addictive": r"\bfun\b|\blove\b|addict|relax|enjoy|graphics?|cute|awesome",
}


def load() -> pd.DataFrame:
    df = pd.read_csv(ROOT / "data" / "reviews.csv", parse_dates=["date"])
    df = df[df.store == "google_play"].copy()
    df["text_l"] = df.text.str.lower()
    df["month"] = df.date.dt.to_period("M").dt.to_timestamp()
    df["group"] = np.select([df.rating <= 2, df.rating >= 4], ["negative", "positive"], "neutral")
    for name, pattern in THEMES.items():
        df[name] = df.text_l.str.contains(pattern, regex=True)
    # Players who mention how far they got ("level 1200", "2845 levels")
    lv = df.text_l.str.extract(r"level\s*#?\s*(\d{2,5})|(\d{2,5})\s*levels")
    df["level_mentioned"] = pd.to_numeric(lv[0].fillna(lv[1]), errors="coerce")
    return df


def theme_table(df: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for t in THEMES:
        m = df[t]
        rows.append({
            "theme": t, "reviews": int(m.sum()),
            "share_of_negative": df.loc[df.group == "negative", t].mean(),
            "share_of_positive": df.loc[df.group == "positive", t].mean(),
            "avg_rating_when_mentioned": df.loc[m, "rating"].mean(),
            "helpful_votes": int(df.loc[m, "thumbs_up"].sum()),
        })
    return pd.DataFrame(rows).sort_values("share_of_negative", ascending=False)


def stage_table(df: pd.DataFrame) -> pd.DataFrame:
    d = df.dropna(subset=["level_mentioned"]).copy()
    d = d[d.level_mentioned <= 20000]
    d["stage"] = pd.cut(d.level_mentioned, [0, 99, 999, 20000],
                        labels=["Early (<100)", "Mid (100–999)", "Veteran (1000+)"])
    neg = d[d.group == "negative"]
    out = neg.groupby("stage", observed=True)[list(THEMES)[:6]].mean()
    out["negative_reviews"] = neg.groupby("stage", observed=True).size()
    out["avg_rating_all"] = d.groupby("stage", observed=True).rating.mean()
    return out


# ---------- charts ----------
def chart_themes(tt: pd.DataFrame) -> None:
    t = tt[tt.theme.isin(list(THEMES)[:7])].iloc[::-1]
    fig, ax = plt.subplots(figsize=(8.5, 4.6))
    y = np.arange(len(t))
    ax.barh(y + 0.2, t.share_of_negative * 100, 0.38, color=NEG, label="1–2 star reviews")
    ax.barh(y - 0.2, t.share_of_positive * 100, 0.38, color=POS, label="4–5 star reviews")
    for yi, v in zip(y, t.share_of_negative * 100):
        ax.text(v + 0.6, yi + 0.2, f"{v:.0f}%", va="center", fontsize=9.5, color=INK)
    ax.set_yticks(y, t.theme)
    ax.set_xlabel("Share of reviews mentioning the theme (%)")
    ax.set_title("Why players give 1–2 stars")
    ax.grid(axis="y", visible=False)
    ax.legend(loc="lower right")
    fig.savefig(CHARTS / "themes.png")
    plt.close(fig)


def chart_trend(df: pd.DataFrame) -> None:
    g = df.groupby("month")
    m = g.agg(n=("rating", "size"), avg=("rating", "mean"))
    m["ads"] = g["Ads don't match the game"].mean() * 100
    m["pay"] = g["Pay to progress / prices"].mean() * 100
    m = m[m.n >= 100]
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(8.5, 6), sharex=True, gridspec_kw={"height_ratios": [1, 1.1]})
    ax1.plot(m.index, m.avg, color=INK, linewidth=2, marker="o", markersize=5)
    for x, v in zip(m.index, m.avg):
        ax1.text(x, v + 0.12, f"{v:.1f}", ha="center", fontsize=9, color=INK2)
    ax1.set_ylim(2.8, 4.5)
    ax1.set_ylabel("Average rating")
    ax1.set_title("When the misleading-ad complaints stopped, the rating went up")
    ax2.plot(m.index, m.ads, color=("#ff7a1a" if GAME else "#ff8a3d") if DARK else "#f47230", linewidth=2, marker="o", markersize=5, label="Ads don't match the game")
    ax2.plot(m.index, m.pay, color=NEG, linewidth=2, marker="o", markersize=5, label="Pay to progress / prices")
    ax2.set_ylabel("Share of all reviews (%)")
    ax2.legend(loc="upper right")
    fig.autofmt_xdate()
    fig.savefig(CHARTS / "rating_trend.png")
    plt.close(fig)


def chart_stage(st: pd.DataFrame) -> None:
    cols = ["Ads don't match the game", "Too difficult", "Pay to progress / prices", "Bugs, crashes, loading"]
    colors = ["#ff7a1a", "#8b5cf6", "#ffb020", "#7d74a8"] if GAME else ["#ff8a3d", "#a855f7", "#ff3ea5", "#8b8199"] if DARK else ["#f47230", "#7b5be0", "#e34948", "#9aa0a6"]
    fig, ax = plt.subplots(figsize=(8.5, 3.8))
    x = np.arange(len(st))
    w = 0.2
    for i, (c, col) in enumerate(zip(cols, colors)):
        ax.bar(x + (i - 1.5) * (w + 0.01), st[c] * 100, w, color=col, label=c)
    ax.set_xticks(x, [f"{s}\n{n} negative reviews" for s, n in zip(st.index, st.negative_reviews)])
    ax.set_ylabel("Share of 1–2 star reviews (%)")
    ax.set_title("Complaints change as players progress")
    ax.grid(axis="x", visible=False)
    ax.legend(ncol=2, loc="upper center", bbox_to_anchor=(0.5, -0.28))
    fig.savefig(CHARTS / "by_stage.png")
    plt.close(fig)


def main() -> None:
    df = load()
    vader = SentimentIntensityAnalyzer()
    df["vader"] = df.text.map(lambda s: vader.polarity_scores(str(s))["compound"])
    rho, _ = stats.spearmanr(df.vader, df.rating)

    tt = theme_table(df)
    st = stage_table(df)
    versions = (df.groupby("app_version").agg(n=("rating", "size"), avg=("rating", "mean"))
                  .query("n >= 100").sort_values("avg"))

    results = {
        "reviews": len(df),
        "period": [str(df.date.min().date()), str(df.date.max().date())],
        "avg_rating": df.rating.mean(),
        "rating_shares": df.rating.value_counts(normalize=True).sort_index().to_dict(),
        "vader_rating_spearman": rho,
        "themes": tt.to_dict(orient="records"),
        "by_stage": st.reset_index().to_dict(orient="records"),
        "lowest_rated_versions": versions.head(3).reset_index().to_dict(orient="records"),
        "highest_rated_versions": versions.tail(3).reset_index().to_dict(orient="records"),
        "monthly": df.groupby("month").agg(reviews=("rating", "size"), avg_rating=("rating", "mean"),
                                         ads_mismatch=("Ads don't match the game", "mean"),
                                         pay_to_progress=("Pay to progress / prices", "mean")).reset_index().astype({"month": str}).to_dict(orient="records"),
    }
    chart_themes(tt)
    chart_trend(df)
    chart_stage(st)
    (ROOT / "results.json").write_text(json.dumps(results, indent=2, default=str))
    pd.set_option("display.width", 200)
    print(tt.round(3).to_string(index=False))
    print(st.round(3).to_string())
    print(versions.round(2).to_string())
    print("VADER vs rating Spearman:", round(rho, 3))


if __name__ == "__main__":
    main()
