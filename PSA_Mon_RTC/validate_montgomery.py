# validate_montgomery.py

import json
import random
import gmpy2
from core.montgomery import MontgomeryContext

def main():
    # Load parameters
    with open("params/base_params.json", "r") as f:
        params = json.load(f)
        
    p = gmpy2.mpz(params["p"], 16)
    
    print("--- Montgomery Core Validation ---")
    
    # Initialize Montgomery context
    ctx = MontgomeryContext(p)
    print(f"Modulus: {ctx.n.bit_length()} bits")
    print(f"k (bits): {ctx.k}")
    print(f"R value check: {ctx.R > ctx.n}")
    
    # Run test for multiple random inputs
    success = True
    for idx in range(100):
        # generate random a and b
        a = gmpy2.mpz(random.randint(0, int(p) - 1))
        b = gmpy2.mpz(random.randint(0, int(p) - 1))
        
        # convert to Montgomery domain
        a_tilde = ctx.to_montgomery(a)
        b_tilde = ctx.to_montgomery(b)
        
        # perform MonPro
        prod_tilde = ctx.mon_pro(a_tilde, b_tilde)
        
        # convert back
        prod = ctx.from_montgomery(prod_tilde)
        
        # compare with native modular multiplication
        expected = (a * b) % p
        if prod != expected:
            print(f"Failed at iteration {idx}: a={a}, b={b}, got={prod}, expected={expected}")
            success = False
            break
            
    if success:
        print("Verification: SUCCESS! 100 random modular multiplications verified.")
        print("Relation: from_montgomery(MonPro(to_montgomery(a), to_montgomery(b))) == (a * b) mod n holds true.")

if __name__ == "__main__":
    main()
