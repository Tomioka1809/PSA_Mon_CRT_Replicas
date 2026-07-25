# tests/test_correctness.py

import json
import random
import unittest
import gmpy2
from core.rtl import rtl
from core.ppe import ppe
from core.psa import psa
from core.psa_montgomery import psa_montgomery
from core.crt import psa_montgomery_crt

class TestCorrectness(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Fixed seed: makes this suite deterministic across runs, consistent with
        # the rest of the project (bench/runner.py, generate_*.py, tvla.py all seed).
        random.seed(1234)

        # Load keypair
        with open("params/rsa_keypair.json", "r") as f:
            cls.key = json.load(f)
            
        cls.p = gmpy2.mpz(cls.key["p"], 16)
        cls.q = gmpy2.mpz(cls.key["q"], 16)
        cls.n = gmpy2.mpz(cls.key["n"], 16)
        cls.e = gmpy2.mpz(cls.key["e"], 16)
        cls.d = gmpy2.mpz(cls.key["d"], 16)
        cls.dp = gmpy2.mpz(cls.key["dp"], 16)
        cls.dq = gmpy2.mpz(cls.key["dq"], 16)
        cls.h = gmpy2.mpz(cls.key["h"], 16)

    def test_rtl(self):
        # Test RtL on 10 random inputs
        for _ in range(10):
            base = gmpy2.mpz(random.randint(1, int(self.n) - 1))
            res = rtl(base, self.d, self.n)
            expected = gmpy2.powmod(base, self.d, self.n)
            self.assertEqual(res, expected)

    def test_ppe(self):
        # Test PPE on 10 random inputs and multiple seeds
        for _ in range(5):
            base = gmpy2.mpz(random.randint(1, int(self.n) - 1))
            seed = random.randint(0, 1000)
            res = ppe(base, self.d, self.n, seed=seed)
            expected = gmpy2.powmod(base, self.d, self.n)
            self.assertEqual(res, expected)

    def test_psa(self):
        # Test PSA on 10 random inputs and multiple seeds
        for _ in range(5):
            base = gmpy2.mpz(random.randint(1, int(self.n) - 1))
            seed = random.randint(0, 1000)
            res = psa(base, self.d, self.n, seed=seed)
            expected = gmpy2.powmod(base, self.d, self.n)
            self.assertEqual(res, expected)

    def test_psa_montgomery(self):
        # Test PSA-Montgomery on 10 random inputs and multiple seeds
        for _ in range(5):
            base = gmpy2.mpz(random.randint(1, int(self.n) - 1))
            seed = random.randint(0, 1000)
            res = psa_montgomery(base, self.d, self.n, seed=seed)
            expected = gmpy2.powmod(base, self.d, self.n)
            self.assertEqual(res, expected)

    def test_psa_montgomery_crt(self):
        # Test PSA-Montgomery-CRT on 10 random messages
        for _ in range(10):
            M = gmpy2.mpz(random.randint(1, int(self.n) - 1))
            # Ciphertext
            C = gmpy2.powmod(M, self.e, self.n)
            # Decrypt
            seed = random.randint(0, 1000)
            res = psa_montgomery_crt(C, self.p, self.q, self.dp, self.dq, self.h, seed=seed)
            self.assertEqual(res, M)

    def test_edge_cases(self):
        # Exponent edge cases (x=0, x=1) for the non-CRT variants.
        base = gmpy2.mpz(random.randint(2, int(self.n) - 2))
        for x in (gmpy2.mpz(0), gmpy2.mpz(1)):
            expected = gmpy2.powmod(base, x, self.n)
            self.assertEqual(rtl(base, x, self.n), expected)
            self.assertEqual(ppe(base, x, self.n, seed=7), expected)
            self.assertEqual(psa(base, x, self.n, seed=7), expected)
            self.assertEqual(psa_montgomery(base, x, self.n, seed=7), expected)

        # Base edge cases (A=0, A=1, A=n-1) with a fixed non-trivial exponent.
        for base_val in (gmpy2.mpz(0), gmpy2.mpz(1), self.n - 1):
            expected = gmpy2.powmod(base_val, self.d, self.n)
            self.assertEqual(rtl(base_val, self.d, self.n), expected)
            self.assertEqual(ppe(base_val, self.d, self.n, seed=7), expected)
            self.assertEqual(psa(base_val, self.d, self.n, seed=7), expected)
            self.assertEqual(psa_montgomery(base_val, self.d, self.n, seed=7), expected)

        # CRT decryption edge messages (M=0, M=1, M=n-1).
        for M in (gmpy2.mpz(0), gmpy2.mpz(1), self.n - 1):
            C = gmpy2.powmod(M, self.e, self.n)
            res = psa_montgomery_crt(C, self.p, self.q, self.dp, self.dq, self.h, seed=7)
            self.assertEqual(res, M)


if __name__ == '__main__':
    unittest.main()
