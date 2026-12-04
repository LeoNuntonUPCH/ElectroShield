# ElectroShield — etapa 2: perfil y particiones

Fuente local: `../data/sgcc_original.csv`. SHA-256: `99f8fd315626b1f729a9a03a97cb52ed097ab4d43e5771e21554c9e0c369b9b7`. Este perfil se realizó antes del modelado y no modificó el archivo original. El [repositorio de los autores](https://github.com/henryRDlab/ElectricityTheftDetection) solicita citar a Zheng et al., DOI 10.1109/TII.2017.2785963. El [artículo original](https://www.henrylab.net/wp-content/uploads/2018/01/ALL_TII-17-2030.pdf), figuras 1–2, muestra consumo en kWh y su sección V-A indica 3 615 casos señalados por SGCC como hurto. Un [estudio posterior](https://www.mdpi.com/2071-1050/14/20/13627) describe FLAG=0 como normal y FLAG=1 como hurto; el procedimiento y la fiabilidad de asignación individual no están detallados en estas fuentes. El repositorio no especifica licencia de redistribución: enlazar la fuente y mantener el CSV fuera de la publicación hasta aclarar sus condiciones.

## Diccionario

| Campo | Tipo observado o esperado | Significado y dudas |
|---|---|---|
| `CONS_NO` | Texto; se preserva como cadena | Identificador de suministro o cliente según su uso en el archivo. Confirmar alcance y procedencia del identificador. |
| `FLAG` | Texto categórico en el CSV, valores observados `0` y `1` | Etiqueta binaria usada como objetivo; un estudio posterior describe 0 como normal y 1 como hurto. El artículo original indica que SGCC señaló 3 615 casos, pero no detalla aquí el procedimiento de asignación ni su fiabilidad individual. |
| `AAAA/M/D` | Celdas numéricas o vacías | Serie diaria de consumo; las figuras 1–2 del artículo original muestran consumo en kWh. El tratamiento previo y la interpretación exacta de cada celda requieren confirmación adicional. |

## Perfil completo

- 42 372 filas, 42 372 identificadores únicos no vacíos; ninguno ausente ni duplicado. No se encontraron filas completas repetidas.
- `FLAG`: 0 = 38 757; 1 = 3 615. Ningún valor ausente o distinto de 0/1.
- 1 034 columnas de fechas, todas únicas. Periodo observado 2014-01-01 a 2016-10-31; falta del encabezado la fecha 2016-09-18. El intervalo tiene 1 035 días.
- Las fechas en el CSV no están en orden cronológico: hay 102 inversiones entre columnas adyacentes, por ejemplo `2014/1/10` precede a `2014/1/2`. Para curvas se ordenan fechas en memoria; el original no cambia.
- 43 812 648 celdas de lectura presentes en la estructura: 11 233 528 están vacías (25,6399 %). No se detectaron valores no numéricos no vacíos ni filas con distinto número de campos. La fecha ausente no se cuenta como columna de lecturas ni en el denominador.
- Curva 1: `[ID-RESERVADO]`, FLAG 1, 443 celdas vacías. Curva 2: `[ID-RESERVADO]`, FLAG 0, 730 celdas vacías. Son los primeros registros de cada clase en el archivo; no son representativos por definición. Las líneas se interrumpen y las marcas rojas indican celdas vacías o la fecha sin columna; no son ceros.

## Faltantes propuestos

Conservar ausentes y una máscara de observación. Inspeccionar extensión y ubicación de huecos antes de elegir una política y registrar exclusiones o abstenciones. Una interpolación limitada a huecos cortos podría aplicarse dentro de cada serie sin aprender de otros suministros, siempre que ambas lecturas vecinas estuvieran disponibles en el momento de decisión. Puede suavizar cambios reales, no resuelve extremos o huecos largos y usar una lectura posterior produciría fuga temporal. No se propone rellenar sin criterio con cero. Las fechas completamente ausentes requieren política específica; no son prueba de consumo cero.

Si se usa imputación basada en estadísticas de varias series, escalado, selección de características o cualquier parámetro compartido, ajustarlo solo en entrenamiento y aplicar los parámetros congelados a validación y prueba. Separar primero por identificador y respetar además el corte temporal que corresponda al uso previsto. El flujo de modelado finalmente implementado conserva los faltantes e imputa características indefinidas con medianas ajustadas en entrenamiento, como se documenta en el README.

## Partición reproducible

Semilla `42`. Para cada clase se ordenan los identificadores por SHA-256 de la cadena `42:CONS_NO`, con desempate por identificador; se asigna el 70 % a entrenamiento y el 15 % a validación (redondeo hacia abajo por clase); el resto va a prueba. Es una estratificación determinista por suministro, no una separación temporal. Se excluyen identificadores vacíos, etiquetas distintas de 0/1 y suministros con etiquetas contradictorias: en este archivo las tres exclusiones son cero. Identificadores repetidos con etiqueta consistente se asignarían una sola vez. La comprobación del script exige que cada identificador aparezca como máximo una vez entre grupos.

| Grupo | FLAG 0 | FLAG 1 | Total |
|---|---:|---:|---:|
| Entrenamiento | 27 129 | 2 530 | 29 659 |
| Validación | 5 813 | 542 | 6 355 |
| Prueba | 5 815 | 543 | 6 358 |

Las particiones son aproximadamente 70/15/15 % y conservan aproximadamente 8,53 % de FLAG 1 en cada grupo. Son listas locales de identificadores, no conjuntos de datos publicados. Proteger `particiones.csv` y el CSV original conforme a sus permisos de uso.

## Decisión: series totalmente vacías

El 2 de diciembre de 2026 se acordó excluir del modelado y de la evaluación los suministros sin ninguna lectura observada: no hay una curva individual que permita construir características propias y la imputación total usaría información de otros suministros. La exclusión ocurre después de validar el cruce con las particiones originales y antes de calcular características o ajustar medianas. Se preservan el CSV y `particiones.csv` originales; no se reasignan los suministros restantes. Verificar con el responsable de datos si los valores vacíos reflejan un problema de origen; no se ha comprobado su causa.

| CONS_NO | FLAG | Partición original | Motivo |
|---|---:|---|---|
| [ID-RESERVADO] | 1 | train | Sin lecturas observadas |
| [ID-RESERVADO] | 1 | train | Sin lecturas observadas |
| [ID-RESERVADO] | 0 | train | Sin lecturas observadas |
| [ID-RESERVADO] | 0 | validation | Sin lecturas observadas |
| [ID-RESERVADO] | 1 | test | Sin lecturas observadas |

| Grupo | Excluidos FLAG 0 / 1 | Restantes FLAG 0 | Restantes FLAG 1 | Restantes total |
|---|---:|---:|---:|---:|
| Entrenamiento | 1 / 2 | 27 128 | 2 528 | 29 656 |
| Validación | 1 / 0 | 5 812 | 542 | 6 354 |
| Prueba | 0 / 1 | 5 815 | 542 | 6 357 |
| Total | 2 / 3 | 38 755 | 3 612 | 42 367 |

`train_model.exclude_empty_series` registra la lista de exclusiones al iniciar el proceso y rechaza una exclusión que vacíe un grupo. La API implementada en la fase 5 excluye las series sin lecturas con el código `SIN_LECTURAS` y el panel muestra la exclusión.

## Reproducción

Desde la carpeta que contiene `ElectroShield`, con Node.js instalado (se utilizó v24.22.1):

```powershell
node ElectroShield/profile_data.js
```

El script lee el CSV completo, calcula SHA-256 y produce `perfil.json`, `particiones.csv`, `curva_1.svg` y `curva_2.svg` en esta carpeta. Sobrescribe esos cuatro productos al repetirse. No modifica el CSV original, no instala paquetes y no llama al código de entrenamiento. Los faltantes se identifican como campos vacíos; los valores no vacíos no numéricos se contabilizan por separado. La lectura admite campos CSV entrecomillados en una línea, pero no campos multilínea y falla explícitamente ante formato incompatible. `perfil.json` conserva cifras completas y las exclusiones.

El cargador actual de `train_model.py` ordena fechas, conserva lecturas faltantes y excluye las series sin observaciones antes del modelado. El perfil anterior describe el archivo original completo y las asignaciones originales, antes de esa exclusión.
