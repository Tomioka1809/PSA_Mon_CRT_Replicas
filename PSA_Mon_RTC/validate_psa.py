# validate_psa.py

import json
import gmpy2
from core.psa import psa
from bench import op_counter

def main():
    # Load parameters
    with open("params/base_params.json", "r") as f:
        params = json.load(f)
        
    A = gmpy2.mpz(params["A"], 16)
    x = gmpy2.mpz(params["x"], 16)
    p = gmpy2.mpz(params["p"], 16)
    
    expected = gmpy2.powmod(A, x, p)
    hw = gmpy2.popcount(x)
    
    print("--- PSA (Algoritmo 5) Validation ---")
    print(f"Expected Hamming weight (HW(x)): {hw}")
    
    seeds = [42, 100, 999]
    for idx, seed in enumerate(seeds):
        op_counter.reset()
        result = psa(A, x, p, seed=seed)
        
        assert result == expected, f"PSA failed for seed {seed}!"
        squares, multiplications, reductions, garner_ops = op_counter.get_counts()
        print(f"Seed {seed:3d}: correctness = OK, squares = {squares}, multiplications = {multiplications} (should match HW(x))")

if __name__ == "__main__":
    main()
