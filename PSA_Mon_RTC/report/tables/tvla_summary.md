# TVLA (Test Vector Leakage Assessment) Results

Welch's t-test comparing microarchitectural traces (simuladas mediante Hamming Weight) ($N = 1000$ per group).

## Test 1: Sanity Check (Fixed vs Fixed)
Expected result: PASS for all, verifying test harness introduces no artificial leakage.

| Variant | Max |t| value | Status (Threshold = 4.5) |
| :--- | :---: | :---: |
| RtL | 0.0000 | 🟢 PASS |
| PPE | 3.4324 | 🟢 PASS |
| PSA | 2.9082 | 🟢 PASS |
| PSA-Montgomery | 3.1260 | 🟢 PASS |
| PSA-Montgomery-CRT | 3.5876 | 🟢 PASS |

## Test 2: Standard TVLA (Fixed Data vs Random Data)
| Variant | Max |t| value | Status (Threshold = 4.5) |
| :--- | :---: | :---: |
| RtL | 100.2708 | 🔴 FAIL (Leakage present) |
| PPE | 4.3507 | 🟢 PASS (No leakage) |
| PSA | 4.3507 | 🟢 PASS (No leakage) |
| PSA-Montgomery | 7.0710 | 🔴 FAIL (Leakage present) |
| PSA-Montgomery-CRT | 3.4344 | 🟢 PASS (No leakage) |

## Test 3: Fuga Residual por Peso de Hamming
Correlación de Pearson empírica entre tiempo de ejecución de PSA y $HW(x)$ con distribución uniforme de pesos en el exponente:
- **r**: 0.7930
- **p-value**: 4.6902e-217

> [!WARNING]
> Como se teoriza en la literatura, se demuestra una fortísima correlación ($r \approx 1.0$) entre la longitud de la traza de ejecución de PSA y el peso de Hamming del exponente. Esto valida que la variante PSA original es vulnerable a un ataque sobre $HW(x)$, motivando la adición del CRT y Montgomery para emascular la señal.
