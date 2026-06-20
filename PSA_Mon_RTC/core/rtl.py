# core/rtl.py

import gmpy2
from bench.op_counter import count_square, count_multiply

def rtl(A, x, n, return_trace=False):
    """
    Algoritmo 1 — RtL (Right-to-Left) modular exponentiation
    Computes C = A^x mod n
    """
    A = gmpy2.mpz(A)
    x = gmpy2.mpz(x)
    n = gmpy2.mpz(n)
    
    C = gmpy2.mpz(1)
    trace = []
    
    while x > 0:
        if (x & 1) == 1:
            C = (C * A) % n
            count_multiply()
        A = (A * A) % n
        count_square()
        x = x >> 1
        if return_trace: trace.append(gmpy2.popcount(A) + gmpy2.popcount(C))
        
    if return_trace: return C, trace
    return C
