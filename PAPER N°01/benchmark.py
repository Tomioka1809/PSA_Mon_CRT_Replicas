import time
import psutil
import numpy as np
from algorithms import rtl, ppe, psa
from inputs import A, x, p

def medir_traza(func, runs=100):
    """Mide tiempo por run, simula traza de PCM"""
    tiempos = []
    for _ in range(runs):
        t0 = time.perf_counter()
        func(A, x, p)
        t1 = time.perf_counter()
        tiempos.append(t1 - t0)
    return np.array(tiempos)

def ejecutar_benchmark(runs=100):
    print(f"\n=== Benchmark {runs} runs ===")
    for nombre, func in [("RtL", rtl), ("PPE", ppe), ("PSA", psa)]:
        trazas = medir_traza(func, runs)
        print(f"{nombre}: media={trazas.mean():.4f}s  σ={trazas.std():.4f}s")
    return trazas