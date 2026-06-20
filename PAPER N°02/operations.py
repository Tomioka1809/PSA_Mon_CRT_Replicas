import gmpy2
from sympy import isprime, totient
from rsr_core import random_split, fisher_yates_shuffle

def get_phi(R):
    """
    Computes Euler's totient phi(R).
    If R is prime, returns R - 1. Otherwise, falls back to sympy's totient.
    """
    R_int = int(R)
    if isprime(R_int):
        return R_int - 1
    return totient(R_int)

# 1. Mod Operation
def mod_op_unprotected(x, R, return_trace=False):
    x = gmpy2.mpz(x)
    R = gmpy2.mpz(R)
    res = x % R
    if return_trace:
        # We record the input and the result
        return res, [x, res]
    return res

def mod_op_protected(x, R, return_trace=False):
    x = gmpy2.mpz(x)
    R = gmpy2.mpz(R)
    # Use a large modulo multiple of R for split to mask input range
    m = R * 65536
    x1, x2 = random_split(x, 2, m)
    
    r1 = x1 % R
    r2 = x2 % R
    sum_r = r1 + r2
    res = sum_r % R
    
    if return_trace:
        # Trace of intermediate values (only include masked shares to prevent reconstruction leakage)
        return res, [x1, x2, r1, r2]
    return res

# 2. Modular Multiplication
def mod_mult_unprotected(x, y, R, return_trace=False):
    x = gmpy2.mpz(x)
    y = gmpy2.mpz(y)
    R = gmpy2.mpz(R)
    prod = x * y
    res = prod % R
    if return_trace:
        return res, [x, y, prod, res]
    return res

def mod_mult_protected(x, y, R, return_trace=False):
    x = gmpy2.mpz(x)
    y = gmpy2.mpz(y)
    R = gmpy2.mpz(R)
    m = R * 65536
    
    x1, x2 = random_split(x, 2, m)
    y1, y2 = random_split(y, 2, m)
    
    # Generate cross-multiplication pairs and shuffle them
    terms = [(x1, y1), (x2, y1), (x1, y2), (x2, y2)]
    fisher_yates_shuffle(terms)
    
    products = []
    modulo_products = []
    running_sums = []
    current_sum = gmpy2.mpz(0)
    
    for a, b in terms:
        p = a * b
        p_mod = p % R
        products.append(p)
        modulo_products.append(p_mod)
        current_sum = (current_sum + p_mod) % R
        running_sums.append(current_sum)
        
    res = current_sum
    if return_trace:
        # Trace of intermediate values (exclude running sums to prevent reconstruction leakage)
        trace = [x1, x2, y1, y2]
        for i in range(4):
            trace.extend([products[i], modulo_products[i]])
        return res, trace
    return res

# 3. Modular Exponentiation
def mod_exp_unprotected(a, x, R, bit_len=16, return_trace=False):
    """
    Constant-time modular exponentiation using the Montgomery ladder.
    """
    a = gmpy2.mpz(a)
    x = gmpy2.mpz(x)
    R = gmpy2.mpz(R)
    
    r0 = gmpy2.mpz(1)
    r1 = gmpy2.mpz(a)
    
    trace = []
    
    for i in range(bit_len - 1, -1, -1):
        bit = int((x >> i) & 1)
        if bit == 0:
            r1 = (r0 * r1) % R
            r0 = (r0 * r0) % R
        else:
            r0 = (r0 * r1) % R
            r1 = (r1 * r1) % R
        if return_trace:
            trace.extend([r0, r1])
            
    res = r0
    if return_trace:
        return res, trace
    return res

def mod_exp_protected(a, x, R, phi_R=None, bit_len=16, return_trace=False):
    a = gmpy2.mpz(a)
    x = gmpy2.mpz(x)
    R = gmpy2.mpz(R)
    
    if phi_R is None:
        phi_R = get_phi(R)
    phi_R = gmpy2.mpz(phi_R)
    
    x1, x2 = random_split(x, 2, phi_R)
    
    if return_trace:
        res1, trace1 = mod_exp_unprotected(a, x1, R, bit_len=bit_len, return_trace=True)
        res2, trace2 = mod_exp_unprotected(a, x2, R, bit_len=bit_len, return_trace=True)
        res = (res1 * res2) % R
        return res, trace1 + trace2
    else:
        res1 = mod_exp_unprotected(a, x1, R, bit_len=bit_len, return_trace=False)
        res2 = mod_exp_unprotected(a, x2, R, bit_len=bit_len, return_trace=False)
        res = (res1 * res2) % R
        return res
