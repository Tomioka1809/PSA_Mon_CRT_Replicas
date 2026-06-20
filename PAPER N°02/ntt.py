import random
import gmpy2

def bit_reverse(x, bits):
    res = 0
    for i in range(bits):
        if (x >> i) & 1:
            res |= (1 << (bits - 1 - i))
    return res

def ntt_unprotected(poly, q=3329, w=17, return_trace=False):
    """
    Standard Cooley-Tukey Radix-2 DIT NTT for n=256, q=3329, w=17.
    """
    n = len(poly)
    # Bit-reversed copy of input
    a_rev = [gmpy2.mpz(poly[bit_reverse(i, 8)]) % q for i in range(n)]
    
    trace = []
    
    # 8 stages of butterflies
    for stage in range(1, 9):
        m = 1 << stage
        m_half = m // 2
        w_m = pow(w, n // m, q)
        
        for k in range(0, n, m):
            w_curr = gmpy2.mpz(1)
            for j in range(m_half):
                u = a_rev[k + j]
                t = (a_rev[k + j + m_half] * w_curr) % q
                
                # Update coefficients
                a_rev[k + j] = (u + t) % q
                a_rev[k + j + m_half] = (u - t) % q
                
                if return_trace:
                    trace.extend([u, t, a_rev[k + j], a_rev[k + j + m_half]])
                    
                w_curr = (w_curr * w_m) % q
                
    res = [int(x) for x in a_rev]
    if return_trace:
        return res, trace
    return res

def ntt_protected(poly, q=3329, w=17, return_trace=False):
    """
    Algorithm 14: Protected NTT using RSR.
    NTT_protected(poly) = NTT(poly + r) - NTT(r)
    """
    n = len(poly)
    # Generate random polynomial r in Zq^256
    r = [random.randint(0, q - 1) for _ in range(n)]
    
    # poly_plus_r = (poly + r) mod q
    poly_plus_r = [(poly[i] + r[i]) % q for i in range(n)]
    
    if return_trace:
        res1, trace1 = ntt_unprotected(poly_plus_r, q, w, return_trace=True)
        res2, trace2 = ntt_unprotected(r, q, w, return_trace=True)
        res = [(res1[i] - res2[i]) % q for i in range(n)]
        # Concatenate trace1 and trace2 (length 8192)
        return res, trace1 + trace2
    else:
        res1 = ntt_unprotected(poly_plus_r, q, w, return_trace=False)
        res2 = ntt_unprotected(r, q, w, return_trace=False)
        res = [(res1[i] - res2[i]) % q for i in range(n)]
        return res
