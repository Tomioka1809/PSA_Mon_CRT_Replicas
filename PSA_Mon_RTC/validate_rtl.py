# validate_rtl.py

import json
import gmpy2
from core.rtl import rtl
from bench import op_counter

def main():
    # Load parameters
    with open("params/base_params.json", "r") as f:
        params = json.load(f)
        
    A = gmpy2.mpz(params["A"], 16)
    x = gmpy2.mpz(params["x"], 16)
    p = gmpy2.mpz(params["p"], 16)
    
    # Reset operation counters
    op_counter.reset()
    
    # Run RtL modular exponentiation
    result = rtl(A, x, p)
    
    # Verify correctness
    expected = gmpy2.powmod(A, x, p)
    assert result == expected, "RtL modular exponentiation returned incorrect result!"
    
    # Get operation counts
    squares, multiplications, reductions, garner_ops = op_counter.get_counts()
    
    print("--- RtL (Algoritmo 1) Validation ---")
    print(f"Correctness: MATCHES pow(A, x, p)")
    print(f"Bit length (m): {gmpy2.bit_length(x)}")
    print(f"Hamming weight (h): {gmpy2.popcount(x)}")
    print(f"Number of squarings: {squares}")
    print(f"Number of multiplications: {multiplications}")

if __name__ == "__main__":
    main()
