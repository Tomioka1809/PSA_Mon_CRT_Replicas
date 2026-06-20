import json
import gmpy2
import random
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
    
    seed = 42
    seed_p = seed
    seed_q = seed ^ 0x5A5A5A5A
    
    rng = random.Random(seed_p) if seed_p else random
    r = gmpy2.mpz(rng.randint(2, int(n) - 1))
    r_inv = gmpy2.invert(r, n)
    C_blind = (C * gmpy2.powmod(r, e, n)) % n
    
    Cq_base = C_blind % q
    Cq = psa_montgomery(Cq_base, xq, q, seed=seed_q)
    
    Cp_base = C_blind % p
    Cp = psa_montgomery(Cp_base, xp, p, seed=seed_p)
    
    u = ((Cq - Cp) * h) % q
    m_blind_recombined = Cp + u * p
    
    m_unblinded = (m_blind_recombined * r_inv) % n
    
    # Expected blinding
    expected_m_blind = gmpy2.powmod(C_blind, x, n)
    expected_Cp = gmpy2.powmod(C_blind % p, xp, p)
    expected_Cq = gmpy2.powmod(C_blind % q, xq, q)
    
    print("Cp match?", Cp == expected_Cp)
    print("Cq match?", Cq == expected_Cq)
    print("m_blind_recombined match?", m_blind_recombined == expected_m_blind)

if __name__ == "__main__":
    main()
