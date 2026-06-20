from wordint import int_to_words, words_to_int, add_words, clean_leading_zeros, stats
from karatsuba import karatsuba_mul
from montgomery import montgomery_mul, montgomery_reduce, compute_n_prime
from sliding_window import sliding_window_exp

def decrypt_crt(C_val, p_val, q_val, dp_val, dq_val, cp_val, cq_val, W, base_size, L_bits):
    """
    Performs RSA-CRT decryption.
    C_val: Ciphertext (native int).
    p_val, q_val: 1024-bit primes (native ints).
    dp_val, dq_val: CRT exponents (native ints).
    cp_val, cq_val: CRT coefficients (cp = q^-1 mod p, cq = p^-1 mod q).
    W: Word size.
    base_size: Karatsuba base size.
    L_bits: Bit length of CRT exponents.
    """
    N_val = p_val * q_val
    k_half = (1024 + W - 1) // W  # Number of words for 1024-bit primes
    k_full = (2048 + W - 1) // W  # Number of words for 2048-bit modulus
    
    # 1. Reduce C modulo p and q
    Cp_val = C_val % p_val
    Cq_val = C_val % q_val
    
    # Convert primes and coefficients to word lists
    p_words = int_to_words(p_val, W, k_half)
    q_words = int_to_words(q_val, W, k_half)
    
    # Precompute N' and r^2 mod modulus for p and q
    Np_prime_val = compute_n_prime(p_val, W, k_half)
    Np_prime_words = int_to_words(Np_prime_val, W, k_half)
    r_sq_p_val = (1 << (2 * k_half * W)) % p_val
    r_sq_p_words = int_to_words(r_sq_p_val, W, k_half)
    
    Nq_prime_val = compute_n_prime(q_val, W, k_half)
    Nq_prime_words = int_to_words(Nq_prime_val, W, k_half)
    r_sq_q_val = (1 << (2 * k_half * W)) % q_val
    r_sq_q_words = int_to_words(r_sq_q_val, W, k_half)
    
    # 2. Convert Cp, Cq to Montgomery domain
    Cp_words = int_to_words(Cp_val, W, k_half)
    Cp_mont = montgomery_mul(Cp_words, r_sq_p_words, p_words, Np_prime_words, W, base_size)
    
    Cq_words = int_to_words(Cq_val, W, k_half)
    Cq_mont = montgomery_mul(Cq_words, r_sq_q_words, q_words, Nq_prime_words, W, base_size)
    
    # 3. Exponentiation
    Mp_mont = sliding_window_exp(Cp_mont, dp_val, p_words, Np_prime_words, W, base_size, L_bits)
    Mq_mont = sliding_window_exp(Cq_mont, dq_val, q_words, Nq_prime_words, W, base_size, L_bits)
    
    # 4. Convert back to normal domain
    Mp_words = montgomery_reduce(Mp_mont, p_words, Np_prime_words, W, base_size)
    Mq_words = montgomery_reduce(Mq_mont, q_words, Nq_prime_words, W, base_size)
    
    Mp_val = words_to_int(Mp_words, W)
    Mq_val = words_to_int(Mq_words, W)
    
    # 5. Reconstruction: M = ((q * cp) * Mp + (p * cq) * Mq) mod N
    # Let's perform the multiplication and addition at the word level for instrumentation.
    # Xp = (q * cp) mod N
    Xp_val = (q_val * cp_val) % N_val
    # Xq = (p * cq) mod N
    Xq_val = (p_val * cq_val) % N_val
    
    Xp_words = int_to_words(Xp_val, W, k_full)
    Xq_words = int_to_words(Xq_val, W, k_full)
    
    # We pad Mp and Mq to k_full to align word sizes for multiplication
    Mp_full = int_to_words(Mp_val, W, k_full)
    Mq_full = int_to_words(Mq_val, W, k_full)
    
    # M1 = Xp * Mp
    M1_words = karatsuba_mul(Xp_words, Mp_full, W, base_size)
    # M2 = Xq * Mq
    M2_words = karatsuba_mul(Xq_words, Mq_full, W, base_size)
    
    # M_sum = M1 + M2
    M_sum_words = add_words(M1_words, M2_words, W)
    
    # Modulo N reduction natively
    M_sum_val = words_to_int(M_sum_words, W)
    M_val = M_sum_val % N_val
    
    return M_val
