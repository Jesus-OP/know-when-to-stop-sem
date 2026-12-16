# Video script: v3 (target 2:00)

Rewritten on 2026-12-16 after round 2. It now opens with the headline result, not the agent. Narration is ~140 words/min, 243 words of narration (~1:45), leaving room for pauses. Times are cumulative; v1 and v2 are in git history.

---

### 0:00–0:15 · Headline (screen: title card with the headline, then the two-round table from `docs/SUMMARY.md`)
> "Two pre-registered rounds, one result: a simple rule survived new data, buy the good scan and refuse when confidence is low. Everything we learned from data, including policies written by Claude, failed to transfer to a new specimen."

### 0:15–0:35 · The task (screen: `figures/views_zoom.png`, then the utility formula)
> "The task: measure the carbide fraction in cast iron with an electron microscope. Start with a cheap noisy scan, buy better ones, then accept or abstain. Right scores plus one, wrong minus two, abstaining zero, and every scan costs. Folds by specimen, everything frozen before test."

### 0:35–0:55 · Why the decision is hard (screen: `figures/domain_shift_subset_v1.png`, then `figures/error_confident.png`)
> "Our U-Net cuts the error from fourteen points to 2.4. But on other microscopes the cheap scan fails 43 percent of the time, and confidence lies: here the network says zero percent carbide with almost no uncertainty. The truth is twenty-one."

### 0:55–1:20 · Round 1: Claude as operator (screen: one trace chosen by a fixed rule + `figures/agent_subset_v1.png`)
> "In round one, Claude ran the microscope. It cleared our pre-registered bar, 0.42 against 0.34, but not the dumbest control, always buy the good scan. Vision and literature did not change its decisions. And on new episodes it did not replicate."

### 1:20–1:45 · Round 2: Claude as designer (screen: a submitted `policy.py` + the round-2 column)
> "In round two, Claude wrote the stopping rule as code, from training data only. Its rules scored 0.24 against 0.32. Our exploratory per-fold look shows why: they learned that SE scans are reliable on two heat-treated specimens, and that failed on the third. The gate we designed after round one held: 0.40."

### 1:45–2:00 · Close (screen: repo URL)
> "With three specimens, diversity is the bottleneck, not the model. Every number, negative ones included, is pre-registered and reproducible."

---

**Production notes**
- On screen, label `high_gate@2/3` as "designed after round 1, fixed before round 2".
- Mark the per-fold explanation as exploratory on screen too ("exploratory, after the result").
- Show the decision trace chosen by the fixed rule (first episode of `example_traces.md`), not the prettiest one.
