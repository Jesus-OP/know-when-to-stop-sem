"""Figura del análisis POST HOC high_gate@t (diseñada después de ver test)."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[2]
SETS = [("starter_tiles", "teselas in-domain"), ("shifted", "shifted (496)"), ("llm_subset", "llm_subset (48)")]
fig, axes = plt.subplots(1, 2, figsize=(11, 4), sharey=True)
for ax, cfg in zip(axes, ("subset_v1", "full_v1")):
    S = json.loads((ROOT / f"results/domain_shift/{cfg}/posthoc/summary.json").read_text())
    P = json.loads((ROOT / f"results/domain_shift/{cfg}/summary.json").read_text())
    for (k, lab), col in zip(SETS, ("#191919", "#257de0", "#f47230")):
        res = S["sets"][k]
        ts = [float(p.split("@")[1]) for p in res]
        ax.plot(ts, [r["utility@0.1"] for r in res.values()], "-o", color=col, ms=4, lw=1.8, label=lab)
        pre = P["sets"][k]
        best_pre = max(pre["calibrated_rule@0.1"]["utility@0.1"], pre["rule_policy@0.1"]["utility@0.1"])
        ax.axhline(best_pre, color=col, lw=0.9, ls=":")
    ax.set_title(f"{cfg}", loc="left", fontsize=10)
    ax.set_xlabel("umbral t sobre P(ok | bse_high)  (t=0 ≡ always_high)")
    ax.grid(color="#eeeeee"); ax.set_axisbelow(True)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
axes[0].set_ylabel("utilidad media @λ=0.1 (macro por espécimen)")
axes[0].legend(frameon=False, fontsize=8, title="línea punteada = mejor regla pre-registrada", title_fontsize=7.5)
fig.suptitle("POST HOC — regla high_gate DISEÑADA DESPUÉS DE VER TEST (no es resultado pre-registrado)",
             x=0.01, ha="left", fontsize=11, color="#b00020")
fig.tight_layout()
out = ROOT / "figures/posthoc_high_gate.png"
fig.savefig(out, dpi=130)
print(out)
