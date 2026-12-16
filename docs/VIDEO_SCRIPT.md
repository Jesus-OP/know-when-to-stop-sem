# Video script: draft v1 (target 3:00)

Written 2026-12-16. The agent result was filled in at ~19:00, after the test runs. Times are cumulative. Narration is ~140 words/min, so each block's word count matches its time.

---

### 0:00–0:20 · Hook (screen: `figures/views_zoom.png`, the four views of one region)
> "An electron microscope can image the same spot cheaply and noisily, or slowly and cleanly. Every extra scan costs beam time. The question of this challenge is simple: when do you have enough to report a number, and when should you refuse to answer?"

### 0:20–0:45 · The task and the scoring (screen: one-line utility formula + `bse_low` → `bse_high` sketch)
> "The number is the area fraction of carbides in high-chromium cast iron. We always start with the cheapest scan. A correct answer, within five percentage points, scores plus one. A wrong answer scores minus two. Abstaining scores zero, and every scan costs. Folds are by specimen, nothing from the held-out specimen touches training or tuning, and we pre-registered the rules before looking at test."

### 0:45–1:10 · Main result (screen: table from the README + `figures/seg_subset_v1.png`)
> "First, a better measuring instrument. A U-Net ensemble trained only on the starter subset brings the error from fourteen points, the best starter baseline, down to 2.4, and to 1.8 with the full dataset. Every region is within tolerance. Honest consequence: in the standard setting, just accepting the cheapest scan is already right, so there is nothing left for a decision-maker to win."

### 1:10–1:40 · Making the decision real: instrument shift (screen: `figures/domain_shift_subset_v1.png`, highlight the three columns)
> "So we made the decision matter. We took the same regions imaged on other microscopes and voltages. Now the cheap scan fails 43 percent of the time. A calibrated rule that estimates its own probability of being right wins on familiar data. But under shift, both pre-registered rules lose to the dumbest control: always buy the good scan. Confidence calibrated on three specimens does not transfer. That is a real finding, not a failure to hide."

### 1:40–2:05 · Why confidence lies (screen: `figures/error_confident.png`, zoom on the red circle)
> "Here is why. This prediction says zero percent carbide with almost no uncertainty. The truth is twenty-one percent. All five networks agree, because they share the same blind spot. Ensemble spread measures disagreement between seeds, not distance from the training domain. But there are clues the numbers alone miss: the cheap scan disagrees by fourteen points, and zero carbide is implausible for this kind of region."

### 2:05–2:40 · The agent **[AGENT]** (screen: one decision trace with the `look` image + `figures/agent_subset_v1.png`)
> "That is the job we gave Claude. It sees the image, the mask and the uncertainty map. It knows which conditions the network was trained on and how each scan performed on training specimens, and it can consult the literature. It decides: accept, buy another scan, or abstain."
> "Over forty-eight shifted episodes and three repetitions, it scored plus 0.42. That clears our pre-registered bar, the best calibrated rule at 0.34. But it does not beat the simplest control: always buy the good scan, at 0.44."
> "It earns its keep on noise. On the old VEGA3 images it refuses to answer when the picture is mostly noise. But it over-hedges on good images from a familiar microscope at an unfamiliar voltage."
> "The ablations are humbling. Without the image it does just as well. It barely consulted the literature. What it really uses is the table of which scan worked on the training specimens." 

### 2:40–3:00 · Close (screen: README headline numbers + repo URL)
> "Three takeaways. A good segmenter solves the standard case. Under instrument shift, knowing when to stop is hard, and calibrated confidence breaks. And the signals that catch confident errors are visual and physical, which is where an agent with eyes can help. Everything is pre-registered, reproducible, and the negative results are in the repo."

---

**Production notes**
- Show one real decision trace on screen (from `results/agent/.../rep0.jsonl`). Pick it by a rule fixed beforehand, e.g. the first episode in the file, not the prettiest one.
- If the agent loses, swap the 2:05–2:40 block for: "what the agent got right (VEGA3 abstentions) and where it failed", using two traces chosen by the same rule.
- The post hoc rule (`high_gate`) is mentioned only if time allows, always labelled "designed after seeing test".
