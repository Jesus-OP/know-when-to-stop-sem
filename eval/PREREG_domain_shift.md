# Pre-registro · Extensión "cambio de dominio" con teselas de 512

Fijado el 2026-12-15 ~23:00 (Madrid), **antes de cualquier inferencia de test en este escenario**. Las únicas predicciones calculadas a esa hora son las cross-fit, sobre especímenes de entrenamiento.

## 0. Jerarquía de resultados
1. **Resultado principal declarado**: la evaluación estándar del starter (12 regiones, recortes de 1024, Helios NanoLab a 10 kV, 3 folds por espécimen, tolerancia de 5 pp). Ya está obtenido con `subset_v1`: MAE de 2.37 pp con bse_low. Se reportará también `full_v1` en esa misma evaluación.
2. **Extensión (este documento)**: el cambio de dominio de instrumento, en teselas de 512. Se presenta como extensión y nunca sustituye al punto 1. Se decidió **después** de ver que, en el escenario estándar, bse_low ya basta. Esa motivación post hoc se declara tal cual.

## 1. Split (`eval/ds_manifest.py` → `results/domain_shift/manifest.json`)
- Folds por espécimen, igual que el starter: se excluyen del entrenamiento y del ajuste **todas** las imágenes del espécimen held-out, en todas las condiciones.
- Episodio = (región, condición de instrumento SEM × kV, tesela). Las teselas salen del recorte central de 1024 (el mismo del starter) partido en 4 teselas de 512.
- Las vistas disponibles en un episodio son las adquisiciones registradas de esa condición, entre {bse, se, inlens} × {low, high}; ABS queda excluido. Todo episodio empieza con `bse_low`, así que solo entran las condiciones que la tienen: 136 de 143.
- El coste es el dwell real de la imagen (µs) × 512². Unidad de coste C = una vista de 10 µs en 512² = 2 621 440.
- Estratos:
  - `in_domain`: Helios NanoLab a 10 kV (48 episodios), con todas sus vistas, InLens incluido.
  - `starter_tiles`: los mismos 48 episodios restringidos a las 4 vistas del starter. Es la **opción 4** aplicada a la evaluación estándar.
  - `shifted`: el resto de condiciones (496 episodios).
  - `llm_subset`: un episodio shifted por (región, tesela), con la condición elegida al azar con semilla 0 (48 episodios). Es el conjunto del agente LLM, y todas las políticas se reportan también sobre él.
- **Dependencia**: 4 teselas por región y hasta 12 condiciones por región, con solo 3 especímenes. Los episodios están muy correlacionados, así que no se harán tests de significación por episodio. Se reporta la macro-media por espécimen y el detalle por espécimen.

## 2. Segmentadores
- `subset_v1` (ya entrenado): solo Helios NanoLab a 10 kV, subset del starter. Para él, `shifted` es un **cambio de instrumento real**. Es el **análisis principal de la extensión**.
- `full_v1` (entrenándose): todas las adquisiciones de los especímenes de entrenamiento. Para él, `shifted` solo cambia de espécimen, porque sí ha visto los instrumentos en otros especímenes. Es la **mitigación**. Mismos hiperparámetros (`seg/configs/full_v1.json`, congelado antes de entrenar).
- Inferencia: ensemble de 5 × TTA 8 sobre la tesela sola, normalizada por sus propios percentiles 1/99. Las 8 transformaciones van en un único lote; la diferencia con el bucle es ≤ 5e-4 en prob.

## 3. Objetivo (idéntico al estándar)
Utilidad por episodio: +1 si se acepta con |err| ≤ 5 pp, −2 si es un wrong stop y 0 si se abstiene, menos λ·coste/C, con λ ∈ {0, 0.05, 0.1, 0.25, 0.5}. Métricas: MAE de los aceptados (pp), cobertura, wrong stops (sobre el total y sobre los aceptados), coste medio y utilidad media, con macro-media por espécimen.

## 4. Políticas sin LLM (`eval/ds_policies.py`)
Todas se calibran por fold **solo** con predicciones cross-fit: el ensemble de un espécimen de entrenamiento sobre los episodios del otro, en todas las condiciones, sin incluir `starter_tiles`.
- **calibrated_rule@λ (la regla fuerte)**:
  - Una regresión logística (StandardScaler, C = 1) estima P(|err| ≤ 5 | señales). Las señales son: log de la std del ensemble, píxeles inciertos, fracción, |Δf| respecto a bse_low, detector, dwell, kV y SEM.
  - Acepta la vista de mayor P si P ≥ 2/3, que es el equilibrio de +1/−2; si no, se abstiene.
  - Pide la vista v que maximiza max(V0, 3·p_v − 2) − λ·c_v/C, solo si supera V0 = max(0, 3·P* − 2). Aquí p_v es la tasa de acierto cross-fit de v en esa (SEM, kV), con Laplace; si hay menos de 8 casos, se usa la tasa global de v.
  - No tiene hiperparámetros ajustados aparte de la logística.
