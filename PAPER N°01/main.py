from inputs import A, x, p
from algorithms import rtl, ppe, psa
from benchmark import medir_traza
from tvla import evaluar_tvla
from plots import graficar_trazas
import gmpy2

# 1. Verificar correctitud
ref = pow(int(A), int(x), int(p))
assert int(rtl(A, x, p)) == ref, "RtL falla"
assert int(ppe(A, x, p)) == ref, "PPE falla"
assert int(psa(A, x, p)) == ref, "PSA falla"
print("✅ Los 3 algoritmos producen el resultado correcto")

# 2. Benchmark 100 runs
for runs in [100, 1000]:
    trazas = {}
    for nombre, func in [("RtL", rtl), ("PPE", ppe), ("PSA", psa)]:
        trazas[nombre] = medir_traza(func, runs)
    graficar_trazas(trazas, f"Tiempo de ejecución — {runs} runs",
                    "Tiempo (s)", f"tiempo_{runs}runs.png")

# 3. TVLA
evaluar_tvla(runs=500)

# 4. TVLA Operacional
from tvla import tvla_operacional
tvla_operacional(runs=500)

# 5. Simulated Hardware Metrics
from hardware_sim import plot_synthetic_metrics
plot_synthetic_metrics()
