# Synthetic Dataset Evaluation Results

> [!NOTE]
> This evaluation focuses on Weighted Operations (W.Total) to reveal the true theoretical advantage of CRT, independent of Python/gmpy2 C-backend smoothing.

**Corrección funcional (compuerta):** PASSED (100% de coincidencia)

| Variant            | Exponent   |   Median Time (ms) |   IQR Time (ms) |   Avg Sq |   Avg Mul |   Avg Red |   Avg Garn |   W.Total |   Mem (KB) |
|:-------------------|:-----------|-------------------:|----------------:|---------:|----------:|----------:|-----------:|----------:|-----------:|
| RtL                | All        |              6.357 |           2.803 |   2048   |    1008   |       0   |          0 |    3056   |       0.2  |
| RtL                | low        |              4.619 |           0.299 |   2048   |     200   |       0   |          0 |    2248   |       0.6  |
| RtL                | medium     |              6.357 |           0.645 |   2048   |    1024   |       0   |          0 |    3072   |       0    |
| RtL                | high       |              7.77  |           0.652 |   2048   |    1800   |       0   |          0 |    3848   |       0    |
| PPE                | All        |              7.316 |           2.849 |   2047   |    1008   |       0   |          0 |    3055   |       1.87 |
| PPE                | low        |              5.383 |           0.491 |   2047   |     200   |       0   |          0 |    2247   |       5.2  |
| PPE                | medium     |              7.316 |           0.901 |   2047   |    1024   |       0   |          0 |    3071   |       0.16 |
| PPE                | high       |              8.62  |           0.718 |   2047   |    1800   |       0   |          0 |    3847   |       0.24 |
| PSA                | All        |              7.332 |           3.08  |   2047   |    1008   |       0   |          0 |    3055   |       2.72 |
| PSA                | low        |              5.311 |           0.343 |   2047   |     200   |       0   |          0 |    2247   |       3.24 |
| PSA                | medium     |              7.332 |           1.098 |   2047   |    1024   |       0   |          0 |    3071   |       2.44 |
| PSA                | high       |              8.748 |           0.825 |   2047   |    1800   |       0   |          0 |    3847   |       2.48 |
| PSA-Montgomery     | All        |             11.582 |           5.052 |   2047   |    1008   |    3057   |          0 |    6110.8 |       1.12 |
| PSA-Montgomery     | low        |              8.222 |           0.382 |   2047   |     200   |    2249   |          0 |    4495.1 |       1.2  |
| PSA-Montgomery     | medium     |             11.582 |           0.967 |   2047   |    1024   |    3073   |          0 |    6142.8 |       1.24 |
| PSA-Montgomery     | high       |             13.785 |           1.32  |   2047   |    1800   |    3849   |          0 |    7694.5 |       0.92 |
| PSA-Montgomery-CRT | All        |              6.335 |           0.722 |   2044.5 |    1017.9 |    3066.4 |          1 |    1532.5 |       0.01 |
| PSA-Montgomery-CRT | low        |              6.293 |           0.404 |   2045   |    1018.6 |    3067.6 |          1 |    1533   |       0.04 |
| PSA-Montgomery-CRT | medium     |              6.522 |           1.088 |   2044.2 |    1024.6 |    3072.8 |          1 |    1535.7 |       0    |
| PSA-Montgomery-CRT | high       |              6.255 |           0.757 |   2044.2 |    1010.6 |    3058.8 |          1 |    1528.7 |       0    |

### Speedup Analysis (Theoretical vs Empirical)
- **Weighted Ops Speedup (PSA / PSA-Montgomery-CRT)**: 1.99x
- **Weighted Ops Speedup (RtL / PSA-Montgomery-CRT)**: 1.99x
- **Wall-Time Speedup (PSA / PSA-Montgomery-CRT)**: 1.16x
- **Wall-Time Speedup (RtL / PSA-Montgomery-CRT)**: 1.00x

> [!IMPORTANT]
> **Análisis de Brecha (Gap Analysis)**: Las operaciones ponderadas (`W.Total`) capturan fielmente la ventaja del CRT. Específicamente, el CRT otorga un factor de aceleración teórico de $\approx 4\times$ frente a su homólogo directo **PSA-Montgomery** (el cual realiza exactamente el mismo flujo de S/M/Red pero en 2048 bits). Frente al **PSA estándar** (que no usa reducciones Montgomery en lo absoluto), el CRT logra un speedup teórico ponderado de $\approx 2\times$. Sin embargo, el *Wall-Time* presenta un speedup mucho más modesto debido a que el CRT introduce recombinación de Garner que suma un overhead constante, y principalmente porque `gmpy2` utiliza rutinas sumamente optimizadas en C que desdibujan en Python la asimetría real de multiplicar operandos de 1024 vs 2048 bits.

> [!TIP]
> **Propiedad de Seguridad Adicional**: Nota cómo la `Median Time` de **PSA-Montgomery-CRT** se mantiene esencialmente plana independientemente del peso de Hamming del exponente (`low`, `medium`, `high`). A diferencia de RtL, cuyo tiempo escala fuertemente con el HW, este comportamiento plano delinea una mitigación efectiva contra *Timing Attacks*.
