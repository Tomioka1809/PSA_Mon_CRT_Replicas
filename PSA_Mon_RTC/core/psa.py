# core/psa.py

import random
import gmpy2
from bench.op_counter import count_square, count_multiply

def psa(A, x, n, seed=None, return_trace=False):
    """
    Algoritmo 5 — PSA (Permute, Split and Accumulate)
    Computes C = A^x mod n
    """
    A = gmpy2.mpz(A)
    x = gmpy2.mpz(x)
    n = gmpy2.mpz(n)
    
    m = int(gmpy2.bit_length(x))
    if m == 0:
        if return_trace: return gmpy2.mpz(1), []
        return gmpy2.mpz(1)
        
    # Stage 1: Precomputation
    Av = []
    temp = A % n
    Av.append(temp)
    for i in range(1, m):
        temp = (temp * temp) % n
        count_square()
        Av.append(temp)
        
    # Get the bits of x
    bits_x = [int(gmpy2.bit_test(x, i)) for i in range(m)]
    
    # Stage 2: Permutation
    rng = random.Random(seed)
    indices = list(range(m))
    rng.shuffle(indices)
    
    Av_permuted = [Av[i] for i in indices]
    bits_x_permuted = [bits_x[i] for i in indices]
    
    # Stage 3: Split
    L1 = []
    L0 = []
    for i in range(m):
        if bits_x_permuted[i] == 1:
            L1.append(i)
        else:
            L0.append(i)
            
    # Stage 4: Accumulation (Branchless loop of length |L1| = HW(x))
    bits_len = int(n.bit_length())
    C = gmpy2.mpz(1)
    trace = []
    for idx in L1:
        C = (C * Av_permuted[idx]) % n
        count_multiply(bits=bits_len)
        if return_trace: trace.append(gmpy2.popcount(C))
        
    if return_trace: return C, trace
    return C
