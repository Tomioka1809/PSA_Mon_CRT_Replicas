# Benchmark Results

This report presents the wall time and modular operations benchmarking of the five modular exponentiation implementations.

## 100 Trials Results

| Variant            |   Trials |   Mean Time (ms) |   StdDev Time (ms) |   Avg Squares |   Avg Mults |   Avg Weighted Squares |   Avg Weighted Mults |   Avg Total Weighted Ops |
|:-------------------|---------:|-----------------:|-------------------:|--------------:|------------:|-----------------------:|---------------------:|-------------------------:|
| RtL                |      100 |            5.904 |              0.206 |          2044 |        1001 |                   2044 |                 1001 |                  3045    |
| PPE                |      100 |            6.31  |              0.569 |          2043 |        1001 |                   2043 |                 1001 |                  3044    |
| PSA                |      100 |            6.299 |              0.221 |          2043 |        1001 |                   2043 |                 1001 |                  3044    |
| PSA-Montgomery     |      100 |            9.842 |              0.282 |          2043 |        1001 |                   2043 |                 1001 |                  6090    |
| PSA-Montgomery-CRT |      100 |            5.71  |              0.237 |          2044 |         988 |                    511 |                  247 |                  1517.25 |

## 1000 Trials Results

| Variant            |   Trials |   Mean Time (ms) |   StdDev Time (ms) |   Avg Squares |   Avg Mults |   Avg Weighted Squares |   Avg Weighted Mults |   Avg Total Weighted Ops |
|:-------------------|---------:|-----------------:|-------------------:|--------------:|------------:|-----------------------:|---------------------:|-------------------------:|
| RtL                |     1000 |            6.632 |              0.66  |          2044 |        1001 |                   2044 |                 1001 |                  3045    |
| PPE                |     1000 |            8.196 |              1.294 |          2043 |        1001 |                   2043 |                 1001 |                  3044    |
| PSA                |     1000 |            7.597 |              0.504 |          2043 |        1001 |                   2043 |                 1001 |                  3044    |
| PSA-Montgomery     |     1000 |           11.524 |              0.999 |          2043 |        1001 |                   2043 |                 1001 |                  6090    |
| PSA-Montgomery-CRT |     1000 |            6.995 |              0.78  |          2044 |         988 |                    511 |                  247 |                  1517.25 |

**Speedup in 1000 trials (PSA Standard / PSA-Montgomery-CRT)**: 1.09x
