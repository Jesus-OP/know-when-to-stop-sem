# Video script: v4 (target 2:00)

Rewritten on 2026-12-17 after an external review: the headline no longer claims confirmation on new data, the vision claim is corrected, and the close no longer says every number is pre-registered. Narration is ~140 words/min, 270 words (~1:55, tight: speak briskly or cut the 0:15 block); times are cumulative; v1-v3 are in git history.


**Slides:** [`docs/slides/video_deck.pptx`](slides/video_deck.pptx), 8 slides that follow the blocks below (blocks 1 and 6 take two slides each). The narration is in each slide's speaker notes. Rebuild with `node docs/slides/build_deck.js` (see its header).

---

### 0:00–0:15 · Headline (screen: title card with the headline, then the two-round table from `docs/SUMMARY.md`)
> "We put Claude in charge of an electron microscope, measured it carefully, and it lost to the dumbest control: always buy the good scan. What beat that control, in both rounds, was a simple gate: buy the good scan, and refuse when calibrated confidence is low."

### 0:15–0:35 · The task (screen: `figures/views_zoom.png`, then the utility formula)
> "The task: measure the carbide fraction in cast iron with an electron microscope. Start with a cheap noisy scan, buy better ones, then accept or abstain. Right scores plus one, wrong minus two, abstaining zero, and every scan costs. Folds by specimen, everything frozen before test."

### 0:35–0:55 · Why the decision is hard (screen: `figures/domain_shift_subset_v1.png`, then `figures/error_confident.png`)
> "Our U-Net cuts the error from fourteen points to 2.4. But on other microscopes the cheap scan fails 43 percent of the time, and confidence lies: here the network says zero percent carbide with almost no uncertainty. The truth is twenty-one."

### 0:55–1:20 · Round 1: Claude as operator (screen: one trace chosen by a fixed rule + `figures/agent_subset_v1.png`)
> "In round one, Claude ran the microscope. It cleared our pre-registered bar, 0.42 against 0.34, but not always-buy-the-good-scan at 0.44. Vision changed its decisions but did not raise its score; literature changed nothing. On a second set of episodes it dropped to 0.14."

### 1:20–1:45 · Round 2: Claude as designer (screen: a submitted `policy.py` + the round-2 column)
> "In round two, Claude wrote the stopping rule as code, from training data only. Its rules scored 0.24 against 0.32. An exploratory per-fold look suggests why: they learned that SE scans are reliable on two heat-treated specimens, and that failed on the third. The gate we designed after round one scored 0.40."

### 1:45–2:00 · Close (screen: the robustness table from the README, then repo URL)
> "But be careful: the gain comes almost all from one near-noise microscope, and the interval crosses zero. Same twelve regions, three specimens: suggestive, not conclusive. The tests were pre-registered, the post hoc parts are labelled, and every number, negatives included, is reproducible."

---

**Production notes**
- On screen, label `high_gate@2/3` as "designed after round 1, fixed before round 2".
- On screen at the close, label the robustness table "post hoc".
- Mark the per-fold explanation as exploratory on screen too ("exploratory, after the result").
- Show the decision trace chosen by the fixed rule (first episode of `example_traces.md`), not the prettiest one.
