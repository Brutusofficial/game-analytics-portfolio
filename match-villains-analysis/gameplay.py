"""
My own play log of Match Villains levels 1-50: where does the game get hard,
and what does it show the player at that moment?

Run:  python gameplay.py   (reads data/play_log.xlsx, writes charts/difficulty_curve.png + gameplay_results.json)
The log was filled in by hand while playing, one row per level.
"""
import json
import os
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).parent
THEME = os.environ.get("CHART_THEME", "")
DARK = THEME in ("dark", "game")
GAME = THEME == "game"
CHARTS = ROOT / "charts" / THEME
INK, INK2, GRID = ("#fff8e7", "#b9b0e0", "#3a2a7a") if GAME else ("#f7f3ff", "#a89bbf", "#2a1d40") if DARK else ("#191919", "#666666", "#e6e6e6")
CHARTS.mkdir(parents=True, exist_ok=True)
SHADE = "#2b1a63" if GAME else "#2a1033" if DARK else "#fbe9e7"
BLUE, RED, GREEN, ORANGE, PURPLE = "#257de0", "#e34948", "#1baa6a", "#f47230", "#7b5be0"
if DARK:
    BLUE, RED, GREEN, ORANGE, PURPLE = "#a855f7", "#ff3ea5", "#2dd4bf", "#ff8a3d", "#f7f3ff"
if GAME:
    BLUE, RED, GREEN, ORANGE, PURPLE = "#8b5cf6", "#ffb020", "#5eead4", "#ff7a1a", "#ffffff"
plt.rcParams.update({
    "font.family": "Geist" if DARK else "Inter", "font.size": 11, "axes.edgecolor": GRID,
    "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK2,
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.8,
    "axes.titleweight": "semibold", "axes.titlesize": 13, "axes.titlecolor": INK,
    "figure.dpi": 150, "savefig.bbox": "tight", "legend.frameon": False,
    "savefig.transparent": DARK, "legend.labelcolor": INK if DARK else "black", "text.color": INK,
})


def load() -> pd.DataFrame:
    df = pd.read_excel(ROOT / "data" / "play_log.xlsx", sheet_name="Seviyeler", header=3).iloc[:, :10]
    df.columns = ["level", "difficulty", "start_moves", "attempts", "moves_left",
                  "booster", "extra_moves", "offer", "feature", "note"]
    df = df[df.attempts.notna()].copy()
    df["start_moves"] = pd.to_numeric(df.start_moves, errors="coerce")  # "not sure" -> missing
    df["margin"] = df.moves_left / df.start_moves
    f = df.feature.fillna("").str.lower()
    df["is_heist"] = f.str.contains("heist|bank rob")
    df["is_unlock"] = f.str.contains("unlock|new booster|new item|came|active|thunder|spoiled") & ~df.is_heist
    df["is_offer"] = df.offer.eq("Paket teklifi") | f.str.contains(r"\d+\s*try")
    return df


def summarise(df: pd.DataFrame, split: int) -> dict:
    out = {}
    for name, d in [("levels_1_to_%d" % split, df[df.level <= split]),
                    ("levels_%d_to_%d" % (split + 1, df.level.max()), df[df.level > split])]:
        out[name] = {
            "levels": len(d),
            "first_try_wins": int((d.attempts == 1).sum()),
            "failed_attempts": int((d.attempts - 1).sum()),
            "avg_starting_moves": round(d.start_moves.mean(), 1),
            "avg_moves_left_pct": round(d.margin.mean() * 100, 1),
            "booster_used_pct": round(d.booster.mean() * 100, 1),
            "new_items_or_features": int(d.is_unlock.sum()),
            "heist_story_moments": int(d.is_heist.sum()),
        }
    out["first_failed_level"] = int(df.loc[df.attempts > 1, "level"].min())
    out["first_paid_offer_level"] = int(df.loc[df.is_offer, "level"].min())
    out["hardest_levels"] = df.nlargest(5, "attempts")[["level", "attempts", "difficulty"]].to_dict(orient="records")
    return out


def chart(df: pd.DataFrame, split: int, offer_level: int) -> None:
    fig, (a0, a1, a2) = plt.subplots(3, 1, figsize=(10, 7.2), sharex=True,
                                     gridspec_kw={"height_ratios": [0.55, 1.3, 1.1]})
    for a in (a0, a1, a2):
        a.axvspan(split + 0.5, df.level.max() + 0.7, color=SHADE, zorder=0)
    # 1. what the game shows
    a0.scatter(df.level[df.is_unlock], np.full(df.is_unlock.sum(), 2), color=GREEN, s=36, label="New item / booster / feature")
    a0.scatter(df.level[df.is_heist], np.full(df.is_heist.sum(), 1), color=ORANGE, s=36, marker="s", label="Heist story / reward")
    a0.scatter([offer_level], [0], color=PURPLE, s=70, marker="D", label="First paid offer (799 TRY)")
    a0.set_yticks([0, 1, 2], ["Offer", "Heist", "Unlock"])
    a0.set_ylim(-0.7, 2.7)
    a0.grid(axis="y", visible=False)
    a0.legend(loc="upper center", ncol=3, bbox_to_anchor=(0.5, 1.75), fontsize=9.5)
    a0.set_title("Levels 1–34 teach and reward; from level 35 the game asks for money and gets harder", pad=42)
    # 2. attempts
    colors = [RED if a > 1 else BLUE for a in df.attempts]
    a1.bar(df.level, df.attempts, color=colors, width=0.75)
    a1.set_ylabel("Attempts to win")
    a1.set_yticks(range(0, int(df.attempts.max()) + 2, 2))
    a1.grid(axis="x", visible=False)
    a1.text(17, 3.2, f"{split} levels in a row won on the first try", ha="center", color=INK2, fontsize=10)
    # 3. moves left
    a2.plot(df.level, df.margin * 100, color=INK, linewidth=1.8, marker="o", markersize=3.5)
    a2.set_ylabel("Moves left when won\n(% of starting moves)")
    a2.set_xlabel("Level")
    a2.set_xlim(0.3, df.level.max() + 0.7)
    fig.savefig(CHARTS / "difficulty_curve.png")
    plt.close(fig)


def main() -> None:
    df = load()
    split = int(df.loc[df.attempts > 1, "level"].min()) - 2  # last level of the first-try streak before the offer
    res = summarise(df, split)
    chart(df, split, res["first_paid_offer_level"])
    (ROOT / "gameplay_results.json").write_text(json.dumps(res, indent=2, default=str))
    print(json.dumps(res, indent=2, default=str))


if __name__ == "__main__":
    main()
