from wordint import get_word, set_word, stats, add_words, sub_words
from operand_scanning import operand_scanning_mul, operand_scanning_sqr

def pad_words(arr, length):
    """Pad or truncate word array `arr` to an exact `length`."""
    res = []
    for i in range(length):
        set_word(res, i, get_word(arr, i))
    return res

def sub_with_sign(X, Y, W):
    """
    Computes |X - Y| and a sign word mask SW.
    SW = 0xFFFF... (all 1s) if X < Y (negative).
    SW = 0 if X >= Y (positive).
    Runs branchlessly to prevent side-channel leaks.
    """
    SW_MASK = (1 << W) - 1
    
    # Compute X - Y and Y - X
    D1, borrow1 = sub_words(X, Y, W)
    D2, borrow2 = sub_words(Y, X, W)
    
    # SW is SW_MASK if borrow1 is 1, else 0
    SW = (-borrow1) & SW_MASK
    
    # Select magnitude branchlessly: (D2 & SW) | (D1 & ~SW)
    L = max(len(D1), len(D2))
    magnitude = []
    for i in range(L):
        d1_w = get_word(D1, i)
        d2_w = get_word(D2, i)
        mag_w = (d2_w & SW) | (d1_w & ~SW)
        set_word(magnitude, i, mag_w)
        
    return magnitude, SW

def add_sub_words_branchless(A, B, SW_prod, W, L):
    """
    Branchless selection of addition or subtraction:
    Computes A - B if SW_prod is 0, and A + B if SW_prod is SW_MASK.
    Used for the Karatsuba middle term reconstruction.
    """
    C = []
    SW_MASK = (1 << W) - 1
    # When SW_prod = 0 (we want A - B): mask = SW_MASK, carry = 1
    # When SW_prod = SW_MASK (we want A + B): mask = 0, carry = 0
    mask = (~SW_prod) & SW_MASK
    carry = (~SW_prod) & 1
    
    for i in range(L):
        ai = get_word(A, i)
        bi = get_word(B, i)
        bi_xor = bi ^ mask
        temp = ai + bi_xor + carry
        carry = temp >> W
        set_word(C, i, temp & SW_MASK)
        stats.record_add_sub(1)
    return C

def karatsuba_mul(A, B, W, base_size):
    """
    Recursive subtractive Karatsuba multiplication.
    Falls back to operand scanning when size <= base_size.
    Always maintains fixed operand sizes to ensure constant execution traces.
    """
    N = max(len(A), len(B))
    if N <= base_size:
        return operand_scanning_mul(A, B, W)
        
    # Pad to equal size N to keep recursion tree shape constant
    A = pad_words(A, N)
    B = pad_words(B, N)
    
    m = N // 2
    
    # Split operands
    AL = [get_word(A, i) for i in range(m)]
    AH = [get_word(A, i) for i in range(m, N)]
    
    BL = [get_word(B, i) for i in range(m)]
    BH = [get_word(B, i) for i in range(m, N)]
    
    # Recursive products
    AH_BH = karatsuba_mul(AH, BH, W, base_size)
    AL_BL = karatsuba_mul(AL, BL, W, base_size)
    
    # Subtractive terms with signs
    Diff_A, SW_A = sub_with_sign(AH, AL, W)
    Diff_B, SW_B = sub_with_sign(BH, BL, W)
    
    # Absolute multiplication
    Prod_mag = karatsuba_mul(Diff_A, Diff_B, W, base_size)
    
    # XOR signs
    SW_prod = SW_A ^ SW_B
    
    # Mid = AH_BH + AL_BL - Prod (signed)
    Sum = add_words(AH_BH, AL_BL, W)
    
    L_mid = max(len(Sum), len(Prod_mag)) + 2
    Sum_padded = pad_words(Sum, L_mid)
    Prod_mag_padded = pad_words(Prod_mag, L_mid)
    
    # Compute Mid = Sum - Prod (if positive) or Sum + Prod (if negative)
    Mid = add_sub_words_branchless(Sum_padded, Prod_mag_padded, SW_prod, W, L_mid)
    
    # Shift and reconstruct
    Mid_shifted = [0] * m + Mid
    AH_BH_shifted = [0] * (2 * m) + AH_BH
    
    R1 = add_words(AL_BL, Mid_shifted, W)
    Result = add_words(R1, AH_BH_shifted, W)
    
    return Result

def karatsuba_sqr(A, W, base_size):
    """
    Recursive subtractive Karatsuba squaring.
    Always maintains fixed operand sizes to ensure constant execution traces.
    """
    N = len(A)
    if N <= base_size:
        return operand_scanning_sqr(A, W)
        
    m = N // 2
    
    AL = [get_word(A, i) for i in range(m)]
    AH = [get_word(A, i) for i in range(m, N)]
    
    AH_sqr = karatsuba_sqr(AH, W, base_size)
    AL_sqr = karatsuba_sqr(AL, W, base_size)
    
    # Magnitude of diff
    Diff, _ = sub_with_sign(AH, AL, W)
    
    # Square magnitude
    Diff_sqr = karatsuba_sqr(Diff, W, base_size)
    
    # Mid = AH_sqr + AL_sqr - Diff_sqr (always subtract since Diff_sqr >= 0)
    Sum = add_words(AH_sqr, AL_sqr, W)
    Mid, _ = sub_words(Sum, Diff_sqr, W)
    
    # Reconstruct
    Mid_shifted = [0] * m + Mid
    AH_sqr_shifted = [0] * (2 * m) + AH_sqr
    
    R1 = add_words(AL_sqr, Mid_shifted, W)
    Result = add_words(R1, AH_sqr_shifted, W)
    
    return Result
