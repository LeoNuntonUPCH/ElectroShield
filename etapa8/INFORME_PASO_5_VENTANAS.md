# Paso 5 · Interpretación del experimento de ventanas cortas

**Estado: resultados reproducidos según la revisión comunicada por Hector; trazabilidad pendiente.** La revisión describe conformidad de la ejecución con el protocolo retrospectivo y coincidencia de las cifras centrales. No se presenta como una aprobación definitiva del experimento ni como validación para producción.

## Comparación y resultados

Se compararon LightGBM y la regla de caída en ventanas de **90 días** (3 de octubre a 31 de diciembre de 2015) y **365 días** (1 de enero a 31 de diciembre de 2015), con corte inclusivo 2015-12-31. Las cuatro alternativas se evaluaron sobre la misma intersección de suministros elegibles en validation: **3.452**, de los cuales **232 tienen FLAG=1** y 3.220 FLAG=0. El cupo fue **K=100** en todos los casos. Las medianas y los modelos se ajustaron con train; no se calcularon características, puntuaciones ni métricas de test en esta ejecución.

| Duración | Alternativa | Elegibles | FLAG=1 elegibles | FLAG=1 en primeros 100 | Precision@100 | Cobertura de FLAG=1@100 | AP |
|---|---|---:|---:|---:|---:|---:|---:|
| 90 días | LightGBM | 3.452 | 232 | 39 | 39,00 % | 16,81 % | 0,19788 |
| 90 días | Regla de caída | 3.452 | 232 | 2 | 2,00 % | 0,86 % | 0,06109 |
| 365 días | LightGBM | 3.452 | 232 | 38 | 38,00 % | 16,38 % | 0,22690 |
| 365 días | Regla de caída | 3.452 | 232 | 2 | 2,00 % | 0,86 % | 0,05528 |

Precision@100 es la proporción con FLAG=1 entre los primeros 100; la cobertura divide esos casos entre los 232 FLAG=1 elegibles. AP resume la concordancia del ranking completo con FLAG, no la precisión observada en inspecciones. Fuente: [métricas de validation](experimento_ventanas_v1/corte_2015-12-31/metricas_validation.csv).

En esta comparación retrospectiva, **LightGBM supera descriptivamente a la regla de caída en ambas duraciones** en las métricas de la tabla. LightGBM de 90 días sitúa 39 FLAG=1 entre los primeros 100, frente a 38 para 365 días; el de 365 días tiene mayor AP sobre el ranking completo. Una diferencia de un caso en el top 100 no demuestra por sí sola que una duración sea mejor. Los resultados no establecen una duración ganadora para producción.

Los empates afectan la regla de caída: en el corte del top 100, el grupo empatado contiene 318 suministros y 7 FLAG=1 para 90 días, y 234 y 5 respectivamente para 365 días. Si solo se permutaran los miembros de esos empates, los positivos del top 100 podrían variar entre 0 y 7 para 90 días y entre 0 y 5 para 365 días. El resultado de la tabla aplica la regla fijada: puntuación descendente y, en empate, identificador normalizado ascendente.

## Incertidumbre y alcance

El [bootstrap registrado](experimento_ventanas_v1/corte_2015-12-31/bootstrap_validation.json) usa 2.000 réplicas pareadas por suministro y la misma muestra para las cuatro alternativas. Como ejemplo, los intervalos percentiles del 95 % de precision@100 son 28,98–48,02 % para LightGBM de 90 días y 27–50 % para el de 365 días. Para la diferencia LightGBM menos regla de caída, los intervalos de precision@100 son 0,26–0,47 en 90 días y 0,24–0,47 en 365 días. Son estimaciones de variación muestral en esta cohorte y frente a esta etiqueta; no corrigen el sesgo de selección ni la incertidumbre de FLAG.

El archivo presenta diferencias pareadas entre estrategias dentro de cada duración, pero no una diferencia pareada entre los LightGBM de 90 y 365 días. No se afirma una diferencia estadística entre duraciones a partir de los intervalos individuales ni del caso adicional en el top 100. Además, las características conservan sus fórmulas, pero algunas cambian de significado con la duración, por lo que las diferencias no pueden atribuirse únicamente a disponer de más historial.

SGCC usa un **FLAG retrospectivo sin fecha individual de inspección verificada**. Se desconoce cuándo se asignó respecto al corte y no puede descartarse fuga temporal de la etiqueta. Validation ya se había consultado anteriormente y no es una reserva intacta. FLAG=1 es una etiqueta almacenada, no una inspección ni un hurto confirmado; las cifras tampoco demuestran beneficios operativos.

## Revisión y pendientes de trazabilidad

