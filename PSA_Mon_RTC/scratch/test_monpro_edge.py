import gmpy2
import random
from core.montgomery import MontgomeryContext

def check_mon_pro():
    for _ in range(100):
        # Generate random k
        k = random.randint(10, 2048)
        # Generate random n
        n_val = gmpy2.mpz_urandomb(gmpy2.random_state(), k)
        n_val = gmpy2.bit_set(n_val, 0) # make it odd
        
        ctx = MontgomeryContext(n_val)
        
        for _ in range(1000):
            a = gmpy2.mpz_urandomb(gmpy2.random_state(), k) % n_val
            b = gmpy2.mpz_urandomb(gmpy2.random_state(), k) % n_val
            
            T = a * b
            u = ((T & ctx.R_minus_1) * ctx.n_prime) & ctx.R_minus_1
            T_next = (T + u * ctx.n) >> ctx.k
            
            mask = (T_next - ctx.n) >> ctx.k
            branch_taken = mask + 1
            res_ct = T_next - ctx.n * branch_taken
            
            # Non constant time
            res_nct = T_next - ctx.n if T_next >= ctx.n else T_next
            
            if res_ct != res_nct:
                print(f"FAILED! n={n_val}, a={a}, b={b}")
                print(f"T_next={T_next}, res_ct={res_ct}, res_nct={res_nct}")
                return
    print("ALL 100000 CASES PASSED.")

check_mon_pro()
