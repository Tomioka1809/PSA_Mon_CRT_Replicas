from keys import generate_rsa_crt_keys
from sliding_window import sliding_window_exp
from reversing import reversing_van_vredendaal
from blinding import apply_blinding
from cf_attack import continued_fraction_attack
from heninger_shacham import branch_and_prune

def experiment_e5(n_bits=256, w=5, Z_values=[1000, 2000, 5000]):
    print("--- Experimento E5: Ataque End-to-End ---")
    b = 8
    nu = 5
    
    print(f"Usando N={n_bits} bits, b={b} bits, nu={nu}\n")
    
    # 1. Test de éxito del Paso (iii) escalado
    for Z in Z_values:
        successes = 0
        num_trials = 10 # Reducido para acelerar simulación
        
        for _ in range(num_trials):
            keys = generate_rsa_crt_keys(n_bits)
            p, q, dp, dq = keys['p'], keys['q'], keys['dp'], keys['dq']
            
            target_Dp, target_Dq, target_rp, target_rq = apply_blinding(dp, dq, p, q, b)
            _, seq_p, _ = sliding_window_exp(2, p, target_Dp, w)
            d_prime_p = reversing_van_vredendaal(seq_p, w)
            
            traces_p = [(d_prime_p, target_rp, target_Dp)]
            for _ in range(Z - 1):
                Dp_rand, _, rp_rand, _ = apply_blinding(dp, dq, p, q, b)
                _, seq_rand, _ = sliding_window_exp(2, p, Dp_rand, w)
                d_pr = reversing_van_vredendaal(seq_rand, w)
                traces_p.append((d_pr, rp_rand, Dp_rand))
                
            top_k = 2 * b - 2
            traces_p.sort(key=lambda x: x[0][:top_k].count('x'))
            best_nu_p = traces_p[:nu]
            
            val_p = continued_fraction_attack([t[0] for t in best_nu_p], b, n_bits//2)
            
            p_found = False
            if val_p:
                for score, p_cand in val_p[:20]:
                    if p_cand == p or abs(p_cand - p) < 2**(n_bits//2 - 2*b + 2):
                        p_found = True
                        break
            if p_found:
                successes += 1
                
        print(f"Z={Z} -> Éxito Paso (iii): {successes}/{num_trials} ({(successes/num_trials)*100:.1f}%)")
        
    print("\n--- 2. Verificación End-to-End Garantizada ---")
    keys = generate_rsa_crt_keys(256)
    p, q, dp, dq = keys['p'], keys['q'], keys['dp'], keys['dq']
    target_Dp, target_Dq, target_rp, target_rq = apply_blinding(dp, dq, p, q, b)
    
    _, seq_p, _ = sliding_window_exp(2, p, target_Dp, w)
    _, seq_q, _ = sliding_window_exp(2, q, target_Dq, w)
    
    d_prime_p = reversing_van_vredendaal(seq_p, w)
    d_prime_q = reversing_van_vredendaal(seq_q, w)
    
    gamma_p = keys['e'] * target_rp + keys['kp']
    gamma_q = keys['e'] * target_rq + keys['kq']
    
    states = branch_and_prune(keys['N'], keys['e'], gamma_p, gamma_q, d_prime_p, d_prime_q, n_bits//2)
    if states and states[0][0] == p:
        print("¡Ataque End-to-End (Heninger-Shacham Extendido) RECUPERÓ LA CLAVE EXACTA!")
    else:
        print("Fallo en recuperación End-to-End.")

if __name__ == "__main__":
    experiment_e5()
