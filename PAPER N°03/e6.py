from keys import generate_rsa_crt_keys
from sliding_window import sliding_window_exp
from reversing import reversing_van_vredendaal
from trace_noise import introduce_noise
from blinding import apply_blinding
import matplotlib.pyplot as plt

def experiment_e6(n_bits=256, w=5, num_keys=100):
    print("--- Experimento E6: Robustez a Errores de Clasificación ---")
    
    # Valores p_err en escala logarítmica según la figura del paper
    p_err_values = [0.0001, 0.0002, 0.0005, 0.001, 0.002, 0.005, 0.01]
    recovery_rates = []
    
    b = 32
    
    print(f"Evaluando {num_keys} trazas por probabilidad de error...")
    
    for p_err in p_err_values:
        total_bits = 0
        correct_bits = 0
        
        for _ in range(num_keys):
            keys = generate_rsa_crt_keys(n_bits)
            p, q, dp, dq = keys['p'], keys['q'], keys['dp'], keys['dq']
            
            Dp, _, _, _ = apply_blinding(dp, dq, p, q, b)
            _, seq, _ = sliding_window_exp(2, p, Dp, w)
            
            noisy_seq = introduce_noise(seq, p_err)
            d_prime = reversing_van_vredendaal(noisy_seq, w)
            
            Dp_bin = bin(Dp)[2:]
            
            min_len = min(len(Dp_bin), len(d_prime))
            total_bits += len(Dp_bin)
            
            for i in range(min_len):
                if d_prime[i] != 'x':
                    # Si el bit no es incierto, verificamos si es correcto
                    if d_prime[i] == Dp_bin[i]:
                        correct_bits += 1
                        
        rate = correct_bits / total_bits
        recovery_rates.append(rate * 100)
        print(f"p_err = {p_err:.4f} -> Tasa de Recuperación: {rate*100:.2f}%")
        
    plt.figure(figsize=(10, 6))
    plt.plot(p_err_values, recovery_rates, marker='o', linestyle='-', color='red', label='Algoritmo Clásico (van Vredendaal)')
    plt.xscale('log')
    plt.ylim(0, 50) # Max ~42% para w=5 sin error
    plt.title('Degradación de Tasa de Recuperación ante Errores (w=5)')
    plt.xlabel('Probabilidad de Error de Clasificación (p_err)')
    plt.ylabel('Tasa de Recuperación de Bits (%)')
    plt.grid(True, which="both", ls="--", alpha=0.5)
    plt.legend()
    plt.savefig('figura_5_replica.png')
    print("\nGráfica guardada como 'figura_5_replica.png'")

if __name__ == "__main__":
    experiment_e6()
