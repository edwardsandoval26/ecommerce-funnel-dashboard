# Conversion Funnel Dashboard — Presentation Script

**Format:** 3–5 minute live walkthrough. No slides. You drive the dashboard and narrate.
**Audience:** Hiring panel for a Junior Data Scientist role.
**Goal:** Show that you can *build a tool* AND *use it to find a non-obvious truth*.

**Stopwatch targets:** Intro 0:30 · Tour 0:45 · Insight 1 (degradation) 1:00 · Insight 2 (Simpson reversal) 1:15 · Insight 3 (desktop collapse) 0:45 · Close 0:30. **Total ≈ 4:45.**

---

## ⏱ 0:00 — Opening (login screen visible)

> "This is a conversion-funnel diagnostic dashboard I built end-to-end in Python with Streamlit and Plotly. The data is a real e-commerce funnel — about 141,000 transition records across four months, January to April 2015. The funnel is strictly sequential: **Home → Search → Payment → Confirmation**.
>
> The CEO's question was simple: *'Why is conversion bad, and is it getting worse?'* I'm going to use this dashboard live to answer that"

*(Log in, land on the main view.)*

---

## ⏱ 0:30 — 45-second tool tour (orient them before insights)

> "Quick orientation. Three building blocks here.
>
> At the top, **two filters** — the transition I'm looking at, and a time window. I deliberately added presets for *Full dataset* and the three contiguous date-thirds, because the whole story lives in the time dimension and one way of telling this story is comparing these three time windows.
>
> The middle gives me **drop-off vs conversion distributions** by device and sex, so we can eyeball who's leaking in the funnel and by how much.
>
> And the bottom is the part I'm proud of — a **statistical layer** that includes a chi-square test of independence and a **logistic regression** that returns odds ratios with confidence intervals and p-values. So every claim we make could be backed by a statisitical importance. 

There's also an AI-insights button that reads the live dashboard state and requests insigths about this instance to Gemini 3.5 flash model for further analysis." 

---

## ⏱ 1:15 — Insight 1: "It's actually collapsing"

*(Set transition to* **Home → Search**, *window =* **Full dataset**.)*

> "First, the aggregate. End-to-end conversion across the full window is about **0.5%** — roughly one purchase per 200 landings. That's already below the typical e-commerce range. A CEO might stop here and call it a stable bad baseline.
>
> But watch what happens when I split by time."

*(Switch the window to* **First 1/3**, *note the numbers; then switch to* **Last 1/3**.)*

> "Computing the global rate inside each third, it falls from **0.84%** down to **0.19%** — a **4.5× collapse in four months**. And the logistic regression confirms it's not noise: there's a significant negative date coefficient, an odds ratio around 0.99 *per day*, with a p-value essentially zero. So the problem isn't a flat low baseline — it's an active, compounding decline."

**If asked 'where is the decline coming from?'** → "Two-thirds of it is the Search→Payment stage, about a quarter is Home→Search, and the final checkout step is essentially innocent — stable around 7.5%. I decomposed that on a log scale so the per-stage shares add to 100%."

---

## ⏱ 2:15 — Insight 2: The Simpson reversal (the showpiece)

*(Keep transition =* **Home → Search**. *Window =* **Full dataset**. *Point at the logistic regression panel.)*

> "Here's the most important finding — and it's the reason a naive dashboard would mislead you.
>
> On the full window, the device odds ratio for Home→Search is **1.0001, p = 0.99**. Read literally: device doesn't matter at all. The chi-square even collapses to zero. If I trusted the pooled number, I'd close the investigation."

*(Now switch window to* **First 1/3** *— read the OR aloud — then* **Last 1/3** *— read it again.)*

> "But look. In the first third, the mobile odds ratio is about **3.98** — mobile is strongly *favored*. In the last third it's **0.247** — mobile is strongly *hurt*. The effect doesn't shrink; it **flips sign** and crosses the no-effect line.
>
> That's a textbook **Simpson's reversal**. Pooling averages an early mobile advantage against a late mobile failure, and the two cancel to a deceptive '1.0 — nothing to see here.' What's really happening is the **mobile search path is progressively breaking** between January and April while desktop holds flat. A single linear device term in the pooled model is *structurally incapable* of representing an effect that changes sign — which is exactly why I stratified by time."

*(This is your strongest 'I understand statistics, not just plotting' moment — slow down here.)*

---

## ⏱ 3:30 — Insight 3: The desktop payment collapse + compounding

*(Switch transition to* **Search → Payment**. *Cycle the window across the thirds, reading the OR each time.)*

> "Second regression, opposite story. The mobile-vs-desktop odds ratio for Search→Payment **amplifies** across the thirds — roughly **1.23, then 2.05, then 6.43**. The instinct is 'mobile got great at payment.' Wrong. An odds ratio is a *ratio* — it rises if the numerator improves *or* if the denominator falls apart. Checking the arm-specific rates, it's the second: the **desktop payment path is collapsing** while mobile holds steady.
>
> And the two failures **compound**. The broken mobile top-of-funnel means the users who survive into payment are increasingly desktop — and desktop is exactly the arm that converts worst at payment. So the site funnels its survivors into its single lowest-converting cell. That's why the global rate falls *faster* than any one stage."

---

## ⏱ 4:15 — Close (the one-liner + recommendations)

> "So here's the answer to the CEO, and notice it's the *opposite* of what the aggregate dashboard says: this funnel is **not a sieve leaking evenly**. It's **two specific engineering regressions** — one mobile bug at the top, one desktop bug in the middle — whose opposite signs the four-month average disguises as 'nothing's wrong.'
>
> My recommendations, in priority order: audit the **desktop payment path** first — that's two-thirds of the loss; then **mobile search**, where the odds reversed; align both to deploy dates in the window; and **drop sex from the investigation** — it's non-significant everywhere.
>
> The broader lesson, and the reason I added the stratified models: **always test for interactions before you trust a pooled estimate.** A clean-looking aggregate can hide two real bugs pointing in opposite directions. Happy to dive into the code or the statistics."

---

## 🎯 Anticipated Q&A (keep in your back pocket)

- **"Why log-scale decomposition?"** → Because a sequential funnel is a *product* of stage rates; taking logs turns the product into a sum, so each stage's share of the collapse is additive and sums to 100%.
- **"Any caveats?"** → Yes — three. (1) Observations aren't independent: one user generates multiple events, so standard errors are understated and p-values too small; a cluster-robust or mixed-effects model would fix it. With n this large the headline effects are still robust. (2) The late Search→Payment OR of 6.43 is partly **survivorship** — the few mobile users who reach payment are a self-selected high-intent minority. (3) Payment→Confirmation's last-third result is low-power (only ~792 records), not a real shift.
- **"New vs returning users?"** → Not directly answerable — the transition table has no new/returning flag. It's partially closable by joining User_table on user_id and checking if the registration date equals the funnel date.
- **"What would you improve in the dashboard?"** → Add an explicit **Device×Date interaction** term and plot odds ratios over time, so the tool surfaces reversals automatically instead of me having to flip between thirds manually.

## 📋 Delivery tips
- Let the **numbers on screen** do the talking — pause after switching each time window so the panel sees the OR change live.
- The Simpson reversal (Insight 2) is your differentiator. If you're short on time, cut Insight 3's detail, never Insight 2.
- Say "odds ratio" and "p-value" out loud — it signals statistical fluency for the DS role.
- End on the meta-lesson, not the data — it shows judgment, which is what separates a data scientist from a chart-maker.
