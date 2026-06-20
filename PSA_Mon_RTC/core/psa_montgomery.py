# core/psa_montgomery.py

import random
import gmpy2
from core.montgomery import MontgomeryContext
from bench.op_counter import count_square, count_multiply

def psa_montgomery(A, x, n, seed=None, return_trace=False):
    """
    PSA Exponentiation with Montgomery Reduction (PSA-Montgomery)
    Computes C = A^x mod n
    """
    A = gmpy2.mpz(A)
    x = gmpy2.mpz(x)
    n = gmpy2.mpz(n)
    
    m = int(gmpy2.bit_length(x))
    if m == 0:
        if return_trace: return gmpy2.mpz(1), []
        return gmpy2.mpz(1)
        
    # Initialize Montgomery Context
    ctx = MontgomeryContext(n)
    
    # Conversión inicial: base a dominio Montgomery (not counted in operations count)
    A_tilde = ctx.to_montgomery(A)
    
    # Stage 1: Precomputation with MonPro
    Av = []
    temp = A_tilde
    Av.append(temp)
    bits_len = int(n.bit_length())
    for i in range(1, m):
        temp = ctx.mon_pro(temp, temp)
        count_square(bits=bits_len)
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
    C_tilde = ctx.mont_one
    trace = []
    for idx in L1:
        C_tilde = ctx.mon_pro(C_tilde, Av_permuted[idx])
        count_multiply(bits=bits_len)
        if return_trace:
            trace.append(gmpy2.popcount(C_tilde))
        
    # Conversión final: recuperar resultado (not counted in operations count)
    C = ctx.from_montgomery(C_tilde)
    if return_trace: return C, trace
    return C
