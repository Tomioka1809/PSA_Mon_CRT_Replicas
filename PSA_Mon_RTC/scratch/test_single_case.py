import json
import gmpy2
from core.psa_montgomery import psa_montgomery
from core.crt import psa_montgomery_crt

def main():
    with open("params/synthetic_dataset.json", "r") as f:
        dataset = json.load(f)
        
    key = dataset["keys"][0]
    p = gmpy2.mpz(key["p"], 16)
    q = gmpy2.mpz(key["q"], 16)
    n = gmpy2.mpz(key["n"], 16)
    e = gmpy2.mpz(key["e"], 16)
    h = gmpy2.mpz(key["h"], 16)
    
    exp_data = key["exponents"]["low"]
    x = gmpy2.mpz(exp_data["x"], 16)
    xp = gmpy2.mpz(exp_data["xp"], 16)
    xq = gmpy2.mpz(exp_data["xq"], 16)
    
    M = gmpy2.mpz(key["messages"][0], 16)
    C = gmpy2.powmod(M, e, n)
    expected = gmpy2.powmod(C, x, n)
    
    print("Testing unblinded:")
    m_unblinded = psa_montgomery_crt(C, p, q, xp, xq, h, seed=42)
    print("Match?", m_unblinded == expected)

    print("Testing blinded:")
    m_blinded = psa_montgomery_crt(C, p, q, xp, xq, h, e=e, n=n, seed=42)
    print("Match?", m_blinded == expected)

if __name__ == "__main__":
    main()
