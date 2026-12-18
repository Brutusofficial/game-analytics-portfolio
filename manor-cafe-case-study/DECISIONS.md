# Manor Cafe case study – decision log

## D1 · Labelling at scale: local Qwen 3.5 9B (option A) instead of a paid frontier-model API (option B)  — 18 Dec 2026
Context: 324,556 reviews; human labelling of all is impossible. We compared three labellers on a 150-review test set with Emir's labels as the answer key (Claude's labels were locked with a SHA-256 hash before the human labels existed).

| Labeller | Topic micro-F1 | EN / TR | Churn κ | Speed |
|---|---|---|---|---|
| Claude (frontier) | 0.90 | 0.89 / 0.92 | 0.93 | – |
| Qwen 3.5 9B (local) | 0.82 | 0.84 / 0.78 | 0.19 | 1.8 s/review |
| Qwen 3.5 2B Q4_K_M (own quantization) | 0.58 | 0.63 / 0.49 | 0.21 | 0.9 s/review |

Why A:
1. **Good enough for the question.** 9B reaches 0.82 F1 (κ 0.79) – close to human-level on the frequent topics (T09 0.92, T06 0.91, T13 0.86). The portfolio claims are about topic shares, not single reviews.
2. **Cost and reproducibility.** Runs free and offline on a 16 GB MacBook; anyone can re-run it. No API key, no usage cost, no data sent to a third party.
3. **It can be improved and the improvement can be measured.** Prompt v2 (clearer rules + 8 worked examples) is tuned on a separate 120-review dev set; the 150-review test set is only used once at the end, so the gain is not overfitted.
4. **Known weaknesses are handled separately, not ignored.** Qwen fails at churn intent (κ 0.19: it treats any complaint as quitting), so churn is detected with a transparent EN/TR rule instead (test κ 0.62 vs 0.19). Turkish is weaker for Qwen (0.78 vs 0.84), so Turkish results are reported with that caveat.
5. **Claude stays as the upper-bound reference**, showing what a frontier model would add (+0.08 F1, much better churn and star-economy detection).
Why not 2B: twice as fast but F1 0.58 and 0.49 in Turkish – the speed gain does not justify the accuracy loss. Useful finding for the local-LLM project: quantized small models are fast but not reliable for multi-label classification, especially outside English.

## D2 · Churn intent by rule, not by LLM — 18 Dec 2026
Rule tuned only on the dev set (dev κ rose to 1.0 = overfitting warning), then evaluated once on test: κ 0.62 (3-class) / 0.69 (any churn). An honest, explainable baseline; misses implicit quitting.

## D3 · Dev/test split for all prompt and rule tuning — 18 Dec 2026
Dev = the first 120 reviews read in the project (Claude labels, Emir's labels where available). Test = the 150-review set labelled blind by Emir. Few-shot examples come only from dev and are excluded when scoring dev.

## F1 · Future improvement (not done yet): Turkish-specific models from TÜBİTAK's BİLGE family — proposed by Emir, 18 Dec 2026
Why: Qwen 3.5 9B drops from 0.84 F1 (EN) to 0.78 (TR); 2B drops to 0.49 in Turkish. BİLGE (released 11 Dec 2026, TÜBİTAK BİLGEM) is trained Turkish-first on ~1 trillion Turkish words.
How it would fit (to test on the same 50-review Turkish gold set, so results stay comparable):
- Bilge-embedding-1B as the text encoder for the fast classifier on Turkish reviews (fits a 16 GB Mac; matches our "LLM labels → small classifier" design).
- Bilge-gemma3-27B-it as the Turkish labeller on a larger machine (27B is too big to run comfortably on 16 GB).
- Bilge-9B-base and 1B-base are base models, not instruction-tuned, so they would need fine-tuning or few-shot completion rather than our chat prompt.

## D4 · Prompt v2 adopted — 18 Dec 2026
Dev set (113 scored, few-shot items excluded): topic F1 0.753 → 0.756 (flat), churn κ 0.30 → 0.80.
Test set (used once): topic F1 0.818 → 0.826 (EN 0.836 → 0.858, TR 0.779 → 0.758), precision 0.815 → 0.847, churn κ (3-class) 0.19 → 0.61, speed 1.83 → 1.24 s/review.
Reading: clearer rules mainly fixed the churn over-flagging and made the model more precise; topic recall did not improve and Turkish slightly worsened (all 8 few-shot examples' rules are English-centric; 2 of 8 examples are Turkish). LLM churn (κ 0.61) and the rule (κ 0.62) now perform alike; both are kept and compared.

## D5 · Scope of LLM labelling — 18 Dec 2026
All usable, non-trivial EN + TR reviews since 1 Jan 2023 (7,881 reviews, ~2.7 h on the MacBook) are labelled directly by Qwen 9B + prompt v2. The current-state analysis uses these labels; the fast classifier is only needed to compare with the 2018–2022 history.

## O1 · Play-test observation: offer close buttons — 18 Dec 2026
Device: iPhone 16 Pro, latest iOS; game version 1.255.10-2217-383 (player ID kept private, not for publication).
Offers in the first 20 levels: L9 Lakeside Special ₺59.99 ("90% off", 24 h), L12 Happy Deal ₺199.99 ("60% off"), L15 Snowy Pass ₺299.99 ("50% off", 3 days).
Screenshots show an X on all three, but on the two "special deal" pop-ups it is small, pale blue on a blue frame and sits on the frame corner; the Snowy Pass X is a large red button. During play Emir could not close L9/L12 without entering the payment sheet (L12 needed an app restart). Reported finding: "close button hard to see / did not respond", not "no close button". Needs a screen recording to confirm.
Update (Emir, 18 Dec 2026): on L9 and L12 the faint X did not respond to taps either. Finding wording: "On two time-limited offers the close button was hard to see (pale blue on blue, on the frame corner) and did not respond to taps; closing required entering the payment sheet or restarting the app. Observed on one device (iPhone 16 Pro, latest iOS, v1.255.10); a screen recording is pending."
