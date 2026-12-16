# high_gate@2/3 is confirmed on new data; learned policies do not transfer across specimens

**Microscopy Hackathon 3 · Challenge 3.19 "Know when to stop" · one-person project** · code, lab notebook (`BITACORA.md`) and pre-registration (`eval/PREREG_domain_shift.md`) are in this repository.

## Problem and rules
- **Measurement.** We measure the area fraction of eutectic carbides in SEM images of high-chromium white cast iron.
- **Episode.** Each episode starts with the cheap `bse_low` view. The controller may buy more views (BSE/SE/InLens × low/high dwell; cost = dwell × pixels), then **accepts** a fraction or **abstains**.
- **Utility.** +1 if within 5 pp, −2 for a wrong stop, 0 for abstaining, minus 0.1 × cost (in units of one 10 µs view).
- **Rules followed.**
  - Folds are by specimen (3 specimens); nothing from the held-out specimen tunes anything.
  - At evaluation, images come only through the starter's `Replay`.
  - Tolerance, objective, seeds and test sets were pre-registered, with file hashes, before each test run.
  - Random baselines use seeds 0–19, with the full distribution reported.

## 1 · Segmenter (declared primary result)
- **Model.** A U-Net ensemble (resnet34, 5 seeds × 8 test-time augmentations) gives a fraction and its uncertainty.
- **Error.** On the starter's evaluation (12 regions), the MAE with `bse_low` is **2.37 pp** trained on the starter subset only, and 1.81 pp on the full dataset without the held-out specimen (extra images listed). The best starter baseline is 14.3 pp. All 12 regions are within 5 pp.
- **Consequence.** In the standard setting, accepting `bse_low` is always right, so a decision policy has nothing to win there.

## 2 · Instrument shift: where the decision matters
- **Setup.** The same 12 regions re-imaged on 4 SEMs at 5/10/20 kV, as 512 px tiles: 544 episodes. The segmenter saw only Helios NanoLab at 10 kV.
- **Effect.** `bse_low` alone now gives 43 % wrong stops.
- **Confidence lies.** One prediction reads 0.0 % carbide against a 20.9 % reference, with 0.02 pp ensemble spread. All members share the blind spot, so ensemble agreement is not reliability.

**Two pre-registered rounds, each on 48 shifted episodes (one per region × tile, seeded, no overlap).** Round 2 was decided after round 1 and frozen before it was evaluated. Utility is at λ = 0.1, macro over specimens; spreads are mean [min, max].

| policy | round 1 | round 2 |
|---|---:|---:|
| always `bse_low` | −0.20 | −0.26 |
| **always `bse_high`** (trivial control) | **+0.44** | **+0.32** |
| best pre-registered LLM-free rule (calibrated / grid) | +0.34 | +0.22 |
| random, equal extra cost (20 seeds) | +0.14 [−0.11, +0.33] | +0.04 [−0.10, +0.19] |
| **`high_gate@2/3`**: buy `bse_high`, abstain if calibrated P(ok) < 2/3 | +0.49 (*post hoc*) | **+0.40** (fixed in advance) |
| Claude agent, Opus 5.5 (×3) | +0.42 [+0.33, +0.53] | – |
| Claude agent, Sonnet 5.5 (×3, frozen) | +0.41 [+0.38, +0.46] | +0.14 [+0.05, +0.23] |
| Claude-designed rule, with literature (3 designs) | – | +0.24 [+0.13, +0.44] |
| Claude-designed rule, without literature (3 designs) | – | +0.24 [+0.19, +0.30] |
| oracle best view (not feasible) | +0.80 | +0.73 |

**Round 1 · Claude as operator.**
- **How it works.** One tool-use conversation per episode.
  - Tools: request a view through `Replay`; segment (fraction, spread, calibrated P(ok)); compare views; look (vision); literature (Valency notes); decide.
  - Context comes from training specimens only, including the cross-fit accuracy of each view at that microscope and voltage.
  - The prompt was iterated on training specimens only, then frozen.
- **Result.**
  - The agent cleared the pre-registered bar on average (+0.42 vs +0.34), but not the trivial control.
  - Ablations: without metadata +0.26, without vision +0.44, without literature +0.33. The literature tool was called in 1 % of episodes.
  - Total API cost: 26.85 USD.
- `high_gate@2/3` was designed *after* seeing round 1 and is labelled post hoc there.

**Round 2 · Claude as protocol designer** (pre-registered confirmation).
- **How it works.**
  - In clean API sessions, with no access to round-1 results, Claude Opus 5.5 saw only the cross-fit data of each fold's two training specimens.
  - It cross-validated drafts between them and submitted deterministic, auditable Python (`fit`, `act`).
  - There are two arms, with and without the Valency notes (frozen before round 1), with 3 designs each, run in 18 sessions. Total cost: 8.45 USD.
- **Pre-registered verdicts:**
  - `high_gate@2/3` beats the trivial control on new episodes (+0.40 vs +0.32): **confirmed**.
  - The Claude-designed rules do not beat it (+0.24); they only marginally beat the pre-registered rules.
  - **Literature: no effect.** The two arms score exactly the same (+0.24 each), although the `lit` designs cite the notes in their rules.
  - The frozen round-1 agent does **not replicate** (+0.14).

**Exploratory, examined after the round-2 result: per-fold analysis of the designed rules.**
- **Heat-treated held-out specimens.** The designed rules beat the trivial control: +0.35 to +0.51 against +0.33.
- **As-cast held-out specimen.** They collapse: −0.16 against +0.32.
  - Built from the two heat-treated specimens, they learned that SE views are reliable, and that does not hold on the as-cast one.
  - Their internal cross-validation looked best exactly on that fold (0.78–0.82).
- This matches round 1, where the calibrator fitted across specimens also failed to transfer.

## Takeaways
1. **The rule that survives is the simplest one.** Buy the good view, and abstain when calibrated confidence is low. It held up on fresh episodes; everything more flexible did not.
2. **Learned policies do not transfer across specimens** when only two training specimens are available. This held whether the policy was a calibrated rule, an LLM operator or LLM-written code. Cross-validation between two similar specimens gave false confidence. The bottleneck is specimen diversity, not model capacity.
3. **Claude did real scientific work, and we measured it honestly.**
   - It ran the instrument, and its value came from refusing on unreadable images.
   - It wrote auditable policies whose failure can be read line by line.
   - Vision and literature did not change decisions; training-derived context did.

**Limitations.**
- Only 3 specimens and 12 distinct regions, with correlated tiles: we use macro averages and no per-episode significance tests.
- The reference masks are approximate.
- The shift extension and round 2 were decided after earlier results; this is declared, and both were pre-registered before their test runs.
