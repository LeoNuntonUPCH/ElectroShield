# Impacto económico simulado a 180 días

En el escenario base, priorizar 100 suministros con LightGBM da un beneficio neto estimado de **S/ 1 689**. Con la regla de caída se estima **−S/ 11 578,80**. La diferencia es **S/ 13 267,80** para el mismo presupuesto de visitas. En el escenario conservador ambas estrategias generan pérdidas.

## Datos y cálculo

[Métricas guardadas](../evaluacion_ranking/resultados/metricas.csv), [registro del protocolo](../evaluacion_ranking/resultados/registro.json) y [borrador del Writeup](../evaluacion_ranking/BORRADOR_WRITEUP.md). El script exige un único resultado por estrategia con K=100, denominador 100 y numeradores 65 (LightGBM) y 2 (caída). Contrasta también la precisión y el cupo principal. Ante discrepancia se detiene antes de escribir la tabla.

**Beneficio neto (S/) = casos positivos estimados × energía recuperable por caso (kWh) × tarifa (S//kWh) − visitas × costo por visita (S/).**

Los casos positivos estimados son los positivos etiquetados entre los primeros 100 multiplicados por la fracción que se supone económicamente recuperable. Un valor fraccionario es una esperanza. FLAG es una etiqueta del dataset histórico SGCC de China. No hay observaciones de inspección, recuperación o cobro en esta simulación. Se supone una visita por suministro priorizado y ninguna recuperación atribuible a los restantes suministros. El ingreso valora la energía recuperada al precio supuesto; el costo comprende únicamente las visitas.

## Supuestos ilustrativos

| Escenario | Fracción recuperable | kWh/día por caso recuperable | Horizonte | kWh por caso en el horizonte | S/ por kWh | S/ por visita |
|---|---:|---:|---:|---:|---:|---:|
| Conservador | 50 % | 1 | 180 días | 180 | 0,78 | 150 |
| Base | 75 % | 2 | 180 días | 360 | 0,78 | 120 |
| Optimista | 100 % | 3 | 180 días | 540 | 0,78 | 90 |

El [simulador del proyecto](../../index.html) aporta el horizonte de 180 días y los valores ilustrativos de S/ 0,78 por kWh y S/ 120 por visita. Se fija el mismo precio en los tres escenarios para comparar cambios de recuperación y logística. Los extremos del costo son ±25 % respecto del base. Los niveles 1–3 kWh diarios y 50–100 % de conversión son hipótesis de sensibilidad elegidas para esta simulación. La energía por caso ya incluye los 180 días y se cuenta una vez. Tarifa, costos, energía y conversión requieren contraste con información local antes de aplicarse a Perú.

## Comparación del beneficio neto

Al citar o exportar la tabla, identifíquela como **simulación económica a 180 días**. En el CSV, energía, ingreso, costos, beneficio y ventaja son proyecciones. La tarifa y el costo por visita proceden de la demostración del panel y carecen de fuente externa verificada. También requieren validación local las hipótesis sobre volumen y fracción recuperables.

Los recuentos proceden de una evaluación retrospectiva. El [protocolo de etapa 4](../evaluacion_ranking/README.md) documenta una consulta previa de test al umbral 0,65. En la regla de caída hay un empate que cruza el puesto 100; el recuento de dos positivos corresponde al desempate por CONS_NO ascendente. Estas condiciones limitan la interpretación prospectiva de la ventaja simulada.

Cada bloque representa aproximadamente S/ 1 000. A la izquierda del eje se muestran pérdidas. La [tabla reproducible](resultados.csv) contiene importes completos y la diferencia LightGBM menos caída por escenario.

~~~text
                               0
Conservador  LightGBM     ██████████│                    −10 437,00
             Caída   ███████████████│                    −14 859,60
Base         LightGBM               │██                   +1 689,00
             Caída      ████████████│                    −11 578,80
Optimista    LightGBM               │██████████████████  +18 378,00
             Caída          ████████│                     −8 157,60
~~~

## Arquitectura propuesta y decisión humana

~~~mermaid
flowchart LR
    A[Medidor] --> B[Histórico de lecturas por suministro]
    B --> C[API valida ID, calendario y ausencias]
    C --> D[Transformaciones guardadas y LightGBM]
    D --> E[Ranking con cupo]
    E --> F[Panel con curva y huecos]
    F --> G[Analista revisa y decide si solicita visita]
~~~

La arquitectura conecta el [informe de integración](../integracion_y_pruebas/INFORME_INTEGRACION.md) con el criterio de viabilidad del plan del curso (no incluido en esta copia pública). Las series sin lecturas se excluyen y los huecos se muestran al analista para evitar decisiones basadas en curvas inventadas. La decisión de visitar requiere revisión humana. Para extrapolar a una distribuidora se propone un piloto local que registre visitas, costos, energía y cobros con seguimiento de 180 días. La simulación comparativa utiliza las métricas agregadas por fuera de ese flujo.

## Reproducción

Desde la carpeta que contiene ElectroShield, con Python 3.12 y su biblioteca estándar:

~~~powershell
python -B ElectroShield/impacto_y_arquitectura/simular.py
~~~

El comando regenera únicamente resultados.csv de esta etapa. En cada escenario el costo de las 100 visitas es idéntico entre estrategias; por ello la ventaja económica equivale a 63 positivos adicionales × fracción recuperable × kWh por caso × tarifa.
