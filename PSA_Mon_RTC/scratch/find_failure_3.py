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
                expected = gmpy2.powmod(C, x, n)
                
                res = psa_montgomery_crt(C, p, q, xp, xq, h, e=e, n=n, seed=42)
                
                if res != expected:
                    print("BLINDED CRT FAILED")
                    return

if __name__ == "__main__":
    main()
