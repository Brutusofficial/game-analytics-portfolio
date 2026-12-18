# Manor Cafe: When does winning stop feeling like progress?

**[Read the case study](https://brutusofficial.github.io/game-analytics-portfolio/manor-cafe-case-study/)** ([Türkçe](https://brutusofficial.github.io/game-analytics-portfolio/manor-cafe-case-study/tr.html)) · **[Try the Design Studio prototype](https://brutusofficial.github.io/game-analytics-portfolio/manor-cafe-case-study/prototype/)**

An independent product case study of *Manor Cafe* (Gamegos). In this match-3 game every won level gives a star, and stars pay for restoring a café. I wanted to find out where that loop stops working, and for which players.

**What I did**
1. **Collected 324,556 player reviews** from Google Play (7 languages) and the App Store (6 countries), then cleaned them with pandas: spam removal, level numbers pulled from the text, version matching.
2. **Tested AI labelling before trusting it.** I labelled 150 reviews by hand (100 English, 50 Turkish) as the answer key. I compared Claude, whose labels were locked with a SHA-256 hash before I started, with two open models running offline on my MacBook: Qwen 3.5 9B and a 2B model I quantized myself. I improved the prompt on a separate 120-review dev set, so the test set was only used for the final check.
3. **Labelled 7,881 recent reviews** (English and Turkish, 2023 to 2026) with the local 9B model across 17 topics. A review counts as "mentions quitting" if the model or a transparent English/Turkish word rule flags it.
4. **Played the game myself** and logged 19 levels: tries, moves left, stars, and every offer with screenshots.
5. **Proposed one feature, built a clickable prototype and designed an A/B test** with a primary metric, guardrails, sample size and a ship / iterate / stop rule.

**Main findings**
- Players almost never complain about decoration, story or graphics (average 4.6–4.75★).
- The complaint changes with level. Up to level 1,000, about 35% of reviews complain about difficulty. Past level 3,000, 34% complain about missing content (95% CI 24–47%) and 19% about stars.
- Reviews that complain about missing content are 4.6× as likely to mention quitting.
- In my own play, three paid offers appeared between levels 9 and 15. On two of them the close button was faint and did not respond to taps (one device, to be confirmed with a recording).

**Proposal: Design Studio.** Players who have finished every task get a weekly brief to redesign a room they already restored, and they pay for each change with stars. Test: caught-up players, 50/50 by user, D30 retention as the main metric, revenue per player as a guardrail (no more than −2%), intent-to-treat analysis.

**Labelling results** (150-review test set, my labels as the answer key)

| Labeller | Topic F1 | EN / TR | Quitting κ | Time per review |
|---|---|---|---|---|
| Claude | 0.90 | 0.89 / 0.92 | 0.93 | – |
| Qwen 3.5 9B, first prompt | 0.82 | 0.84 / 0.78 | 0.18 | 1.8 s |
| Qwen 3.5 9B, improved prompt (used) | 0.83 | 0.86 / 0.76 | 0.61 | 1.2 s |
| Qwen 3.5 2B, my Q4_K_M build | 0.58 | 0.63 / 0.49 | 0.21 | 0.9 s |
| English/Turkish word rule (quitting only) | – | – | 0.62 | instant |

## Files

| Path | What it is |
|---|---|
| `index.html`, `tr.html` | The case study page in English and Turkish |
| `prototype/` | Clickable Design Studio prototype, English and Turkish (the room art is my own drawing) |
| `fonts/` | Self-hosted Baloo 2 and Nunito with Turkish characters (SIL Open Font License) |
| `DECISIONS.md` | Decision log: every method choice and the reason for it |
| `FEATURE_SPEC.md` | Problem → evidence, prioritisation, feature spec and experiment design |
| `analysis/clean.py`, `analysis/eda.py` | Cleaning and first look at the 324,556 reviews |
| `analysis/label_with_ollama.py` | Labels reviews with a local model through Ollama (structured JSON output) |
| `analysis/taxonomy_v2.json` | The 17 topics and the quitting scale |
| `analysis/churn_rule.py` | English/Turkish word rule for "mentions quitting" |
| `analysis/score_eval.py` | Scores each labeller against my labels (F1, Cohen's κ) |
| `analysis/analyze_labels.py` | Topic shares, trend by year, level groups, quitting lift |
| `results/` | All tables behind the charts |

The scripts use the original project folder layout (`data/`, `llm_eval/`). Raw review texts and my labelled review sets are not published.

**Tools:** Python, pandas, scikit-learn, google-play-scraper, Ollama, Qwen 3.5, llama.cpp, HTML/SVG.

*Independent project. Not affiliated with or endorsed by Gamegos. I had no access to internal data. Screenshots come from my own play-through and are used for analysis.*
