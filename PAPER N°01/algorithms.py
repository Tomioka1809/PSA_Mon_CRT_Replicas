import random
from gmpy2 import mpz

def rtl(A, x, p):
    """Listing 2 del paper — RtL clásico"""
    result = mpz(1)
    base = mpz(A)
    exp = mpz(x)
    while exp > 0:
        bit = exp % 2
        if bit == 1:
            result = (result * base) % p
        base = (base * base) % p
        exp >>= 1
    return result

def generate_squaring_vector(A, x, p):
    """Listing 3 del paper — precomputa potencias"""
    A, x, p = mpz(A), mpz(x), mpz(p)
    m = 2048 # Fixed size to prevent leakage
    Av = []
    current = A % p
    for _ in range(m):
        Av.append(current)
        current = (current * current) % p
    return Av[::-1]  # MSB-first

def ppe(A, x, p):
    """Algorithm 4 del paper — PPE"""
    Av = generate_squaring_vector(A, x, p)
    m = 2048 # Fixed size to prevent leakage
    # bits MSB-first
    bits = [(x >> (m - 1 - i)) & 1 for i in range(m)]
    # permutación aleatoria de índices
    indices = list(range(m))
    random.shuffle(indices)
    C = mpz(1)
    for i in indices:
        if bits[i] == 1:
            C = (C * Av[i]) % p
    return C

def psa(A, x, p):
    """Algorithm 5 del paper — PSA"""
    Av = generate_squaring_vector(A, x, p)
    m = 2048 # Fixed size to prevent leakage
    bits = [(x >> (m - 1 - i)) & 1 for i in range(m)]
    # Stage 2: permutación
    indices = list(range(m))
    random.shuffle(indices)
    perm_bits = [bits[i] for i in indices]
    perm_Av   = [Av[i]   for i in indices]
    # Stage 3: split
    L1 = [i for i in range(m) if perm_bits[i] == 1]
    # Stage 4: accumulate (sin branching)
    C = mpz(1)
    for i in L1:
        C = (C * perm_Av[i]) % p
    return C