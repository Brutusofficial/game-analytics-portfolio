# Manor Cafe — Feature proposal & experiment design

Research question: **When does winning stop feeling like progress?**

## 1. Problem → evidence

| Problem | Review evidence (EN + TR, 2023–2026, 7,881 reviews labelled by Qwen 3.5 9B) | Gameplay evidence (Emir, levels 1–20) |
|---|---|---|
| **Stars lose their meaning for players who have finished the available content** | Players who mention level 3,001+: 34% of reviews complain about missing content (95% CI 24–47%, n = 64) and 19% about the star economy. Among star/content complaints, 20% describe waiting for new tasks ("Tasks say coming soon, but when?", "I have around 1,500 stars accumulated"). Reviews about missing content are 4.6× as likely to mention quitting. | Stars are earned only by winning levels and spent only on story/decor tasks; there is no other use for them. |
| Star cost feels too high in mid-game | 10% of star/content complaints mention cost per item ("now 12–17 stars for each thing, when it was 7–10", "1 star per level"). | 1 star per level in the first 20 levels. |
| Early difficulty and offers | New players (level ≤ 1,000): 35% of reviews complain about difficulty. Monetization complaints have the highest churn-intent lift (9.5×). | First paid offer at level 9; three offers in six levels (₺59.99 → ₺199.99 → ₺299.99, "90% → 60% → 50% off"). On two offers the close button was faint and did not respond to taps. |

All shares are shares of written reviews, not of all players. Players who write their level are a self-selected, more critical group.

## 2. Prioritisation (qualitative — no real DAU/revenue data, so no invented RICE scores)

| | Problem | Proposal | Severity | Effort | Confidence | Why this order |
|---|---|---|---|---|---|---|
| **P1** | Stars are meaningless after content runs out | **Design Studio** (below) | High: veteran players are the most loyal and, by tenure, the likeliest payers | Medium: reuses existing decor variants; no new episodes | Medium–high: strongest signal in veteran reviews, matches own play | Targets the core loop break without waiting for new content production, which reviews say is slow |
| **P2** | Offer pop-ups hard to close | Make the X as visible as the Snowy Pass one; never block closing | Medium: trust, accidental purchases, first-session drop-off | Very low | Medium: one device, screen recording pending | Quick win; can ship as a fix or a small test |
| **P3** | Star cost feels high in mid-game | Bonus star on hard levels | Medium | Low | Low–medium | **Conflicts with P1's problem**: more stars per level means players run out of content faster. Needs P1 in place first, then test separately |
| Backlog | Long-term content | New venue (e.g., buying the rival's shop and opening a burger place) | — | High: new map, art, story | — | Best long-term answer, but it is exactly the content production that is already slow |

## 3. P1 feature: Design Studio

**User story.** *As a player who has finished every available task and keeps earning stars, I want something meaningful to spend them on, so that winning levels still moves me forward while I wait for the next episode.*

**What it is.**
- Unlocks when a player has no open story task ("caught up").
- A weekly themed brief (e.g., "Winter Café", "Garden Brunch") for one finished area.
- The player redesigns that area with existing decor variants. Each change costs stars (1–3), so surplus stars have a use again.
- Completing the brief gives coins/boosters and a collectible badge; past designs are saved in a gallery.
- The "coming soon" task card shows the Studio and, when known, a date for the next episode.

**Why it fits Manor Cafe.** Decorating is the game's strongest promise (decoration, story and graphics are the topics with the fewest negative mentions, average 4.6–4.75★), and the game already lets players change the type and colour of almost every item. The Studio turns that existing system into repeatable content.

**Risks.** Players may see it as filler rather than "real" content; stars could feel devalued if prices are too low; extra coin rewards could reduce coin purchases (watch revenue guardrails); weekly briefs need light live-ops work.

## 4. Experiment design

| Parameter | Design |
|---|---|
| Population | Players who are caught up (no open story task) at test start or become caught up during the test |
| Randomisation | User level, 50/50, assigned when the player first becomes eligible |
| Control | Current experience: "coming soon" card, stars accumulate |
| Treatment | Design Studio unlocked + next-episode date on the card |
| Primary metric | D30 retention of eligible players (active on day 30 after assignment) |
| Secondary | Active days per week, levels played per week, stars spent, share of players finishing a brief |
| Guardrails | Revenue per eligible user and purchase conversion (non-inferiority, −2%), coin purchases, crash rate, support tickets |
| Analysis | Intent-to-treat: everyone assigned, not only players who open the Studio. Check sample ratio mismatch first. |
| Duration | At least 4–5 weeks, so the D30 window closes and the novelty effect fades |
| Sample size | Depends on the real baseline. Example (two-sided α = 0.05, power 0.8): baseline D30 = 50% → 4,353 players per arm to detect +3 pp, 1,562 for +5 pp. Baseline 40% or 60% gives similar numbers. |

**Decision.**
- **Ship** if D30 retention improves significantly and revenue per user stays within −2%.
- **Iterate** if engagement rises but retention does not (e.g., change reward size or brief frequency).
- **Stop** if a guardrail is broken or Studio adoption is very low.

## 5. What this analysis cannot say
No access to real retention, churn or revenue data; review shares are not player shares; level-mention groups are small; Turkish labels are less accurate (Qwen F1 0.76 vs 0.86 in English). The proposal is a hypothesis to test, not a proven fix.
