# validate_ppe.py

import json
import gmpy2
from core.ppe import ppe
from bench import op_counter

def main():
    # Load parameters
    with open("params/base_params.json", "r") as f:
        params = json.load(f)
        
    A = gmpy2.mpz(params["A"], 16)
    x = gmpy2.mpz(params["x"], 16)
    p = gmpy2.mpz(params["p"], 16)
    
    expected = gmpy2.powmod(A, x, p)
    
    print("--- PPE (Algoritmo 4) Validation ---")
    
    # Run with different seeds to verify permutation-independence
    seeds = [42, 100, 999]
    for idx, seed in enumerate(seeds):
        op_counter.reset()
        result = ppe(A, x, p, seed=seed)
        
        assert result == expected, f"PPE failed for seed {seed}!"
        squares, multiplications, reductions, garner_ops = op_counter.get_counts()
        print(f"Seed {seed:3d}: correctness = OK, squares = {squares}, multiplications = {multiplications}")

if __name__ == "__main__":
    main()
