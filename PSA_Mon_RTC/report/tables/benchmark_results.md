# Benchmark Results

This report presents the wall time and modular operations benchmarking of the five modular exponentiation implementations.

## 100 Trials Results

| Variant            |   Trials |   Mean Time (ms) |   StdDev Time (ms) |   Avg Squares |   Avg Mults |   Avg Weighted Squares |   Avg Weighted Mults |   Avg Total Weighted Ops |
|:-------------------|---------:|-----------------:|-------------------:|--------------:|------------:|-----------------------:|---------------------:|-------------------------:|
| RtL                |      100 |            5.915 |              0.212 |          2044 |        1001 |                   2044 |                 1001 |                     3045 |
| PPE                |      100 |            6.403 |              0.543 |          2043 |        1001 |                   2043 |                 1001 |                     3044 |
| PSA                |      100 |            6.335 |              0.274 |          2043 |        1001 |                   2043 |                 1001 |                     3044 |
| PSA-Montgomery     |      100 |            8.434 |              0.33  |          2043 |        1001 |                   2043 |                 1001 |                     3044 |
| PSA-Montgomery-CRT |      100 |            4.417 |              0.144 |          2044 |         988 |                    511 |                  247 |                      758 |

## 1000 Trials Results

| Variant            |   Trials |   Mean Time (ms) |   StdDev Time (ms) |   Avg Squares |   Avg Mults |   Avg Weighted Squares |   Avg Weighted Mults |   Avg Total Weighted Ops |
|:-------------------|---------:|-----------------:|-------------------:|--------------:|------------:|-----------------------:|---------------------:|-------------------------:|
| RtL                |     1000 |            6.196 |              0.473 |          2044 |        1001 |                   2044 |                 1001 |                     3045 |
| PPE                |     1000 |            6.402 |              0.633 |          2043 |        1001 |                   2043 |                 1001 |                     3044 |
| PSA                |     1000 |            6.298 |              0.242 |          2043 |        1001 |                   2043 |                 1001 |                     3044 |
| PSA-Montgomery     |     1000 |            8.358 |              0.248 |          2043 |        1001 |                   2043 |                 1001 |                     3044 |
| PSA-Montgomery-CRT |     1000 |            4.502 |              0.211 |          2044 |         988 |                    511 |                  247 |                      758 |

**Speedup in 1000 trials (PSA Standard / PSA-Montgomery-CRT)**: 1.40x
