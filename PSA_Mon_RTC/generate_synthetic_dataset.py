# generate_synthetic_dataset.py

import os
import json
import random
import gmpy2

# Fixed seed for reproducibility
seed = 987654321
random.seed(seed)
rand_state = gmpy2.random_state(seed)

def generate_prime(bits, state):
    start = gmpy2.mpz_urandomb(state, bits)
    start = gmpy2.bit_set(start, bits - 1)
    start = gmpy2.bit_set(start, 0)
    prime = gmpy2.next_prime(start)
    while gmpy2.bit_length(prime) != bits:
        start = gmpy2.mpz_urandomb(state, bits)
        start = gmpy2.bit_set(start, bits - 1)
        start = gmpy2.bit_set(start, 0)
        prime = gmpy2.next_prime(start)
    return prime

def generate_exponent_with_hw(hw, rng, bits=2048):
    x = gmpy2.mpz(0)
    x = gmpy2.bit_set(x, bits - 1)
    x = gmpy2.bit_set(x, 0)
    needed = hw - 2
    positions = rng.sample(range(1, bits - 1), needed)
    for pos in positions:
        x = gmpy2.bit_set(x, pos)
    return x

def main():
    K = 5
    M = 20
    print(f"Generating synthetic dataset: K={K} keys, M={M} messages per key...")
    
    rng = random.Random(seed)
    
    dataset = {
        "metadata": {
            "description": "Synthetic dataset for RSA and PSA-Montgomery-CRT evaluation",
            "seed": seed,
            "K": K,
            "M": M,
            "is_synthetic": True
        },
        "keys": []
    }
    
    for k_idx in range(K):
        print(f"Generating key {k_idx + 1}/{K}...")
        p = generate_prime(1024, rand_state)
        q = generate_prime(1024, rand_state)
        while p == q:
            q = generate_prime(1024, rand_state)
            
        n = p * q
        e = gmpy2.mpz(65537)
        
        p_minus_1 = p - 1
        q_minus_1 = q - 1
        lcm_pq = (p_minus_1 * q_minus_1) // gmpy2.gcd(p_minus_1, q_minus_1)
        d = gmpy2.invert(e, lcm_pq)
        
        dp = d % p_minus_1
        dq = d % q_minus_1
        h = gmpy2.invert(p, q)
        
        # Exponents: low (HW = 200), medium (HW = 1024), high (HW = 1800)
        x_low = generate_exponent_with_hw(200, rng)
        x_med = generate_exponent_with_hw(1024, rng)
        x_high = generate_exponent_with_hw(1800, rng)
        
        exponents = {}
        for name, x_val in [("low", x_low), ("medium", x_med), ("high", x_high)]:
            exponents[name] = {
                "x": hex(x_val),
                "xp": hex(x_val % p_minus_1),
                "xq": hex(x_val % q_minus_1),
                "hw": int(gmpy2.popcount(x_val))
            }
            
        # Messages
        messages = []
        for m_idx in range(M):
            msg = gmpy2.mpz_urandomb(rand_state, 2048) % n
            while msg == 0:
                msg = gmpy2.mpz_urandomb(rand_state, 2048) % n
            messages.append(hex(msg))
            
        key_data = {
            "key_index": k_idx,
            "p": hex(p),
            "q": hex(q),
            "n": hex(n),
            "e": hex(e),
            "d": hex(d),
            "dp": hex(dp),
            "dq": hex(dq),
            "h": hex(h),
            "exponents": exponents,
            "messages": messages
        }
        dataset["keys"].append(key_data)
        
    os.makedirs("params", exist_ok=True)
    with open("params/synthetic_dataset.json", "w") as f:
        json.dump(dataset, f, indent=4)
        
    print("Synthetic dataset generated successfully and saved to params/synthetic_dataset.json")

if __name__ == "__main__":
    main()
