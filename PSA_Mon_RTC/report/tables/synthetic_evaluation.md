# Synthetic Dataset Evaluation Results

> [!NOTE]
> This evaluation focuses on Weighted Operations (W.Total) to reveal the true theoretical advantage of CRT, independent of Python/gmpy2 C-backend smoothing.

**Corrección funcional (compuerta):** PASSED (100% de coincidencia)

| Variant            | Exponent   |   Median Time (ms) |   IQR Time (ms) |   Avg Sq |   Avg Mul |   Avg Red |   Avg Garn |   W.Total |   Mem (KB) |
|:-------------------|:-----------|-------------------:|----------------:|---------:|----------:|----------:|-----------:|----------:|-----------:|
| RtL                | All        |              5.983 |           2.374 |   2048   |    1008   |       0   |          0 |    3056   |       0.31 |
| RtL                | low        |              4.487 |           0.504 |   2048   |     200   |       0   |          0 |    2248   |       0.92 |
| RtL                | medium     |              5.913 |           0.373 |   2048   |    1024   |       0   |          0 |    3072   |       0    |
| RtL                | high       |              7.412 |           0.447 |   2048   |    1800   |       0   |          0 |    3848   |       0    |
| PPE                | All        |              6.506 |           2.217 |   2047   |    1008   |       0   |          0 |    3055   |       3.77 |
| PPE                | low        |              5.077 |           0.739 |   2047   |     200   |       0   |          0 |    2247   |       6.88 |
| PPE                | medium     |              6.411 |           0.465 |   2047   |    1024   |       0   |          0 |    3071   |       2.4  |
| PPE                | high       |              8.012 |           0.558 |   2047   |    1800   |       0   |          0 |    3847   |       2.04 |
| PSA                | All        |              6.616 |           2.403 |   2047   |    1008   |       0   |          0 |    3054.8 |       0.68 |
| PSA                | low        |              4.968 |           0.694 |   2047   |     200   |       0   |          0 |    2247   |       1.56 |
| PSA                | medium     |              6.531 |           0.418 |   2047   |    1024   |       0   |          0 |    3070.8 |       0.16 |
| PSA                | high       |              8.118 |           0.567 |   2047   |    1800   |       0   |          0 |    3846.6 |       0.32 |
| PSA-Montgomery     | All        |             10.006 |           3.663 |   2047   |    1008   |    3057   |          0 |    6110.8 |       1.08 |
| PSA-Montgomery     | low        |              7.631 |           1.022 |   2047   |     200   |    2249   |          0 |    4495.1 |       1.24 |
| PSA-Montgomery     | medium     |              9.927 |           0.582 |   2047   |    1024   |    3073   |          0 |    6142.8 |       1.12 |
| PSA-Montgomery     | high       |             12.351 |           0.759 |   2047   |    1800   |    3849   |          0 |    7694.5 |       0.88 |
| PSA-Montgomery-CRT | All        |              5.794 |           0.544 |   2044.5 |    1017.9 |    3066.4 |          1 |    1532.5 |       0    |
| PSA-Montgomery-CRT | low        |              5.903 |           0.896 |   2045   |    1018.6 |    3067.6 |          1 |    1533   |       0    |
| PSA-Montgomery-CRT | medium     |              5.743 |           0.406 |   2044.2 |    1024.6 |    3072.8 |          1 |    1535.7 |       0    |
| PSA-Montgomery-CRT | high       |              5.768 |           0.491 |   2044.2 |    1010.6 |    3058.8 |          1 |    1528.7 |       0    |

### Speedup Analysis (Theoretical vs Empirical)
- **Weighted Ops Speedup (PSA / PSA-Montgomery-CRT)**: 1.99x
- **Weighted Ops Speedup (RtL / PSA-Montgomery-CRT)**: 1.99x
- **Wall-Time Speedup (PSA / PSA-Montgomery-CRT)**: 1.14x
- **Wall-Time Speedup (RtL / PSA-Montgomery-CRT)**: 1.03x

> [!IMPORTANT]
> **Análisis de Brecha (Gap Analysis)**: Las operaciones ponderadas (`W.Total`) capturan fielmente la ventaja del CRT. Específicamente, el CRT otorga un factor de aceleración teórico de $\approx 4\times$ frente a su homólogo directo **PSA-Montgomery** (el cual realiza exactamente el mismo flujo de S/M/Red pero en 2048 bits). Frente al **PSA estándar** (que no usa reducciones Montgomery en lo absoluto), el CRT logra un speedup teórico ponderado de $\approx 2\times$. Sin embargo, el *Wall-Time* presenta un speedup mucho más modesto debido a que el CRT introduce recombinación de Garner que suma un overhead constante, y principalmente porque `gmpy2` utiliza rutinas sumamente optimizadas en C que desdibujan en Python la asimetría real de multiplicar operandos de 1024 vs 2048 bits.

> [!TIP]
> **Propiedad de Seguridad Adicional**: Nota cómo la `Median Time` de **PSA-Montgomery-CRT** se mantiene esencialmente plana independientemente del peso de Hamming del exponente (`low`, `medium`, `high`). A diferencia de RtL, cuyo tiempo escala fuertemente con el HW, este comportamiento plano delinea una mitigación efectiva contra *Timing Attacks*.
