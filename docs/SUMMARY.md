# Know when to stop: deciding when an SEM measurement is good enough

**Microscopy Hackathon 3 · Challenge 3.19 · one-person project** · code, lab notebook and pre-registration: this repository

## Problem
We measure the **area fraction of eutectic carbides** in SEM images of high-chromium white cast iron.
- Each episode starts with the cheapest view, `bse_low`.
- The controller may buy more views (BSE/SE/InLens, low/high dwell), each costing dwell × pixels.
- It must then **accept** a fraction or **abstain**.
- Utility per episode: +1 if accepted within 5 pp, −2 for a wrong stop, 0 for abstaining, minus λ·cost (λ = 0.1).

**Rules followed:**
- Folds are by specimen (3 specimens). Nothing from the held-out specimen tunes anything: thresholds, calibrators, prompts, policies.
- At evaluation, images come only through the starter's `Replay`.
- Tolerance, objective, grids, seeds and test sets were pre-registered before test inference, with file hashes at each freeze.

## 1 · Main result: a better instrument first
A U-Net ensemble (resnet34, 5 seeds × 8 test-time augmentations) gives a fraction plus uncertainty.

| method (starter evaluation, 12 regions) | MAE `bse_low` | within 5 pp |
|---|---:|---:|
| best starter baseline (training mean) | 14.3 pp | – |
| **U-Net, starter subset only** | **2.37 pp** | 12/12 |
| U-Net, full dataset without the held-out specimen (extra images listed) | 1.81 pp | 12/12 |

**Honest consequence:** in the standard setting, accepting `bse_low` is always right, so there is nothing left for a decision policy to win. We kept the tolerance and said so.

## 2 · Making the decision real: instrument shift (pre-registered extension)
- **Setup.** The same 12 regions re-imaged on 4 SEMs at 5/10/20 kV, cut into 512 px tiles: 544 episodes. The segmenter was trained only on Helios NanoLab at 10 kV.
- **The cheap view breaks.** `bse_low` alone: 43 % wrong stops.
- **What wins in domain.** A calibrated rule (logistic P(correct) from cross-fit predictions, plus a myopic value-of-information step) scores +0.81 and beats all controls, including equal-cost random policies (seeds 0–19).
- **What fails under shift.** Both pre-registered rules lose to the trivial control "always buy `bse_high` and accept" (+0.20 / +0.22 against +0.25). Confidence calibrated across only 3 specimens does not transfer.
- **Why confidence lies.** One cross-fit prediction reads 0.0 % carbide against a 20.9 % reference, with 0.02 pp spread: all five networks share the blind spot. Ensemble spread measures seed disagreement, not domain error. Label-free cross-checks do catch it: disagreement between views (14.5 pp) and implausibility against similar training regions.

## 3 · The Claude agent (round 1, pre-registered; declared result of the extension)
**Design.** One tool-use conversation per episode.
- **Tools:**
  - `request_view` (through `Replay`);
  - `segment`: fraction, ensemble std, uncertain pixels and calibrated P(ok);
  - `compare_views`;
  - `look`: vision on the tile with the predicted mask;
  - `literature`: Valency notes with citations;
  - `decide`.
- **Context, training specimens only:** whether the segmenter saw this instrument condition, similar training regions, and the cross-fit accuracy of each view at this microscope and voltage.
- **Prompt.** Iterated on a dev split of training specimens (3 iterations, maximum fixed in advance), then frozen by hash.

**Result:** 48 shifted episodes, 3 repetitions, U@0.1, macro over specimens, mean [min, max]. Total API cost: 26.85 USD.

| run | U@0.1 | coverage | wrong stops |
|---|---:|---:|---:|
| **Opus 5.5, full agent** | **+0.42** [+0.33, +0.53] | 0.76 | 8 % |
| Opus, no vision / no literature / no metadata | +0.44 / +0.33 / +0.26 | | |
| Sonnet 5.5, full agent | +0.41 [+0.38, +0.46] | 0.61 | 3 % |
| pre-registered bar (best LLM-free rule) | +0.34 | | |
| always `bse_high` | **+0.44** | 1.00 | 15 % |

