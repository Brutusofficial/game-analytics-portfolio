# Mobile Game LTV & Payback Calculator

An interactive one-page tool for user acquisition planning. Enter day-1, day-7 and day-30 retention, ARPDAU and CPI; it fits a retention curve and shows:

- **LTV** per install at 90, 180 or 365 days
- **ROAS** at day 7 and day 30
- **Payback day**, where cumulative revenue per install passes the cost of acquiring it
- **What a retention win is worth**: how much LTV one extra percentage point of day-7 retention adds

![Screenshot](screenshot.png)

**Open it:** download `index.html` and open it in a browser, or use the GitHub Pages link in the main README.

## Method

- Retention is modelled as a power curve r(t) = a·t^b, fitted by least squares on the log values of the three retention points (day 0 = 100%).
- Expected active days per install = 1 + Σ r(t) up to the horizon.
- LTV = ARPDAU × expected active days; ROAS = LTV / CPI.

This is a planning model: it ignores revenue that differs by player age, payer conversion and organic uplift, which a production model would add. The presets are example inputs, not market benchmarks.
