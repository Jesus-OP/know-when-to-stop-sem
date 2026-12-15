# Preguntas para Valency (pendiente de Jesús: cuenta + MCP)

Objetivo: que la literatura **cambie decisiones** del agente, no acumular búsquedas. Cada respuesta se guarda, con su cita (DOI), en `agent/literature_cache.json` como `{"clave": {"nota": "...", "cita": "..."}}`. La herramienta `literature` del agente devuelve esa caché. **No se rellena con texto inventado.**

| clave | pregunta | decisión que puede cambiar |
|---|---|---|
| bse_contrast_m7c3 | ¿Qué contraste BSE tienen los carburos eutécticos M7C3 ricos en Cr frente a una matriz austenítica o martensítica en fundición blanca alta en cromo, y cómo varía con la tensión de aceleración (5/10/20 kV)? | confiar o no en BSE a 5 kV frente a 20 kV; qué vista pedir |
| se_etch_relief | ¿Cómo afectan el ataque con Nital y el de Vilella al contraste SE (relieve, bordes) de carburos M7C3 en HCCI? | si pedir SE en las regiones atacadas con Vilella |
| secondary_carbides | ¿Qué tamaño y fracción tienen los carburos secundarios que precipitan durante la desestabilización (~980 °C) en HCCI, y cómo se distinguen de los eutécticos en SEM? | sospechar sobreestimación en los estados Q980_9h |
| fraction_ranges | Rangos típicos de fracción de área de carburos eutécticos en HCCI con ~15-30 % Cr (bruto de colada frente a tratado) | plausibilidad de una fracción medida; abstenerse si sale absurda |
| low_kv_surface | ¿Hay efectos de superficie o contaminación a baja tensión (5 kV) que degraden la segmentación de fases en SEM de aceros o fundiciones? | abstenerse o pedir más dwell a 5 kV |
| tungsten_vs_feg | Diferencias de relación señal/ruido entre cañón de tungsteno (p. ej., TESCAN VEGA3) y FEG a dwell corto en imágenes BSE | abstenerse en VEGA3 con dwell bajo; cuánto dwell pedir |

Uso en la evaluación: las respuestas se obtienen **una vez**, antes de ejecutar el agente en test. Ablación `no_literature` para medir si cambian decisiones (por ejemplo, la tasa de abstención en VEGA3 o la elección de vista por ataque).
