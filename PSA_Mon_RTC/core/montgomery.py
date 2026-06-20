# core/montgomery.py

import gmpy2
from bench.op_counter import count_reduction

class MontgomeryContext:
    def __init__(self, n):
        self.n = gmpy2.mpz(n)
        self.k = int(gmpy2.bit_length(self.n))
        self.R = gmpy2.mpz(1) << self.k
        self.R_minus_1 = self.R - 1
        
        # Calculate modular inverse of n mod R
        inv_n = gmpy2.invert(self.n, self.R)
        if inv_n is None:
            raise ValueError("n and R are not coprime (modular inverse does not exist)")
        self.n_prime = (-inv_n) % self.R
        
        # R2 = R^2 mod n
        self.R2 = (self.R * self.R) % self.n
        
        # mont_one = R mod n
        self.mont_one = self.R % self.n

    def mon_pro(self, a, b, return_ops=False):
        """
        Montgomery Product (MonPro) of a and b (already in Montgomery domain).
        Computes T_next = (a * b * R^-1) mod n.
        """
        a = gmpy2.mpz(a)
        b = gmpy2.mpz(b)
        
        T = a * b
        # u = ((T mod R) * n_prime) mod R
        u = ((T & self.R_minus_1) * self.n_prime) & self.R_minus_1
        # T_next = (T + u * n) / R (shift instead of division)
        T_next = (T + u * self.n) >> self.k
        
        # We need to subtract n if T_next >= n.
        # Constant-time comparison:
        # If T_next < n, diff < 0. In Python, diff >> k will be -1.
        # If T_next >= n, diff >= 0. In Python, diff >> k will be 0.
        # We want to subtract n when diff >= 0.
        mask = (T_next - self.n) >> self.k
        branch_taken = mask + 1
        T_next -= self.n * branch_taken
        
        count_reduction(self.k)
        
        if return_ops:
            return T_next, 1 # Constant-time operations always execute
        return T_next

    def to_montgomery(self, a):
        """Convert a to Montgomery domain: a_tilde = a * R mod n"""
        return self.mon_pro(gmpy2.mpz(a), self.R2)

    def from_montgomery(self, a_tilde):
        """Convert a_tilde from Montgomery domain: a = a_tilde * R^-1 mod n"""
        return self.mon_pro(gmpy2.mpz(a_tilde), gmpy2.mpz(1))
