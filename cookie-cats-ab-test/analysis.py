"""
Cookie Cats A/B test: does moving the first gate from level 30 to level 40
change player retention and engagement?

Run:  python analysis.py
Needs data/cookie_cats.csv (see README) and writes charts/ + results.json.
"""
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path(__file__).parent
CHARTS = ROOT / "charts"
CHARTS.mkdir(exist_ok=True)
RNG = np.random.default_rng(42)
N_BOOT = 10_000

# ---------- chart style ----------
C30, C40 = "#257de0", "#f47230"          # gate_30 = blue, gate_40 = orange
INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"
plt.rcParams.update({
    "font.family": "Inter", "font.size": 11, "axes.edgecolor": GRID,
    "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK2,
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.8,
    "axes.titleweight": "semibold", "axes.titlesize": 13, "axes.titlecolor": INK,
    "figure.dpi": 150, "savefig.bbox": "tight", "legend.frameon": False,
})


def load() -> pd.DataFrame:
    df = pd.read_csv(ROOT / "data" / "cookie_cats.csv")
    assert df["userid"].is_unique, "duplicate players"
    assert df.isna().sum().sum() == 0, "missing values"
    return df


def srm_check(df: pd.DataFrame) -> dict:
    """Sample ratio mismatch: were players really split 50/50?"""
    counts = df["version"].value_counts()
    chi2, p = stats.chisquare(counts.values)
    return {"gate_30": int(counts["gate_30"]), "gate_40": int(counts["gate_40"]), "chi2": chi2, "p_value": p}


def proportion_test(df: pd.DataFrame, col: str) -> dict:
    a = df.loc[df.version == "gate_30", col]
    b = df.loc[df.version == "gate_40", col]
    p1, p2, n1, n2 = a.mean(), b.mean(), len(a), len(b)
    pooled = (a.sum() + b.sum()) / (n1 + n2)
    z = (p1 - p2) / np.sqrt(pooled * (1 - pooled) * (1 / n1 + 1 / n2))
    p_val = 2 * stats.norm.sf(abs(z))
    se = np.sqrt(p1 * (1 - p1) / n1 + p2 * (1 - p2) / n2)
    diff = p1 - p2
    return {"gate_30": p1, "gate_40": p2, "diff_pp": diff * 100,
            "ci95_pp": [(diff - 1.96 * se) * 100, (diff + 1.96 * se) * 100],
            "relative_change_pct": (p2 / p1 - 1) * 100, "z": z, "p_value": p_val}


def bootstrap_diff(df: pd.DataFrame, col: str) -> np.ndarray:
    a = df.loc[df.version == "gate_30", col].to_numpy(dtype=float)
    b = df.loc[df.version == "gate_40", col].to_numpy(dtype=float)
    # resampling means of Bernoulli variables = binomial draws
    ma = RNG.binomial(len(a), a.mean(), N_BOOT) / len(a)
    mb = RNG.binomial(len(b), b.mean(), N_BOOT) / len(b)
    return (ma - mb) * 100


def bayesian(df: pd.DataFrame, col: str) -> dict:
    """Beta(1,1) prior -> posterior for each group; P(gate_30 retains better)."""
    out = {}
    draws = {}
    for g in ["gate_30", "gate_40"]:
        x = df.loc[df.version == g, col]
        draws[g] = RNG.beta(1 + x.sum(), 1 + len(x) - x.sum(), 200_000)
    out["p_gate30_better"] = float((draws["gate_30"] > draws["gate_40"]).mean())
    out["expected_loss_if_gate40_pp"] = float(np.maximum(draws["gate_30"] - draws["gate_40"], 0).mean() * 100)
    return out


def engagement(df: pd.DataFrame) -> dict:
    a = df.loc[df.version == "gate_30", "sum_gamerounds"]
    b = df.loc[df.version == "gate_40", "sum_gamerounds"]
    u = stats.mannwhitneyu(a, b, alternative="two-sided")
    return {"median_gate_30": float(a.median()), "median_gate_40": float(b.median()),
            "mean_gate_30": float(a.mean()), "mean_gate_40": float(b.mean()),
            "mann_whitney_p": float(u.pvalue)}


def mde(df: pd.DataFrame, col: str, power: float = 0.8, alpha: float = 0.05) -> float:
    """Smallest absolute difference (pp) this sample could reliably detect."""
    n = df["version"].value_counts().min()
    p = df[col].mean()
    z = stats.norm.ppf(1 - alpha / 2) + stats.norm.ppf(power)
    return float(z * np.sqrt(2 * p * (1 - p) / n) * 100)


