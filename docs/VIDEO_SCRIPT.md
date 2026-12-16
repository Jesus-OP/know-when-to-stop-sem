# Video script: v2 (target 2:00)

Trimmed from v1 (3:00, in git history) on 2026-12-16. Narration is ~140 words/min, about 280 words in total. Times are cumulative. The round-2 block has a placeholder until its pre-registered result exists; it is filled in as it comes out.

---

### 0:00–0:15 · Hook (screen: `figures/views_zoom.png`)
> "A microscope can scan cheaply and noisily, or slowly and cleanly. Every scan costs beam time. When do you have enough to report a number, and when should you refuse?"

### 0:15–0:35 · Task and main result (screen: utility formula, then the README main table)
> "We measure the carbide fraction in cast iron. A correct answer scores plus one, a wrong one minus two, abstaining zero, and every scan costs. Everything was pre-registered, with folds by specimen. First, a better instrument: a U-Net ensemble cuts the error from fourteen points to 2.4, so in the standard setting the cheapest scan is already enough."

### 0:35–0:55 · Instrument shift (screen: `figures/domain_shift_subset_v1.png`, then `figures/error_confident.png`)
> "So we made the decision matter: the same regions on other microscopes and voltages. Now the cheap scan fails 43 percent of the time, and calibrated rules lose to the dumbest control, always buy the good scan. Confidence lies: here the network says zero percent with almost no uncertainty; the truth is twenty-one."

### 0:55–1:25 · The Claude agent (screen: one trace chosen by a fixed rule + `figures/agent_subset_v1.png`)
> "Claude ran the microscope: buy a scan, look, compare, accept or abstain. It cleared our pre-registered bar, 0.42 against 0.34, but not the dumbest control at 0.44. It wins by refusing to answer on noisy images. The ablations are humbling: vision and literature did not change its decisions. What it used was the table of which scan worked on the training specimens."

### 1:25–1:50 · Round 2: Claude as protocol designer **[ROUND 2: placeholder]** (screen: a submitted `policy.py` + round-2 table)
> "So we asked a different question, pre-registered on 48 new episodes: can Claude design the stopping rule instead of making each call? It explored only training data and wrote auditable Python, with and without the literature. [RESULT, as it came out: vs always_high, lit vs no-lit.]"

### 1:50–2:00 · Close (screen: repo URL)
> "Ensemble agreement is not reliability, and the trivial control is hard to beat. Every number, negative ones included, is pre-registered and reproducible in the repo."

---

**Production notes**
- Show the decision trace chosen by the fixed rule (first episode of `example_traces.md`), not the prettiest one.
- If round 2 is not evaluated in time, replace the 1:25–1:50 block with one sentence ("a pre-registered second round is in the repo") and spend the time on the VEGA3 trace.
- `high_gate` is only mentioned with the label "designed after seeing the first round".
