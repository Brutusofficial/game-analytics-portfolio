# Cookie Cats A/B Test: Was the Split Clean?

**Question:** In the mobile puzzle game *Cookie Cats*, players hit a "gate" that makes them wait (or pay) before continuing. The studio tested moving the first gate from **level 30 to level 40**. Did it change how many players come back?

Most analyses of this dataset stop at "gate 30 wins, p = 0.002". I ran the standard tests, and then checked whether the experiment itself could be trusted. It turns out the two groups were **not split cleanly**, and part of the famous retention gap exists among players who never reached any gate.

## TL;DR

| | Gate at 30 (control) | Gate at 40 (test) | Difference | Verdict |
| --- | --- | --- | --- | --- |
| Day-1 retention | 44.82% | 44.23% | −0.59 pp | Not significant (p = 0.074) |
| Day-7 retention | 19.02% | 18.20% | −0.82 pp (−4.3% relative) | Significant (p = 0.002) |
| Median rounds in 14 days | 17 | 16 | −1 | Borderline (p = 0.051) |
| Players in group | 44,699 | 45,489 | +790 | **Sample ratio mismatch (p = 0.009)** |

**Recommendation:** keep the gate at level 30, because every signal points the same way and nothing suggests level 40 is better. But read the "4.3% drop in day-7 retention" with caution until the allocation imbalance is investigated: an SRM shows that something went wrong, not in which direction or by how much the estimate is biased. Before using this number in a business case, find out why the split was uneven and re-run the test with a validated assignment, measuring revenue as well as retention.

## 1. Standard analysis

![Retention by group](charts/retention.png)

- **Day-7 retention** is 0.82 pp lower with the gate at 40. A two-proportion z-test gives p = 0.0016, the bootstrap 95% interval for the gap is +0.31 to +1.33 pp, and a Bayesian Beta-Binomial model puts the probability that gate 30 retains better at **99.9%**.
- **Day-1 retention** is 0.59 pp lower, but the interval crosses zero (p = 0.074).
- The test was big enough: with ~45k players per group it could detect a 0.73 pp change in day-7 retention with 80% power.

![Bootstrap distributions](charts/bootstrap.png)

## 2. Was the split clean?

**Sample ratio mismatch.** Assuming the intended split was 50/50 (the original design is not documented, so this is my assumption), but the test group has 790 more players than the control group. A chi-square test says a gap this large happens by chance less than 1% of the time (p = 0.009). In practice an SRM usually means something went wrong in assignment or logging, and it makes every result above less trustworthy.

**The groups differ before the gate can matter.** A gate at level 30 cannot affect anything a player does in their first 20 rounds, yet:

| Share of players who reached… | Gate 30 | Gate 40 | p-value |
| --- | --- | --- | --- |
| 5 rounds | 76.25% | 75.57% | 0.017 |
| 20 rounds | 46.39% | 45.47% | 0.006 |
| 29 rounds | 37.94% | 37.20% | 0.023 |

The control group was slightly more engaged from the start.

![Drop-off curve](charts/dropoff.png)

The drop-off curve shows it clearly: the gap opens in the first few rounds, long before any gate. Between rounds 30 and 40 it closes as gate-30 players hit their gate, and after round 40 the gate-40 group actually plays more rounds.

## 3. Placebo check

63% of players played fewer than 30 rounds, so they never reached either gate (you need at least 30 rounds to clear 30 levels). For them, the two versions of the game were identical, so their retention gap **should be zero**.

![Placebo check](charts/placebo.png)

| Day-7 retention | Gate 30 | Gate 40 | Difference (95% CI) | p-value |
| --- | --- | --- | --- | --- |
| Never reached the gate (<30 rounds) | 4.26% | 3.93% | +0.33 pp (0.00 to +0.65) | 0.049 |
| Reached the gate (30+ rounds) | 43.87% | 43.00% | +0.87 pp (−0.20 to +1.94) | 0.11 |

Players the gate could not have touched still show a gap, which points to imbalance between the groups rather than the gate. Among players who actually reached the gate, gate 30 still looks better, but the interval now includes zero.

## What I would tell the product team

1. **Don't move the gate to 40.** The direction is consistent across every view of the data, and there is no sign that 40 helps.
2. **Don't quote "−4.3% day-7 retention" as the effect of the gate.** Part of it comes from an uneven split.
3. **Fix the experiment pipeline first.** Investigate the SRM (assignment logic, app versions, logging), and add an automatic SRM check to every test.
4. **Re-run with the full picture.** The gate is also a monetization point, so the decision should weigh retention against purchases and ad views, which this dataset does not include.

## Methods

- Data cleaning: one player with 49,854 rounds in 14 days was removed as a logging error (90,188 players remain).
- Tests: chi-square SRM test, two-proportion z-tests, bootstrap (10,000 resamples), Bayesian Beta(1,1)–Binomial model, Mann-Whitney U for rounds played, minimum detectable effect at α = 0.05 and 80% power.
- Limitations: "rounds played" is not the same as "levels reached", since players can fail levels. The 30-round cut-off is therefore a safe lower bound for reaching the gate, not an exact one.

## Run it yourself

```bash
pip install -r requirements.txt
# download cookie_cats.csv from Kaggle ("Mobile Games A/B Testing - Cookie Cats") into data/
python analysis.py
```

The script prints every number in this README, saves them to `results.json` and redraws the charts.

*Dataset: Cookie Cats A/B test by Tactile Entertainment, published on DataCamp and Kaggle.*

---
**Furkan Emircan Öztuna** · MSc Data Science (FinTech), University of Greenwich · [GitHub](https://github.com/Brutusofficial)