def diff_with_ci(d: pd.DataFrame, col: str) -> dict:
    a = d.loc[d.version == "gate_30", col].astype(float)
    b = d.loc[d.version == "gate_40", col].astype(float)
    diff = a.mean() - b.mean()
    se = np.sqrt(a.var() / len(a) + b.var() / len(b))
    return {"gate_30": a.mean(), "gate_40": b.mean(), "n_30": len(a), "n_40": len(b),
            "diff_pp": diff * 100, "ci95_pp": [(diff - 1.96 * se) * 100, (diff + 1.96 * se) * 100],
            "p_value": float(2 * stats.norm.sf(abs(diff / se))), "se": se}


def pre_gate_balance(df: pd.DataFrame) -> dict:
    """The gate cannot change anything before a player reaches ~30 rounds,
    so the share of players reaching 5 / 10 / 20 rounds should match across groups."""
    out = {}
    for k in [5, 10, 20, 29]:
        d = df.assign(reached=df.sum_gamerounds >= k)
        out[f"reached_{k}_rounds"] = diff_with_ci(d, "reached")
    return out


def placebo_check(df: pd.DataFrame) -> dict:
    """Players with < 30 rounds never saw any gate (rounds >= levels), so their
    retention gap is a placebo: it should be ~0 if the split was clean."""
    never = df[df.sum_gamerounds < 30]
    reached = df[df.sum_gamerounds >= 30]
    out = {"never_reached_gate": {c: diff_with_ci(never, c) for c in ["retention_1", "retention_7"]},
           "reached_gate": {c: diff_with_ci(reached, c) for c in ["retention_1", "retention_7"]}}
    return out


def survival(df: pd.DataFrame, max_round: int = 100) -> pd.DataFrame:
    """Share of players who played at least k rounds, per group."""
    ks = np.arange(0, max_round + 1)
    rows = {}
    for g in ["gate_30", "gate_40"]:
        r = np.sort(df.loc[df.version == g, "sum_gamerounds"].to_numpy())
        rows[g] = 1 - np.searchsorted(r, ks, side="left") / len(r)
    return pd.DataFrame(rows, index=ks)


# ---------- charts ----------
def chart_retention(r1: dict, r7: dict) -> None:
    fig, ax = plt.subplots(figsize=(7, 4))
    labels = ["Day-1 retention", "Day-7 retention"]
    x = np.arange(2)
    w = 0.36
    v30 = [r1["gate_30"] * 100, r7["gate_30"] * 100]
    v40 = [r1["gate_40"] * 100, r7["gate_40"] * 100]
    b1 = ax.bar(x - w / 2 - 0.01, v30, w, color=C30, label="Gate at level 30 (control)")
    b2 = ax.bar(x + w / 2 + 0.01, v40, w, color=C40, label="Gate at level 40 (test)")
    for bars in (b1, b2):
        for bar in bars:
            ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.6, f"{bar.get_height():.1f}%",
                    ha="center", va="bottom", color=INK, fontsize=10)
    ax.set_xticks(x, labels)
    ax.set_ylabel("Players who came back (%)")
    ax.set_ylim(0, 52)
    ax.grid(axis="x", visible=False)
    ax.set_title("Moving the gate to level 40 lowered retention")
    ax.legend(loc="upper right")
    fig.savefig(CHARTS / "retention.png")
    plt.close(fig)


def chart_bootstrap(d1: np.ndarray, d7: np.ndarray) -> None:
    fig, axes = plt.subplots(1, 2, figsize=(9, 3.6), sharey=True)
    for ax, d, title in [(axes[0], d1, "Day-1 retention"), (axes[1], d7, "Day-7 retention")]:
        ax.hist(d, bins=60, color=C30, edgecolor="white", linewidth=0.4)
        lo, hi = np.percentile(d, [2.5, 97.5])
        ax.axvline(0, color=INK2, linewidth=1.2, linestyle="--")
        ax.axvspan(lo, hi, color=C30, alpha=0.08)
        ax.set_title(f"{title}\n95% interval: {lo:+.2f} to {hi:+.2f} pp", fontsize=11)
        ax.set_xlabel("Gate 30 minus gate 40 (percentage points)")
        ax.grid(axis="y", visible=False)
    axes[0].set_ylabel("Bootstrap samples")
    fig.suptitle("Bootstrap: how sure are we that gate 30 retains better?", fontweight="semibold", color=INK, y=1.12)
    fig.savefig(CHARTS / "bootstrap.png")
    plt.close(fig)


