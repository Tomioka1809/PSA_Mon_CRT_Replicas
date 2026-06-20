from keys import generate_rsa_crt_keys
from sliding_window import sliding_window_exp
from reversing import reversing_van_vredendaal

keys = generate_rsa_crt_keys(256)
p, q, dp = keys['p'], keys['q'], keys['dp']
w = 5

_, seq_p, _ = sliding_window_exp(2, p, dp, w)
d_prime_p = reversing_van_vredendaal(seq_p, w)

dp_bin = bin(dp)[2:]
# dp_bin could be shorter than d_prime_p if there are leading zeros?
# No, sliding_window starts at exp.bit_length() - 1, so they have the SAME length.
print(f"Len dp_bin: {len(dp_bin)}, Len d_prime: {len(d_prime_p)}")

errors = 0
for i in range(len(dp_bin)):
    if d_prime_p[i] != 'x' and d_prime_p[i] != dp_bin[i]:
        errors += 1
        
print(f"Errores en d_prime_p: {errors}")

dp_known = d_prime_p[::-1]
tau_p = 0
while (keys['kp'] & (1 << tau_p)) == 0:
    tau_p += 1
    
Dp_init = pow(keys['e'], -1, 1 << (1 + tau_p)) if (1 + tau_p) > 0 else 1

for j in range(1 + tau_p):
    actual_bit = (dp >> j) & 1
    print(f"j={j}, Dp_init={((Dp_init >> j) & 1)}, actual={actual_bit}, known={dp_known[j]}")
    if dp_known[j] != 'x' and int(dp_known[j]) != actual_bit:
        print("ERROR IN INITIAL BITS REVERSING!")
