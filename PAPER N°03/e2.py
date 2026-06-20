from keys import generate_rsa_crt_keys
from sliding_window import sliding_window_exp
from reversing import reversing_van_vredendaal

def experiment_e2(num_keys=500, w_values=[4, 5]):
    print("--- Experimento E2: Tasa de recuperación de bits (Reversing) ---")
    
    for w in w_values:
        total_bits = 0
        recovered_bits = 0
        
        for _ in range(num_keys):
            keys = generate_rsa_crt_keys(n_bits=256)
            dp = keys['dp']
            
            c = 2
            m, seq, mults = sliding_window_exp(c, keys['N'], dp, w)
            
            d_prime = reversing_van_vredendaal(seq, w)
            
            l = len(bin(dp)[2:])
            assert len(d_prime) == l
            
            total_bits += l
            recovered_bits += sum(1 for bit in d_prime if bit != 'x')
            
        rate = (recovered_bits / total_bits) * 100
        expected = '49.8' if w == 4 else '41.9'
        print(f"w={w} -> Tasa de recuperación: {rate:.2f}% (esperado paper: ~{expected}%)")

if __name__ == "__main__":
    experiment_e2()