- **rule_policy@λ**: la familia de reglas de umbral del escenario estándar, generalizada. El orden de vistas se aprende en cross-fit (por tasa de acierto, o "low primero"), con max_views 1-4, t_std, t_agree, fallback y combine. Rejilla de 960 combinaciones. Gana la de mayor utilidad cross-fit para cada λ.
- **Controles**: always_low, always_high (bse_high), random_up@0.5 (semillas 0-19), random_matched@λ (mismo coste extra total por estrato y fold que calibrated_rule@λ, vistas al azar, se acepta la vista de menor std; semillas 0-19), training_mean y oracle_view (la mejor vista a posteriori: cota superior no factible).
- **Limitación declarada**: la calibración usa modelos de un solo espécimen, más débiles que los de dos que se usan en test. Las probabilidades estarán sesgadas a la baja y la regla tenderá a ser conservadora (más abstenciones o más vistas). Se mantiene así porque es la única forma de calibrar sin tocar el held-out.

## 5. Agente LLM (pendiente: aún no hay clave de API en el entorno)
- Conjunto: `llm_subset` (48 episodios shifted). Si el presupuesto lo permite, también los 48 de `in_domain`.
- Segmentador: `subset_v1` como principal y `full_v1` como secundario.
- **λ principal = 0.1**; λ = 0 si el presupuesto lo permite.
- Herramientas: `request_view`, `segment`, `compare_views`, `look` (miniatura y mapa de incertidumbre), `literature` (Valency, respuestas cacheadas) y `decide`.
- El agente recibe la misma utilidad, los mismos metadatos del episodio (estado, ataque, tipo, SEM, kV, vistas con su dwell y coste) y el P(ok) de la calibrated_rule como señal disponible. **Nunca recibe etiquetas.**
- 3 repeticiones. Ablaciones: sin visión, sin Valency, sin metadatos. Sonnet para iterar sobre episodios **cross-fit**, nunca de test. Opus para la ejecución final.
- **Criterio de éxito**: la utilidad media@0.1 del agente en `llm_subset`, media de las 3 repeticiones y macro por espécimen, tiene que superar a la mejor regla sin LLM (el máximo entre calibrated_rule@0.1 y rule_policy@0.1). Si no la supera, se reporta tal cual.
- El prompt y el código del agente solo se ajustan con episodios cross-fit de especímenes de entrenamiento.

## 6. Qué no se hará
No se cambiarán la tolerancia, el objetivo, la rejilla, las semillas, el estrato ni el conjunto LLM después de ver resultados de test. Cualquier cambio posterior se reportará como análisis post hoc separado.

## 7. Adenda · Congelación del agente (2026-12-16 ~16:30, antes de cualquier llamada del agente sobre test)
- El prompt se iteró **solo en dev**: 24 episodios shifted de especímenes de entrenamiento, con modelos de un solo espécimen, Sonnet 5.5, ×1. Hubo 3 iteraciones, con un máximo de 3 fijado de antemano. Utilidad@0.1 en dev: +0.11 → +0.30 → +0.43. Controles en dev: always_high −0.24, mejor vista según el prior cross-fit +0.02.
- Archivos congelados (sha256):
  - `agent/agent.py` 42fd8002a4137149e4fa71905335f2d936946134348bc24510a82c654e8f6852
  - `agent/context.py` 2335c65e004598e3f93ad6e5d437c9a69cbe3cd8bd47039b138d9888177488cb
  - `agent/literature_cache.json` 748b86d7f293be7001b6c9de09783a6d84aa43bde8c0d1e34aed2955d8f59499
  - `eval/run_agent.py` aeed25088ffdfad90253ddfc7a8c3023917bc0df48a3bcb01e60d5cd5de8cd8b
- Ejecución de test: `python eval/run_campaign.py --optional --max-usd 100`.
  - Principal: subset_v1 con Opus 5.5 (effort medium, λ = 0.1, 3 repeticiones), con full, no_vision, no_literature y no_metadata.
  - Secundarios: full_v1 con Opus full ×3 y subset_v1 con Sonnet full ×3.
- Comparaciones que se reportarán, todas en llm_subset @0.1 y macro por espécimen:
  - (a) **criterio pre-registrado**: máx(calibrated_rule, rule_policy) = +0.34 (subset_v1) / +0.28 (full_v1);
  - (b) always_high: +0.44 / +0.51;
  - (c) high_gate@2/3, **POST HOC, diseñada tras ver test**: +0.49 / +0.53.
- El resultado se reporta tal cual salga. No se retoca el prompt tras ver test.
