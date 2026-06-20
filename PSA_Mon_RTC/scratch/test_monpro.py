import gmpy2
from core.montgomery import MontgomeryContext

n = gmpy2.mpz(17) # k = 5
ctx = MontgomeryContext(n)

a = ctx.to_montgomery(10)
b = ctx.to_montgomery(12)

expected = ctx.to_montgomery(1)
res = ctx.mon_pro(a, b)

print(f"Expected: {expected}, Got: {res}")
a_val = ctx.from_montgomery(res)
print(f"a_val: {a_val}")
