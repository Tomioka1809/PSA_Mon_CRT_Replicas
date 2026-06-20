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

if __name__ == '__main__':
    unittest.main()
