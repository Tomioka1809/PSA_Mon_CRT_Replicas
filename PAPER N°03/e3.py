import time
import matplotlib.pyplot as plt
from keys import generate_rsa_crt_keys
from blinding import apply_blinding
from sliding_window import sliding_window_exp

def experiment_e3(n_bits=1024, num_keys=50, exec_per_key=100):
    print("--- Experimento E3: Análisis de Rendimiento ---")
    b_values = [32, 64, 128]
    w = 5
    
    mult_counts = {b: [] for b in b_values}
    times = {b: 0.0 for b in b_values}
    
    c = 2 # Base arbitraria
    
    print(f"Usando N={n_bits} bits (subexponente ~{n_bits//2} bits), {num_keys} claves, {exec_per_key} exponenciaciones por clave.")
    
    for _ in range(num_keys):
        keys = generate_rsa_crt_keys(n_bits)
        
        for b in b_values:
            start_time = time.time()
            for _ in range(exec_per_key):
                # Aplicamos nueva máscara cada vez
                Dp, Dq, rp, rq = apply_blinding(keys['dp'], keys['dq'], keys['p'], keys['q'], b)
                
                # Solo contamos operaciones para Dp
                m, seq, mults = sliding_window_exp(c, keys['p'], Dp, w)
                
                m_count = seq.count('M')
                mult_counts[b].append(m_count)
                
            times[b] += (time.time() - start_time)
            
    # Estadísticas y validación con los valores esperados del paper
    for b in b_values:
        avg_mults = sum(mult_counts[b]) / len(mult_counts[b])
        # Squarings promedio (longitud del exponente cegado)
        l_avg = (n_bits // 2) + b
        # Precomputaciones para w=5: 2^(w-1) - 1 = 15
        total_mults = avg_mults + l_avg + 15
        
        print(f"\nResultados para b={b}:")
        print(f"  - Multiplicaciones promedio (bucle): {avg_mults:.1f}")
        print(f"  - Multiplicaciones totales estimadas (sq + pre + M): {total_mults:.1f}")
        print(f"  - Tiempo total ({num_keys*exec_per_key} execs): {times[b]:.4f} s")
        
    # Calcular reducción respecto a b=128
    base_mults = sum(mult_counts[128]) / len(mult_counts[128]) + (n_bits//2) + 128 + 15
    base_time = times[128]
    print("\nReducción respecto a b=128:")
    for b in [32, 64]:
        b_mults = sum(mult_counts[b]) / len(mult_counts[b]) + (n_bits//2) + b + 15
        red_mults = 100 * (1 - b_mults / base_mults)
        red_time = 100 * (1 - times[b] / base_time)
        print(f"  b={b}: ~{red_mults:.1f}% menos multiplicaciones totales, ~{red_time:.1f}% menos tiempo.")

    # Generar Histograma
    plt.figure(figsize=(10, 6))
    for b in b_values:
        # Definir bins discretos para que el histograma se vea bien
        bins = range(min(mult_counts[b]), max(mult_counts[b]) + 2, 1)
        plt.hist(mult_counts[b], bins=bins, alpha=0.6, label=f'b={b} bits', align='left')
        
    plt.title('Distribución de Multiplicaciones en Bucle Principal (w=5)')
    plt.xlabel('Número de Multiplicaciones (M)')
    plt.ylabel('Frecuencia')
    plt.legend()
    plt.grid(axis='y', alpha=0.75)
    plt.savefig('figura_3_replica.png')
    print("\nHistograma guardado como 'figura_3_replica.png'")

if __name__ == "__main__":
    experiment_e3()
