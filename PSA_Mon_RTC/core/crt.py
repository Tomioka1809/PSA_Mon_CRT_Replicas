# core/crt.py

import gmpy2
import random
from core.psa_montgomery import psa_montgomery
from bench.op_counter import count_garner

def psa_montgomery_crt(C, p, q, dp, dq, h, e=None, n=None, seed=None, return_trace=False):
    """
    PSA-Montgomery with CRT
    Computes M = C^d mod n using CRT and PSA-Montgomery
    If e and n are provided, applies Message Blinding to prevent DPA.
    """
    C = gmpy2.mpz(C)
    p = gmpy2.mpz(p)
    q = gmpy2.mpz(q)
    dp = gmpy2.mpz(dp)
    dq = gmpy2.mpz(dq)
    h = gmpy2.mpz(h)
    
    seed_p = None
    seed_q = None
    seed_blind = None
    if seed is not None:
        seed_p = seed
        seed_q = seed ^ 0x5A5A5A5A      # Independent deterministic seed
        seed_blind = seed ^ 0xC3C3C3C3  # Independent from seed_p/seed_q: the blinding
                                         # factor r must not be derivable from the same
                                         # seed as the p-branch's bit permutation.

    # --- MESSAGE BLINDING ---
    if e is not None and n is not None:
        rng = random.Random(seed_blind) if seed_blind else random
        r = gmpy2.mpz(rng.randint(2, int(n) - 1))
        r_inv = gmpy2.invert(r, n)
        # C_blind = C * r^e mod n
        C = (C * gmpy2.powmod(r, gmpy2.mpz(e), gmpy2.mpz(n))) % n
    
    # Cq = (C mod q) ^ dq mod q
    Cq_base = C % q
    if return_trace:
        Cq, trace_q = psa_montgomery(Cq_base, dq, q, seed=seed_q, return_trace=True)
    else:
        Cq = psa_montgomery(Cq_base, dq, q, seed=seed_q)
        
    # Cp = (C mod p) ^ dp mod p
    Cp_base = C % p
    if return_trace:
        Cp, trace_p = psa_montgomery(Cp_base, dp, p, seed=seed_p, return_trace=True)
    else:
        Cp = psa_montgomery(Cp_base, dp, p, seed=seed_p)
        
    # Garner's Recombination
    # m = Cq + q * (h * (Cp - Cq) mod p)
    # Garner's Recombination:
    # u = ((Cq - Cp) * h) mod q
    u = ((Cq - Cp) * h) % q
    # A = Cp + u * p
    m = Cp + u * p
    count_garner(int(p.bit_length()))
    
    # --- MESSAGE UNBLINDING ---
    if e is not None and n is not None:
        m = (m * r_inv) % n
        
    if return_trace:
        return m, trace_p + trace_q
    return m
