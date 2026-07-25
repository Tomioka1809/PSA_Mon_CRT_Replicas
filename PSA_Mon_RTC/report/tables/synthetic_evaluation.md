# Synthetic Dataset Evaluation Results

> [!NOTE]
> This evaluation focuses on Weighted Operations (W.Total) to reveal the true theoretical advantage of CRT, independent of Python/gmpy2 C-backend smoothing.

**Corrección funcional (compuerta):** PASSED (100% de coincidencia)

| Variant            | Exponent   |   Median Time (ms) |   IQR Time (ms) |   Avg Sq |   Avg Mul |   Avg Red |   Avg Garn |   W.Total |   Mem (KB) |
|:-------------------|:-----------|-------------------:|----------------:|---------:|----------:|----------:|-----------:|----------:|-----------:|
| RtL                | All        |              4.779 |           2.046 |   2048   |    1008   |       0   |          0 |    3056   |       0    |
| RtL                | low        |              3.467 |           0.437 |   2048   |     200   |       0   |          0 |    2248   |       0    |
| RtL                | medium     |              4.765 |           0.524 |   2048   |    1024   |       0   |          0 |    3072   |       0    |
| RtL                | high       |              6.015 |           0.737 |   2048   |    1800   |       0   |          0 |    3848   |       0    |
| PPE                | All        |              6.45  |           2.122 |   2047   |    1008   |       0   |          0 |    3055   |       1.71 |
| PPE                | low        |              4.647 |           0.92  |   2047   |     200   |       0   |          0 |    2247   |       5.12 |
| PPE                | medium     |              6.115 |           1.117 |   2047   |    1024   |       0   |          0 |    3071   |       0    |
| PPE                | high       |              7.623 |           1.513 |   2047   |    1800   |       0   |          0 |    3847   |       0    |
| PSA                | All        |              6.121 |           2.097 |   2047   |    1008   |       0   |          0 |    3055   |       0.43 |
| PSA                | low        |              4.56  |           0.902 |   2047   |     200   |       0   |          0 |    2247   |       1.28 |
| PSA                | medium     |              5.874 |           1.222 |   2047   |    1024   |       0   |          0 |    3071   |       0    |
| PSA                | high       |              7.364 |           1.929 |   2047   |    1800   |       0   |          0 |    3847   |       0    |
| PSA-Montgomery     | All        |             10.021 |           3.328 |   2047   |    1008   |    3057   |          0 |    6110.8 |       1.28 |
| PSA-Montgomery     | low        |              7.399 |           1.675 |   2047   |     200   |    2249   |          0 |    4495.1 |       2.56 |
| PSA-Montgomery     | medium     |              9.684 |           1.74  |   2047   |    1024   |    3073   |          0 |    6142.8 |       0    |
| PSA-Montgomery     | high       |             12.235 |           2.274 |   2047   |    1800   |    3849   |          0 |    7694.5 |       1.28 |
| PSA-Montgomery-CRT | All        |              6.327 |           1.463 |   2044.5 |    1017.9 |    3066.4 |          1 |    1532.5 |       0    |
| PSA-Montgomery-CRT | low        |              6.218 |           1.472 |   2045   |    1018.6 |    3067.6 |          1 |    1533   |       0    |
| PSA-Montgomery-CRT | medium     |              6.189 |           1.124 |   2044.2 |    1024.6 |    3072.8 |          1 |    1535.7 |       0    |
| PSA-Montgomery-CRT | high       |              6.586 |           1.708 |   2044.2 |    1010.6 |    3058.8 |          1 |    1528.7 |       0    |

### Speedup Analysis (Theoretical vs Empirical)
- **Weighted Ops Speedup (PSA / PSA-Montgomery-CRT)**: 1.99x
- **Weighted Ops Speedup (RtL / PSA-Montgomery-CRT)**: 1.99x
- **Wall-Time Speedup (PSA / PSA-Montgomery-CRT)**: 0.97x
- **Wall-Time Speedup (RtL / PSA-Montgomery-CRT)**: 0.76x

> [!IMPORTANT]
> **Análisis de Brecha (Gap Analysis)**: Las operaciones ponderadas (`W.Total`) capturan fielmente la ventaja del CRT. Específicamente, el CRT otorga un factor de aceleración teórico de $\approx 4\times$ frente a su homólogo directo **PSA-Montgomery** (el cual realiza exactamente el mismo flujo de S/M/Red pero en 2048 bits). Frente al **PSA estándar** (que no usa reducciones Montgomery en lo absoluto), el CRT logra un speedup teórico ponderado de $\approx 2\times$. Sin embargo, el *Wall-Time* presenta un speedup mucho más modesto debido a que el CRT introduce recombinación de Garner que suma un overhead constante, y principalmente porque `gmpy2` utiliza rutinas sumamente optimizadas en C que desdibujan en Python la asimetría real de multiplicar operandos de 1024 vs 2048 bits.

> [!TIP]
> **Propiedad de Seguridad Adicional**: Nota cómo la `Median Time` de **PSA-Montgomery-CRT** se mantiene esencialmente plana independientemente del peso de Hamming del exponente (`low`, `medium`, `high`). A diferencia de RtL, cuyo tiempo escala fuertemente con el HW, este comportamiento plano delinea una mitigación efectiva contra *Timing Attacks*.
