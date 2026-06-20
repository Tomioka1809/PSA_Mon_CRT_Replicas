from keys import generate_rsa_crt_keys
from sliding_window import sliding_window_exp
from reversing import reversing_van_vredendaal
from blinding import apply_blinding
import math

def experiment_e4(n_bits=256, Z=2000, nu=10, w=5):
    print("--- Experimento E4: Estimación de Complejidad (Fracción Continua) ---")
    
    keys = generate_rsa_crt_keys(n_bits)
    p, q, dp = keys['p'], keys['q'], keys['dp']
    
    b_values = [8, 16]
    recovery_rate = 0.419 # Valor teórico para w=5
    
    for b in b_values:
        top_k = 2 * b - 2
        print(f"\nPara b={b} (top {top_k} bits):")
        
        # 1. Ingenuo (Trazas aleatorias)
        b_bar_naive = (1 - recovery_rate) * top_k
        comp_naive = ((2**b_bar_naive) * nu)**3 / 6
        print(f"  [Ingenuo] b_bar esperado: {b_bar_naive:.2f} bits inciertos")
        print(f"  [Ingenuo] Expansiones esperadas: 2^{math.log2(comp_naive):.1f}")
        
        # 2. Selección de las mejores nu entre Z
        x_counts = []
        for _ in range(Z):
            Dp, _, _, _ = apply_blinding(dp, keys['dq'], p, q, b)
            _, seq, _ = sliding_window_exp(2, p, Dp, w)
            d_prime = reversing_van_vredendaal(seq, w)
            
            # Contar 'x' en los top_k bits MSB
            top_part = d_prime[:top_k]
            x_counts.append(top_part.count('x'))
            
        x_counts.sort()
        best_nu_x = x_counts[:nu]
        b_bar_best = sum(best_nu_x) / nu
        
        comp_best = ((2**b_bar_best) * nu)**3 / 6
        print(f"  [Z={Z}, nu={nu}] b_bar empírico: {b_bar_best:.2f} bits inciertos")
        if comp_best > 1:
            print(f"  [Z={Z}, nu={nu}] Expansiones esperadas: 2^{math.log2(comp_best):.1f}")
        else:
            print(f"  [Z={Z}, nu={nu}] Expansiones esperadas: ~0")

if __name__ == "__main__":
    experiment_e4()