**What it shows:**
- **Bar cleared on average only.** The agent beats the pre-registered bar on average, but its worst repetition sits at the bar, and it **does not beat the trivial control**.
- **Where it helps.** On near-noise VEGA3 images it abstains in 61 % of episodes (+0.13 vs −0.10).
- **Where it hurts.** It over-abstains on good images from a familiar microscope at an unfamiliar voltage (+0.52 vs +0.90).
- **Ablations:**
  - the training-derived context matters most;
  - vision adds nothing;
  - the literature tool was called in 1 % of episodes, so the no-literature gap is noise between repetitions, not a Valency effect.
- **Model size.** Sonnet matches Opus at a third of the cost.

## 4 · Round 2: Claude as protocol designer (pre-registered confirmation on 48 new episodes)
**Motivation.** Round 1 suggested that a simple rule may beat per-episode LLM decisions. So we asked a different question: can Claude **design** the stopping rule?

**Protocol.**
- In clean API sessions with no access to round-1 results, Claude Opus 5.5 receives only the cross-fit data of the two training specimens of each fold.
- It explores the data, cross-validates drafts between the two training specimens, and submits **deterministic Python** (`fit`, `act`). The result is auditable and costs nothing per episode.
- **Valency test.** Two arms, with and without the Valency literature notes (frozen before round 1). The `lit` designers must state which note shaped which rule.
- 3 independent designs per arm. Evaluated once on a new seeded subset (`round2_subset`), against `always_high`, the pre-registered rules, `high_gate@2/3` (designed after round 1, now fixed in advance) and the frozen round-1 agent.

**Result** (evaluated once, as it came out). 48 new shifted episodes, U@0.1, macro over specimens. Cost of round 2: 8.45 USD.

| policy | U@0.1 | coverage | wrong stops |
|---|---:|---:|---:|
| Claude-designed rule, with literature (3 designs) | +0.24 [+0.13, +0.44] | 0.65 | 10 % |
| Claude-designed rule, without literature (3 designs) | +0.24 [+0.19, +0.30] | 0.61 | 9 % |
| always `bse_high` | **+0.32** | 1.00 | 19 % |
| best pre-registered LLM-free rule | +0.22 | | |
| `high_gate@2/3` (designed after round 1, fixed before round 2) | **+0.40** | 0.65 | 4 % |
| frozen round-1 agent (Sonnet ×3) | +0.14 [+0.05, +0.23] | 0.64 | 13 % |

**Pre-registered verdicts:**
- **The Claude-designed rules do not beat the trivial control.** They beat the pre-registered rules only marginally.
- **No evidence that the literature helped:** the difference between arms is 0.00, even though the `lit` designs cite the notes in their rules.
- **The round-1 agent does not replicate:** +0.14, below the pre-registered bar.
- **`high_gate@2/3` is confirmed on fresh data.** It is the only positive result of round 2.

**Why the designs fail (exploratory).**
- They beat `always_high` when the held-out specimen is one of the two heat-treated ones: +0.35 to +0.51 against +0.33.
- They collapse on the as-cast specimen: −0.16 against +0.32. That is exactly the fold where their internal cross-validation looked best (0.78–0.82).
- Designed on two similar specimens, they learned that SE views are the reliable ones. That is true on those two and false on the third.
- **Cross-validation across two similar specimens produced false confidence**, the same failure as the calibrated rule in round 1.

## Takeaways
1. A good segmenter solves the standard case; we report that the decision problem there is trivial.
2. Under instrument shift, calibrated confidence breaks and the trivial control is hard to beat. Ensemble agreement is not reliability.
3. A Claude agent clears our pre-registered bar but not the trivial control. Its value is in refusing on unreadable data. Vision and literature did not change its decisions; the training-derived context did.
4. Claude can write auditable stopping rules, but with two training specimens they overfit specimen-specific habits; a pre-registered second round showed this and confirmed only the simplest gated rule. More specimens, not more model, is the bottleneck.

**Limitations.**
- Only 3 specimens and 12 distinct regions, with strongly correlated tiles: we report macro averages and no per-episode significance tests.
- The masks are approximate.
- The shift extension and round 2 were decided after earlier results. Both motivations are declared and both were pre-registered before their test runs.
