# validate_crt.py

import json
import random
import gmpy2
from core.psa_montgomery import psa_montgomery
from core.crt import psa_montgomery_crt
from bench import op_counter

def main():
    # Load RSA keypair
    with open("params/rsa_keypair.json", "r") as f:
        key = json.load(f)
        
    p = gmpy2.mpz(key["p"], 16)
    q = gmpy2.mpz(key["q"], 16)
    n = gmpy2.mpz(key["n"], 16)
    e = gmpy2.mpz(key["e"], 16)
    d = gmpy2.mpz(key["d"], 16)
    dp = gmpy2.mpz(key["dp"], 16)
    dq = gmpy2.mpz(key["dq"], 16)
    h = gmpy2.mpz(key["h"], 16)
    
    print("--- PSA-Montgomery-CRT Validation ---")
    
    # Generate random message M
    M = gmpy2.mpz(random.randint(0, int(n) - 1))
    # Encrypt
    C = gmpy2.powmod(M, e, n)
    
    seed = 42
    
    # 1. Run standard PSA-Montgomery (2048-bit decryption)
    op_counter.reset()
    M_dec_std = psa_montgomery(C, d, n, seed=seed)
    assert M_dec_std == M, "Standard decryption failed!"
    
    std_sq, std_mul, std_red, std_gar = op_counter.get_counts()
    std_wsq, std_wmul, std_wred, std_wgar = op_counter.get_weighted_counts()
    std_total_w = std_wsq + std_wmul + std_wred + std_wgar
    
    # 2. Run PSA-Montgomery-CRT (two 1024-bit subexponentiations)
    op_counter.reset()
    M_dec_crt = psa_montgomery_crt(C, p, q, dp, dq, h, seed=seed)
    assert M_dec_crt == M, "CRT decryption failed!"
    
    crt_sq, crt_mul, crt_red, crt_gar = op_counter.get_counts()
    crt_wsq, crt_wmul, crt_wred, crt_wgar = op_counter.get_weighted_counts()
    crt_total_w = crt_wsq + crt_wmul + crt_wred + crt_wgar
    
    ratio = crt_total_w / std_total_w if std_total_w > 0 else 0
    
    print(f"Correctness: SUCCESS! Decrypted message matches original.")
    print("\n--- Operation Counts & Weights ---")
    print(f"Standard PSA (2048-bit):")
    print(f"  Raw: Squares = {std_sq}, Multiplications = {std_mul} (Total = {std_sq + std_mul})")
    print(f"  Weighted: Squares = {std_wsq:.2f}, Multiplications = {std_wmul:.2f} (Total = {std_total_w:.2f})")
    print(f"PSA-Montgomery-CRT:")
    print(f"  Raw: Squares = {crt_sq}, Multiplications = {crt_mul} (Total = {crt_sq + crt_mul})")
    print(f"  Weighted: Squares = {crt_wsq:.2f}, Multiplications = {crt_wmul:.2f} (Total = {crt_total_w:.2f})")
    print(f"\nRatio (CRT / Standard): {ratio:.4f} (Theoretical target ≈ 0.25)")

if __name__ == "__main__":
    main()
