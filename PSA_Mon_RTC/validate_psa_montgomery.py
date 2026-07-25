# validate_psa_montgomery.py

import json
import gmpy2
from core.psa import psa
from core.psa_montgomery import psa_montgomery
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
    
    print("--- PSA-Montgomery Validation ---")
    
    seed = 42
    
    # Run standard PSA
    op_counter.reset()
    res_psa = psa(A, x, p, seed=seed)
    assert res_psa == expected
    sq_psa, mul_psa, red_psa, gar_psa = op_counter.get_counts()
    print(f"Standard PSA: correctness = OK, squares = {sq_psa}, multiplications = {mul_psa}")
    
    # Run PSA-Montgomery
    op_counter.reset()
    res_psam = psa_montgomery(A, x, p, seed=seed)
    assert res_psam == expected, "PSA-Montgomery returned incorrect result!"
    sq_psam, mul_psam, red_psam, gar_psam = op_counter.get_counts()
    print(f"PSA-Montgomery: correctness = OK, squares = {sq_psam}, multiplications = {mul_psam}")
    
    # Compare
    assert sq_psa == sq_psam, "Squares count mismatch!"
    assert mul_psa == mul_psam, "Multiplications count mismatch!"
    print("Verification: SUCCESS! Results and operation counts match standard PSA exactly.")

if __name__ == "__main__":
    main()
