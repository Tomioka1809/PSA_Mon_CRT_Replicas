import gmpy2
k = 2048
n = gmpy2.mpz(10)
T_next = gmpy2.mpz(9)

mask = (T_next - n) >> k
branch_taken = mask + 1

print(f"diff: {T_next - n}")
print(f"mask: {mask}")
print(f"branch_taken: {branch_taken}")

T_next_2 = gmpy2.mpz(11)
mask_2 = (T_next_2 - n) >> k
branch_taken_2 = mask_2 + 1
print(f"diff_2: {T_next_2 - n}")
print(f"mask_2: {mask_2}")
print(f"branch_taken_2: {branch_taken_2}")
