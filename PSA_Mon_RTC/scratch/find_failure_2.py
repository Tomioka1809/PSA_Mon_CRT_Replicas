import json
import gmpy2
from core.psa_montgomery import psa_montgomery
from core.crt import psa_montgomery_crt

def main():
    with open("params/synthetic_dataset.json", "r") as f:
        dataset = json.load(f)
        
    keys = dataset["keys"]
    
    for k_idx, key in enumerate(keys):
        p = gmpy2.mpz(key["p"], 16)
        q = gmpy2.mpz(key["q"], 16)
        n = gmpy2.mpz(key["n"], 16)
        e = gmpy2.mpz(key["e"], 16)
        h = gmpy2.mpz(key["h"], 16)
        
        for exp_name, exp_data in key["exponents"].items():
            x = gmpy2.mpz(exp_data["x"], 16)
            xp = gmpy2.mpz(exp_data["xp"], 16)
            xq = gmpy2.mpz(exp_data["xq"], 16)
            
            for m_idx, msg_hex in enumerate(key["messages"]):
                M = gmpy2.mpz(msg_hex, 16)
                C = gmpy2.powmod(M, e, n)
                
                Cp_expected = gmpy2.powmod(C % p, xp, p)
                Cq_expected = gmpy2.powmod(C % q, xq, q)
                
                # Check Cp
                Cp_got = psa_montgomery(C % p, xp, p, seed=42)
                Cq_got = psa_montgomery(C % q, xq, q, seed=42 ^ 0x5A5A5A5A)
                
                if Cp_got != Cp_expected:
                    print("Cp FAILED")
                    return
                if Cq_got != Cq_expected:
                    print("Cq FAILED")
                    return
                    
                # Check CRT recombination
                u = ((Cq_got - Cp_got) * h) % q
                m = Cp_got + u * p
                
                m_unblinded = m # no blinding here
                expected = gmpy2.powmod(C, x, n)
                if m != expected:
                    print("CRT FAILED")
                    return

if __name__ == "__main__":
    main()