def chart_survival(surv: pd.DataFrame) -> None:
    fig, axes = plt.subplots(2, 1, figsize=(8, 6.2), sharex=True, gridspec_kw={"height_ratios": [2, 1.3]})
    ax = axes[0]
    ax.plot(surv.index, surv["gate_30"] * 100, color=C30, linewidth=2, label="Gate at level 30")
    ax.plot(surv.index, surv["gate_40"] * 100, color=C40, linewidth=2, label="Gate at level 40")
    ax.set_ylabel("Players still playing (%)")
    ax.set_title("Where do players drop off? Share who played at least N rounds")
    ax.legend(loc="upper right")
    diff = (surv["gate_30"] - surv["gate_40"]) * 100
    ax2 = axes[1]
    ax2.axhline(0, color=INK2, linewidth=1)
    ax2.plot(diff.index, diff, color=INK, linewidth=2)
    for k, c in [(30, C30), (40, C40)]:
        for a in axes:
            a.axvline(k, color=c, linewidth=1, linestyle=":")
    ax2.set_ylabel("Gate 30 minus\ngate 40 (pp)")
    ax2.set_xlabel("Game rounds played in the first 14 days")
    fig.savefig(CHARTS / "dropoff.png")
    plt.close(fig)


def chart_forest(overall: dict, strat: dict) -> None:
    rows = [
        ("All players (standard analysis)", overall["diff_pp"], overall["ci95_pp"]),
        ("Never reached the gate (<30 rounds)\nplacebo: should be ~0", strat["never_reached_gate"]["retention_7"]["diff_pp"],
         strat["never_reached_gate"]["retention_7"]["ci95_pp"]),
        ("Reached the gate (30+ rounds)", strat["reached_gate"]["retention_7"]["diff_pp"],
         strat["reached_gate"]["retention_7"]["ci95_pp"]),
    ]
    fig, ax = plt.subplots(figsize=(8, 3.0))
    y = np.arange(len(rows))[::-1]
    for yi, (label, d, (lo, hi)) in zip(y, rows):
        color = C40 if "placebo" in label else C30
        ax.plot([lo, hi], [yi, yi], color=color, linewidth=2, solid_capstyle="round")
        ax.plot(d, yi, "o", color=color, markersize=8, markeredgecolor="white", markeredgewidth=2)
        ax.text(hi + 0.08, yi, f"{d:+.2f} pp", va="center", color=INK, fontsize=10)
    ax.axvline(0, color=INK2, linewidth=1, linestyle="--")
    ax.set_yticks(y, [r[0] for r in rows])
    ax.set_xlabel("Day-7 retention: gate 30 minus gate 40 (percentage points, 95% CI)")
    ax.set_title("Part of the gap exists among players the gate never touched")
    ax.grid(axis="y", visible=False)
    ax.set_xlim(-0.6, 2.3)
    fig.savefig(CHARTS / "placebo.png")
    plt.close(fig)


def main() -> None:
    df = load()
    raw_n = len(df)
    outlier = df.loc[df.sum_gamerounds.idxmax()]
    df = df[df.sum_gamerounds < 10_000].copy()  # one player with ~50k rounds in 14 days is a data error

    results = {
        "players": raw_n,
        "removed_outlier_rounds": int(outlier.sum_gamerounds),
        "players_after_cleaning": len(df),
        "srm": srm_check(df),
        "retention_1": proportion_test(df, "retention_1"),
        "retention_7": proportion_test(df, "retention_7"),
        "bayes_retention_1": bayesian(df, "retention_1"),
        "bayes_retention_7": bayesian(df, "retention_7"),
        "engagement": engagement(df),
        "mde_pp": {"retention_1": mde(df, "retention_1"), "retention_7": mde(df, "retention_7")},
    }
    boot1, boot7 = bootstrap_diff(df, "retention_1"), bootstrap_diff(df, "retention_7")
    results["bootstrap"] = {
        "retention_1_ci95_pp": list(np.percentile(boot1, [2.5, 97.5])),
        "retention_7_ci95_pp": list(np.percentile(boot7, [2.5, 97.5])),
        "p_gate30_better_retention_1": float((boot1 > 0).mean()),
        "p_gate30_better_retention_7": float((boot7 > 0).mean()),
    }
    surv = survival(df)
    results["dropoff"] = {
        "reached_30_rounds": {g: float(surv.loc[30, g]) for g in surv},
        "reached_40_rounds": {g: float(surv.loc[40, g]) for g in surv},
        "reached_60_rounds": {g: float(surv.loc[60, g]) for g in surv},
        "reached_100_rounds": {g: float(surv.loc[100, g]) for g in surv},
    }
    results["share_below_30_rounds"] = float((df.sum_gamerounds < 30).mean())
    results["pre_gate_balance"] = pre_gate_balance(df)
    results["placebo_check"] = placebo_check(df)

    chart_retention(results["retention_1"], results["retention_7"])
    chart_forest(results["retention_7"], results["placebo_check"])
    chart_bootstrap(boot1, boot7)
    chart_survival(surv)

    (ROOT / "results.json").write_text(json.dumps(results, indent=2, default=float))
    print(json.dumps(results, indent=2, default=float))


if __name__ == "__main__":
    main()
