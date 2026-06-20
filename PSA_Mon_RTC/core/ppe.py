# core/ppe.py

import random
import gmpy2
from bench.op_counter import count_square, count_multiply

def ppe(A, x, n, seed=None, return_trace=False):
    """
    Algoritmo 4 — PPE (Paired-Permutation Exponentiation)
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
        
    # Get the bits of x (from LSB to MSB)
    bits_x = [int(gmpy2.bit_test(x, i)) for i in range(m)]
    
    # Stage 2: Permutation
    rng = random.Random(seed)
    indices = list(range(m))
    rng.shuffle(indices)
    
    Av_permuted = [Av[i] for i in indices]
    bits_x_permuted = [bits_x[i] for i in indices]
    
    # Stage 3: Conditional Multiply
    C = gmpy2.mpz(1)
    trace = []
    for i in range(m):
        if bits_x_permuted[i] == 1:
            C = (C * Av_permuted[i]) % n
            count_multiply()
        if return_trace: trace.append(gmpy2.popcount(C))
            
    if return_trace: return C, trace
    return C
