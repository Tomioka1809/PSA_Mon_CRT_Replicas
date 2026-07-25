# Benchmark Results

This report presents the wall time and modular operations benchmarking of the five modular exponentiation implementations.

## 100 Trials Results

| Variant            |   Trials |   Mean Time (ms) |   StdDev Time (ms) |   Avg Squares |   Avg Mults |   Avg Weighted Squares |   Avg Weighted Mults |   Avg Total Weighted Ops |
|:-------------------|---------:|-----------------:|-------------------:|--------------:|------------:|-----------------------:|---------------------:|-------------------------:|
| RtL                |      100 |            4.84  |              0.365 |          2044 |        1001 |                   2044 |             1001     |                  3045    |
| PPE                |      100 |            6.145 |              0.872 |          2043 |        1001 |                   2043 |             1001     |                  3044    |
| PSA                |      100 |            6.185 |              0.855 |          2043 |        1001 |                   2043 |              997.094 |                  3040.09 |
| PSA-Montgomery     |      100 |           11.146 |              1.603 |          2043 |        1001 |                   2043 |             1001     |                  6090    |
| PSA-Montgomery-CRT |      100 |            6.644 |              1.306 |          2044 |         988 |                    511 |              247     |                  1517.25 |

## 1000 Trials Results

| Variant            |   Trials |   Mean Time (ms) |   StdDev Time (ms) |   Avg Squares |   Avg Mults |   Avg Weighted Squares |   Avg Weighted Mults |   Avg Total Weighted Ops |
|:-------------------|---------:|-----------------:|-------------------:|--------------:|------------:|-----------------------:|---------------------:|-------------------------:|
| RtL                |     1000 |            4.772 |              0.304 |          2044 |        1001 |                   2044 |             1001     |                  3045    |
| PPE                |     1000 |            5.803 |              0.696 |          2043 |        1001 |                   2043 |             1001     |                  3044    |
| PSA                |     1000 |            6.611 |              1.288 |          2043 |        1001 |                   2043 |              997.094 |                  3040.09 |
| PSA-Montgomery     |     1000 |            9.539 |              0.985 |          2043 |        1001 |                   2043 |             1001     |                  6090    |
| PSA-Montgomery-CRT |     1000 |            6.226 |              0.88  |          2044 |         988 |                    511 |              247     |                  1517.25 |

**Speedup in 1000 trials (PSA Standard / PSA-Montgomery-CRT)**: 1.06x
