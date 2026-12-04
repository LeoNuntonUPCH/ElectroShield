# Registro de evidencia de las fases 1 a 5

Actualización documental del 3 de diciembre de 2026 realizada por Codex a solicitud del usuario. Las intervenciones individuales se consignan solo en la medida documentada; no se inventan aprobaciones humanas.

| Aporte | Evidencia | Registro |
|---|---|---|
| Inventario y perfil | `datos_y_procedencia/INFORME_DATOS.md` | Elvis reportó perfil y particiones; Hector reportó revisión. |
| Comparación de modelos | `modelo_historico/corridas.json`, `modelo_historico/REVISION_ETAPA3.md` | Ejecución asistida por Codex reportada por Elvis; LightGBM se seleccionó mediante validación. |
| Reproducción de Isolation Forest | `modelo_historico/reproduccion_leo/FICHA.md`, `resultado.json` | Ejecutada por Codex a solicitud de Leo. Interpretación y revisor humano no constaban en el registro revisado. |
| Reproducción de regla de caída | `modelo_historico/reproduccion_yhonaiker/resultado.json` | Ejecutada por Codex para la tarea de Yhonaiker. Interpretación y revisor humano no constaban en el registro revisado. |
| Ranking, empates e integración | `modelo_historico/precision_at_k.py`, `evaluacion_ranking/resultados/metricas.csv`, `integracion_y_pruebas/INFORME_INTEGRACION.md` | Hector reportó comprobaciones técnicas; modelo concreto de IA y aprobación humana no constaban en la evidencia examinada. |
| Panel y Writeup | `docs/PANEL_API.md`, `docs/WRITEUP_3_PAGINAS.md` | Leo reportó la interfaz y Yhonaiker reportó documentación. |

El usuario solicitó una interpretación grupal asistida: en validación LightGBM sin anomalía obtuvo mayor AP que las demás variantes; agregar la puntuación de Isolation Forest no la mejoró. Es una interpretación redactada con IA, no una aprobación individual atribuida a cada integrante.

Para la entrega: completar fecha y modelo exacto de IA y revisión humana cuando estén disponibles, sin inventarlos. La comparación en test tuvo una consulta previa. Los CSV y rankings con identificadores originales se mantienen locales; consultar la fuente y las condiciones de redistribución antes de incluirlos en una publicación.