Según la revisión de reproducción entregada por Hector en la conversación, se verificaron fechas, elegibilidad, separación train/validation, exclusión de FLAG e identificadores de las características, orden de los cuatro rankings y recálculo de las métricas. Hector informó coincidencia byte por byte de cohortes, rankings, métricas y bootstrap al reproducir en una carpeta nueva, posteriormente retirada. Esta es evidencia técnica reportada; la reproducción temporal y un informe independiente firmado no están disponibles en las fuentes locales citadas aquí.

Quedan abiertos los siguientes puntos reportados por Hector:

1. El SHA-256 del ejecutor actual difiere del registrado en los metadatos entregados. Debe conservarse la versión exacta usada o documentarse el cambio posterior y su procedencia.
2. El informe regenerado no es idéntico al informe entregado. Debe identificarse y explicarse la diferencia antes de cerrar la trazabilidad.
3. El archivo serializado del modelo de 90 días tiene distinto hash: la entrega reutilizó un modelo parcial y Hector lo ajustó desde cero. Hector comprobó coincidencia de parámetros, medianas, contenido del modelo LightGBM y ranking; esa concordancia no elimina la diferencia de hash ni sustituye la documentación de procedencia.

El [manifiesto](experimento_ventanas_v1/manifest.json) registra que se reutilizó el modelo parcial de 90 días y se ajustó el de 365 días en la reanudación. Mientras estos pendientes no se resuelvan y documenten, no se presenta el experimento como aprobado.

## Aplicación externa y siguiente estudio

Estos resultados **no validan el modelo en Londres, Home B ni Perú**. Antes de afirmar utilidad para esos contextos se requieren datos autorizados y comparables, con unidades, frecuencia, zona horaria, calendario y faltantes verificados; etiquetas de inspección auditadas, con fecha y criterio de resultado; y un diseño prospectivo con horizonte definido. Debe registrarse cómo se seleccionan los suministros inspeccionados y mantener como desconocido el resultado de los no inspeccionados. La utilidad operativa exige además contrastar resultados reales de inspección y costes frente a una estrategia de referencia, sin atribuir beneficios antes de medirlos.

Como siguiente paso, se propone **estudiar LightGBM de 365 días junto con el de 90 días**, con prioridad exploratoria al de 365 por su mayor AP observado, conservando el de 90 por su resultado en el cupo y menor necesidad de historial. Resolver primero la trazabilidad y predefinir una comparación pareada entre duraciones y un plan de evaluación independiente y prospectiva. Esto no cambia el modelo seleccionado previamente ni declara una duración ganadora de producción.

## Afirmaciones, evidencia y estado

| Afirmación | Evidencia | Resultado | Limitación | Estado |
|---|---|---|---|---|
| Las cuatro alternativas usan la misma cohorte y K | [Protocolo](PROTOCOLO_EXPERIMENTO_VENTANAS.md), [manifiesto](experimento_ventanas_v1/manifest.json), revisión comunicada por Hector | 3.452 elegibles, 232 FLAG=1 y K=100 | Comparación retrospectiva y validation ya consultada | Reproducido según revisión; trazabilidad pendiente |
| LightGBM obtiene mejores cifras que la regla en ambas ventanas | [Métricas](experimento_ventanas_v1/corte_2015-12-31/metricas_validation.csv), [bootstrap](experimento_ventanas_v1/corte_2015-12-31/bootstrap_validation.json) | 39 o 38 FLAG=1 en top 100 frente a 2; AP mayor | Asociación con FLAG; la regla tiene empates en el corte | Respaldado en esta cohorte |
| Una duración es superior a la otra para producción | Métricas y bootstrap anteriores | 90 días: 39/100; 365 días: 38/100 y AP mayor | No se registra diferencia pareada entre duraciones; etiqueta y contexto limitados | No demostrado |
| Las cifras representan inspecciones confirmadas o validez externa | [Informe del experimento](experimento_ventanas_v1/corte_2015-12-31/INFORME.md) y [protocolo](PROTOCOLO_EXPERIMENTO_VENTANAS.md) | Asociación retrospectiva con FLAG | Fecha individual de inspección y asignación de FLAG desconocidas; sin validación externa | No demostrado |
| La procedencia de la entrega está completamente cerrada | Manifiesto y revisión comunicada por Hector | Métricas reproducidas; diferencias de hashes e informe reportadas | Falta identificar versión exacta y explicar diferencias | Pendiente |

Fuentes adicionales: [README de la ejecución](experimento_ventanas_v1/README.md) y revisión de Hector facilitada por el usuario en la conversación. La revisión anterior de [auditoría de elegibilidad](REVISION_AUDITORIA_VENTANAS.md) es distinta de esa reproducción del experimento.
