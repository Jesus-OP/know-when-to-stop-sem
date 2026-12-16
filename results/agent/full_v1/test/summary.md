# Agente · full_v1 · test

| run | reps | U@0.1 media [mín, máx] | cobertura | MAE acept. | wrong stops | coste (C) | USD | cambio vs full |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| claude-opus-5-5__lam0.1__full | 3 | +0.40 [+0.35, +0.45] | 0.88 | 2.23 | 0.14 | 0.60 | 4.90 |  |

Listón pre-registrado (máx. regla sin LLM @0.1): **+0.28**

| control (llm_subset) | U@0.1 |
|---|---:|
| always_low | -0.01 |
| always_high | +0.51 |
| calibrated_rule@0.1 | -0.03 |
| rule_policy@0.1 | +0.28 |
| random_matched@0.1 | +0.03 |
| oracle_view | +0.87 |
| high_gate@0.67 (POST HOC, diseñada tras ver test) | +0.53 |
