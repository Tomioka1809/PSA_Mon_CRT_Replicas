from wordint import int_to_words, stats
from montgomery import montgomery_mul, montgomery_sqr, montgomery_reduce

def sliding_window_exp(B_words, exp_val, N_words, N_prime_words, W, base_size, L_bits):
    """
    Constant-time 4-bit window exponentiation: B^exp mod N.
    B_words: base in Montgomery form.
    exp_val: exponent value (native integer).
    N_words: modulus words.
    N_prime_words: N' words.
    W: word size.
    base_size: Karatsuba base case.
    L_bits: bit length of the exponent to process (for constant trace length).
    """
    k = len(N_words)
    N_val = int_to_words(0, W)  # Not used directly, but need modulus value
    
    # 1. Precompute powers T_0..T_15 in Montgomery form
    # T_0 = 1 in Montgomery form = r mod N
    # We compute r mod N natively
    N_native = 0
    for i, w in enumerate(N_words):
        N_native += w << (i * W)
    r_val = 1 << (k * W)
    T0_val = r_val % N_native
    T0 = int_to_words(T0_val, W, k)
    
    T = [T0, B_words]
    for j in range(2, 16):
        Tj = montgomery_mul(T[-1], B_words, N_words, N_prime_words, W, base_size)
        T.append(Tj)
        
    # Ensure L_bits is a multiple of 4
    L_bits = ((L_bits + 3) // 4) * 4
    bin_str = bin(exp_val)[2:]
    if len(bin_str) < L_bits:
        bin_str = bin_str.zfill(L_bits)
    else:
        bin_str = bin_str[-L_bits:]
        
    windows = [int(bin_str[i:i+4], 2) for i in range(0, L_bits, 4)]
    
    # 3. Exponentiation loop
    R = T0
    for w in windows:
        # 4 Squarings
        for _ in range(4):
            R = montgomery_sqr(R, N_words, N_prime_words, W, base_size)
            stats.record_trace('S')
        # 1 Multiplication
        R = montgomery_mul(R, T[w], N_words, N_prime_words, W, base_size)
        stats.record_trace('M')
        
    return R

def encrypt_exp_65537(B_words, N_words, N_prime_words, W, base_size):
    """
    Optimized encryption for e = 65537 (2^16 + 1).
    Performs exactly 16 squarings and 1 multiplication.
    B_words: base in Montgomery form.
    """
    R = B_words
    # 16 Squarings
    for _ in range(16):
        R = montgomery_sqr(R, N_words, N_prime_words, W, base_size)
        stats.record_trace('S')
    # 1 Multiplication by B
    R = montgomery_mul(R, B_words, N_words, N_prime_words, W, base_size)
    stats.record_trace('M')
    return R
