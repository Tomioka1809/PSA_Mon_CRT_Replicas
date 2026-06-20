import random
import gmpy2
import sympy
from operations import mod_exp_protected

def generate_rsa_crt_keys(bit_len=512):
    """
    Generates p, q (bit_len bits each), N, e, d, dp, dq, and u.
    """
    # Generate random primes of bit_len bits using sympy
    lower = 2**(bit_len - 1)
    upper = 2**bit_len - 1
    
    p = sympy.randprime(lower, upper)
    q = sympy.randprime(lower, upper)
    while p == q:
        q = sympy.randprime(lower, upper)
        
    p = gmpy2.mpz(p)
    q = gmpy2.mpz(q)
    N = p * q
    
    phi_N = (p - 1) * (q - 1)
    e = gmpy2.mpz(65537)
    
    # Calculate d = e^(-1) mod phi_N
    d = pow(e, -1, phi_N)
    
    # dp = d mod (p-1)
    # dq = d mod (q-1)
    # u = q^(-1) mod p
    dp = d % (p - 1)
    dq = d % (q - 1)
    u = pow(q, -1, p)
    
    return p, q, N, e, d, dp, dq, u

def rsa_crt_sign_unprotected(m, p, q, dp, dq, u, N):
    """
    Standard unprotected RSA-CRT signature generation.
    """
    m = gmpy2.mpz(m)
    sp = pow(m, dp, p)
    sq = pow(m, dq, q)
    S = (sq + (((sp - sq) * u) % p) * q) % N
    return S

def rsa_crt_sign_protected(m, p, q, dp, dq, u, N):
    """
    Algorithm 15: Protected RSA-CRT signature generation.
    Protects lines sp = m^dp mod p and sq = m^dq mod q using mod_exp_protected.
    """
    m = gmpy2.mpz(m)
    # Protect sp and sq calculations
    sp = mod_exp_protected(m, dp, p, phi_R=p-1, bit_len=512)
    sq = mod_exp_protected(m, dq, q, phi_R=q-1, bit_len=512)
    
    S = (sq + (((sp - sq) * u) % p) * q) % N
    return S

def rsa_crt_verify(S, e, N, m):
    """
    Verifies that S^e mod N == m.
    """
    S = gmpy2.mpz(S)
    e = gmpy2.mpz(e)
    N = gmpy2.mpz(N)
    m = gmpy2.mpz(m)
    return pow(S, e, N) == m % N
