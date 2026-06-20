import gmpy2
import random

seed_p = 42
n = gmpy2.mpz(3233) # 61 * 53
e = gmpy2.mpz(17)
d = gmpy2.mpz(2753)
C = gmpy2.mpz(855)

rng = random.Random(seed_p) if seed_p else random
r = gmpy2.mpz(rng.randint(2, int(n) - 1))
r_inv = gmpy2.invert(r, n)

print(f"r: {r}")
print(f"r_inv: {r_inv}")

# Blinding
C_blind = (C * gmpy2.powmod(r, gmpy2.mpz(e), gmpy2.mpz(n))) % n
print(f"C_blind: {C_blind}")

# RSA powmod
m_blind = gmpy2.powmod(C_blind, d, n)
print(f"m_blind: {m_blind}")

# Unblinding
m = (m_blind * r_inv) % n
print(f"m: {m}")

expected = gmpy2.powmod(C, d, n)
print(f"expected: {expected}")
