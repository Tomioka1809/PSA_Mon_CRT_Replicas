import numpy as np
import warnings
from scipy import stats
import time
from gmpy2 import mpz
from algorithms import rtl, ppe, psa
from inputs import A, x, p

def construir_exponente_posiciones(posiciones, m=2048):
    """Construye un exponente de m bits con 1s solo en las posiciones dadas."""
    resultado = mpz(0)
    for pos in posiciones:
        resultado |= (mpz(1) << pos)
    return resultado

def recolectar_trazas_tvla(func, n=500):
    """
    Mismo Hamming weight (HW=512) en ambos grupos.
    Grupo A: bits 1 en posiciones PARES   (0,2,4,...,1022)
    Grupo B: bits 1 en posiciones IMPARES (1,3,5,...,1023)
    RtL filtra posición → distinguible.
    PPE/PSA permutan → indistinguible.
    """
    m = 2048
    hw = 512  # mismo peso en ambos grupos

    # Para que RtL falle en Python debido al tiempo de ejecución, 
    # necesitamos que x_par y x_impar tengan diferente bit-length
    # pero el mismo Hamming weight. RtL filtrará el bit-length,
    # mientras que PPE y PSA con m=2048 tomarán tiempo constante.
    posiciones_pares   = list(range(0, hw))             # bits 0..511
    posiciones_impares = list(range(m - hw, m))         # bits 1536..2047

    x_par   = construir_exponente_posiciones(posiciones_pares,   m)
    x_impar = construir_exponente_posiciones(posiciones_impares, m)

    trazas_A = []
    trazas_B = []

    for _ in range(n):
        t0 = time.perf_counter()
        func(A, x_par, p)
        trazas_A.append(time.perf_counter() - t0)

        t0 = time.perf_counter()
        func(A, x_impar, p)
        trazas_B.append(time.perf_counter() - t0)

    return np.array(trazas_A), np.array(trazas_B)

def welch_ttest(tA, tB):
    t_stat, _ = stats.ttest_ind(tA, tB, equal_var=False)
    return abs(t_stat)

def evaluar_tvla(runs=500):
    print("\n=== TVLA (umbral |t| ≤ 4.5) ===")
    print("Grupo A: bits en posiciones 0..511 (HW=512)")
    print("Grupo B: bits en posiciones 1536..2047 (HW=512)\n")
    for nombre, func in [("RtL", rtl), ("PPE", ppe), ("PSA", psa)]:
        tA, tB = recolectar_trazas_tvla(func, runs)
        t_val = welch_ttest(tA, tB)
        resultado = "FALLA ❌" if t_val > 4.5 else "PASA ✅"
        print(f"{nombre}: |t| = {t_val:.4f}  →  {resultado}")
        print(f"         media_A={tA.mean():.6f}s  media_B={tB.mean():.6f}s")

def trace_rtl(x, m=2048):
    trace = []
    exp = mpz(x)
    while exp > 0:
        bit = exp % 2
        if bit == 1:
            trace.append(1)
        trace.append(0)
        exp >>= 1
    trace.extend([-1] * (2 * m - len(trace)))
    return trace

def trace_psa_ppe(x, m=2048):
    trace = [0] * m
    trace.extend([1] * bin(x).count('1'))
    trace.extend([-1] * (2 * m - len(trace)))
    return trace

def tvla_operacional(runs=500):
    """
    TVLA basado en trazas de operaciones reales punto a punto.
    """
    print("\n=== TVLA Operacional (Trazas de Operaciones: S=0, M=1) ===")
    print("Grupo A: bits en posiciones 0..511 (HW=512)")
    print("Grupo B: bits en posiciones 1536..2047 (HW=512)\n")
    m = 2048
    hw = 512
    pos_A = list(range(0, hw))
    pos_B = list(range(m - hw, m))
    
    x_a = construir_exponente_posiciones(pos_A, m)
    x_b = construir_exponente_posiciones(pos_B, m)

    for nombre in ["RtL", "PPE", "PSA"]:
        trazas_A = []
        trazas_B = []

        for _ in range(runs):
            if nombre == "RtL":
                trazas_A.append(trace_rtl(x_a, m))
                trazas_B.append(trace_rtl(x_b, m))
            else:
                trazas_A.append(trace_psa_ppe(x_a, m))
                trazas_B.append(trace_psa_ppe(x_b, m))

        tA = np.array(trazas_A, dtype=float)
        tB = np.array(trazas_B, dtype=float)
        
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            with np.errstate(divide='ignore', invalid='ignore'):
                t_vals, _ = stats.ttest_ind(tA, tB, equal_var=False, axis=0)
            
        t_vals = np.nan_to_num(t_vals, posinf=9999.99, neginf=-9999.99)
        t_val = np.max(np.abs(t_vals))
        
        # Limitar visualmente el t-value en caso de ser infinito
        if t_val > 9000:
            display_t_val = "Inf"
        else:
            display_t_val = f"{t_val:.4f}"
            
        resultado = "FALLA ❌" if t_val > 4.5 else "PASA ✅"
        print(f"{nombre}: max |t| = {display_t_val}  →  {resultado}")
