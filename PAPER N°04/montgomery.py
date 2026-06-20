from wordint import get_word, set_word, stats, add_words, sub_words, int_to_words, words_to_int
from karatsuba import karatsuba_mul, karatsuba_sqr, pad_words

def compute_n_prime(N_val, W, k):
    """
    Computes N' = -N^-1 mod 2^(k*W) using Python native integers.
    This is a precomputation step.
    """
    r_val = 1 << (k * W)
    # Compute modular inverse
    inv = pow(N_val, -1, r_val)
    return (r_val - inv) % r_val

def montgomery_reduce(T, N, N_prime, W, base_size):
    """
    Computes Montgomery reduction: T * r^-1 mod N.
    Always returns a word list of exactly length k (no leading zero removal)
    to ensure constant execution traces.
    """
    k = len(N)
    SW_MASK = (1 << W) - 1
    
    # 1. T2 = (T * N') mod r
    T_low = pad_words(T, k)
    T2 = karatsuba_mul(T_low, N_prime, W, base_size)
    T2 = pad_words(T2, k)
    
    # 2. T_add = T2 * N
    T_add = karatsuba_mul(T2, N, W, base_size)
    
    # 3. T_sum = T + T_add
    T_sum = add_words(T, T_add, W)
    
    # 4. T_red = T_sum / r (discard low k words)
    T_red = T_sum[k:]
    # Pad T_red to k + 1 words (since T_red < 2N)
    T_red_padded = pad_words(T_red, k + 1)
    N_padded = pad_words(N, k + 1)
    
    # 5. Constant-time conditional subtraction: T_red - (N & mask)
    # Trial subtraction to find borrow
    _, borrow = sub_words(T_red_padded, N_padded, W)
    
    # If borrow == 1 (T_red < N): mask = 0
    # If borrow == 0 (T_red >= N): mask = SW_MASK
    mask = (borrow - 1) & SW_MASK
    
    N_masked = []
    for i in range(k + 1):
        nw = get_word(N_padded, i)
        set_word(N_masked, i, nw & mask)
        
    result, _ = sub_words(T_red_padded, N_masked, W)
    # Always return exactly k words to ensure operand lengths stay constant-time
    return pad_words(result, k)

def montgomery_mul(A, B, N, N_prime, W, base_size):
    """
    Montgomery multiplication: A * B * r^-1 mod N.
    """
    k = len(N)
    A_pad = pad_words(A, k)
    B_pad = pad_words(B, k)
    T = karatsuba_mul(A_pad, B_pad, W, base_size)
    return montgomery_reduce(T, N, N_prime, W, base_size)

def montgomery_sqr(A, N, N_prime, W, base_size):
    """
    Montgomery squaring: A^2 * r^-1 mod N.
    """
    k = len(N)
    A_pad = pad_words(A, k)
    T = karatsuba_sqr(A_pad, W, base_size)
    return montgomery_reduce(T, N, N_prime, W, base_size)
