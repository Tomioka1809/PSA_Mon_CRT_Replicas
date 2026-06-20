import os
import json
import gmpy2

# Set random seed for reproducibility
seed = 123456789
rand_state = gmpy2.random_state(seed)

def generate_prime(bits, state):
    # Generates a prime of specific bit length
    start = gmpy2.mpz_urandomb(state, bits)
    start = gmpy2.bit_set(start, bits - 1)  # ensure it has the correct bit length
    start = gmpy2.bit_set(start, 0)  # make it odd
    prime = gmpy2.next_prime(start)
    while gmpy2.bit_length(prime) != bits:
        start = gmpy2.mpz_urandomb(state, bits)
        start = gmpy2.bit_set(start, bits - 1)
        start = gmpy2.bit_set(start, 0)
        prime = gmpy2.next_prime(start)
    return prime

def generate_base_params():
    # p is a 2048-bit prime modulus
    p = generate_prime(2048, rand_state)
    
    # x is a 2048-bit exponent with nearly balanced Hamming weight
    while True:
        x = gmpy2.mpz_urandomb(rand_state, 2048)
        x = gmpy2.bit_set(x, 2047)  # Ensure it is 2048 bits
        x = gmpy2.bit_set(x, 0)
        hw = gmpy2.popcount(x)
        if 1000 <= hw <= 1048:
            break
            
    # A is a base < p
    A = gmpy2.mpz_urandomb(rand_state, 2048) % p
    while A == 0:
        A = gmpy2.mpz_urandomb(rand_state, 2048) % p
        
    return p, x, A

def generate_rsa_keypair():
    # p, q are 1024-bit primes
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
    
    return p, q, n, e, d, dp, dq, h

def main():
    print("Generating parameters...")
    p, x, A = generate_base_params()
    
    base_params = {
        "p": hex(p),
        "x": hex(x),
        "A": hex(A),
        "p_bits": int(gmpy2.bit_length(p)),
        "x_bits": int(gmpy2.bit_length(x)),
        "x_hw": int(gmpy2.popcount(x))
    }
    
    os.makedirs("params", exist_ok=True)
    with open("params/base_params.json", "w") as f:
        json.dump(base_params, f, indent=4)
    print("Saved base_params.json")
    print(f"Modulus p: {gmpy2.bit_length(p)} bits")
    print(f"Exponent x: {gmpy2.bit_length(x)} bits, Hamming Weight: {gmpy2.popcount(x)}")
    
    p_rsa, q_rsa, n_rsa, e_rsa, d_rsa, dp_rsa, dq_rsa, h_rsa = generate_rsa_keypair()
    
    rsa_keypair = {
        "p": hex(p_rsa),
        "q": hex(q_rsa),
        "n": hex(n_rsa),
        "e": hex(e_rsa),
        "d": hex(d_rsa),
        "dp": hex(dp_rsa),
        "dq": hex(dq_rsa),
        "h": hex(h_rsa),
        "n_bits": int(gmpy2.bit_length(n_rsa))
    }
    
    with open("params/rsa_keypair.json", "w") as f:
        json.dump(rsa_keypair, f, indent=4)
    print("Saved rsa_keypair.json")
    print(f"RSA modulus n: {gmpy2.bit_length(n_rsa)} bits")
    
    # Verify RSA encryption / decryption
    M = n_rsa // 3
    C = gmpy2.powmod(M, e_rsa, n_rsa)
    # Standard decrypt
    M_dec = gmpy2.powmod(C, d_rsa, n_rsa)
    assert M_dec == M, "Standard decryption failed!"
    
    # CRT Decrypt (Garner's)
    Cp = gmpy2.powmod(C, dp_rsa, p_rsa)
    Cq = gmpy2.powmod(C, dq_rsa, q_rsa)
    u = ((Cq - Cp) * h_rsa) % q_rsa
    M_crt = Cp + u * p_rsa
    assert M_crt == M, "CRT decryption failed!"
    
    print("RSA round-trip verification successful!")

if __name__ == "__main__":
    main()
