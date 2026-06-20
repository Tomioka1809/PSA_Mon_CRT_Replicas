import random
import gmpy2
from rsr_core import random_split, majority_vote

def corrupt_value(val):
    """
    Simulates a fault injection by performing a random bit-flip.
    """
    val = int(val)
    bit_len = max(1, val.bit_length())
    bit_to_flip = random.randint(0, bit_len)
    return val ^ (1 << bit_to_flip)

# 1. Mod Exponentiation Fault Simulation
def sim_mod_exp_unprotected(a, x, R, eps):
    # Correct calculation:
    res = pow(a, x, R)
    if random.random() < eps:
        res = corrupt_value(res)
    return res

def sim_mod_exp_protected_c_secure(a, x, R, phi_R, eps_protected):
    # Splits exponent x into two shares
    x1, x2 = random_split(x, 2, phi_R)
    
    # Run the two modular exponentiations (each can be faulted)
    res1 = pow(a, x1, R)
    if random.random() < eps_protected:
        res1 = corrupt_value(res1)
        
    res2 = pow(a, x2, R)
    if random.random() < eps_protected:
        res2 = corrupt_value(res2)
        
    return (res1 * res2) % R

def sim_mod_exp_protected(a, x, R, phi_R, n, eps_protected):
    results = []
    for _ in range(n):
        res = sim_mod_exp_protected_c_secure(a, x, R, phi_R, eps_protected)
        results.append(res)
    # Boyer-Moore majority vote
    maj = majority_vote(results)
    return maj if maj is not None else -1

# 2. Mod Multiplication Fault Simulation
def sim_mod_mult_unprotected(x, y, R, eps):
    res = (x * y) % R
    if random.random() < eps:
        res = corrupt_value(res)
    return res

def sim_mod_mult_protected_c_secure(x, y, R, m, eps_protected):
    x1, x2 = random_split(x, 2, m)
    y1, y2 = random_split(y, 2, m)
    
    # Four cross multiplications
    terms = [(x1, y1), (x2, y1), (x1, y2), (x2, y2)]
    res_terms = []
    for a, b in terms:
        prod = (a * b) % R
        if random.random() < eps_protected:
            prod = corrupt_value(prod)
        res_terms.append(prod)
        
    return sum(res_terms) % R

def sim_mod_mult_protected(x, y, R, m, n, eps_protected):
    results = []
    for _ in range(n):
        res = sim_mod_mult_protected_c_secure(x, y, R, m, eps_protected)
        results.append(res)
    maj = majority_vote(results)
    return maj if maj is not None else -1

# 3. RSA-CRT Fault Simulation
def sim_rsa_crt_unprotected(m_val, dp, dq, p, q, u, N, eps):
    # sp = m^dp mod p, sq = m^dq mod q
    sp = pow(m_val, dp, p)
    if random.random() < eps:
        sp = corrupt_value(sp)
        
    sq = pow(m_val, dq, q)
    if random.random() < eps:
        sq = corrupt_value(sq)
        
    # Reconstruct
    S = (sq + (((sp - sq) * u) % p) * q) % N
    return S

def sim_rsa_crt_protected(m_val, dp, dq, p, q, u, N, n, eps_protected):
    # sp is computed with mod_exp_protected
    phi_p = p - 1
    sp = sim_mod_exp_protected(m_val, dp, p, phi_p, n, eps_protected)
    
    # sq is computed with mod_exp_protected
    phi_q = q - 1
    sq = sim_mod_exp_protected(m_val, dq, q, phi_q, n, eps_protected)
    
    # Reconstruct
    S = (sq + (((sp - sq) * u) % p) * q) % N
    return S
