from wordint import get_word, set_word, stats

def operand_scanning_mul(A, B, W):
    """
    Computes A * B using schoolbook (operand scanning) multiplication.
    A, B: lists of W-bit words.
    Returns: list of words representing the product.
    Strictly constant-time (no value-dependent branches/loops or cleaning).
    """
    N = len(A)
    M = len(B)
    C = [0] * (N + M)
    mask = (1 << W) - 1
    
    for i in range(N):
        carry = 0
        ai = get_word(A, i)
        for j in range(M):
            bj = get_word(B, j)
            cij = get_word(C, i + j)
            prod = ai * bj
            stats.record_mul(1)
            
            temp = cij + prod + carry
            stats.record_add_sub(2)
            carry = temp >> W
            set_word(C, i + j, temp & mask)
        # Always write the carry word, even if it is 0
        set_word(C, i + M, carry)
            
    return C

def operand_scanning_sqr(A, W):
    """
    Computes A^2 using optimized schoolbook (operand scanning) squaring.
    Avoids redundant cross-product word multiplications.
    Strictly constant-time (no value-dependent branches/loops or cleaning).
    """
    N = len(A)
    T = [0] * (2 * N)
    mask = (1 << W) - 1
    
    # 1. Compute sum of cross-products A_i * A_j for i < j
    for i in range(N):
        carry = 0
        ai = get_word(A, i)
        for j in range(i + 1, N):
            aj = get_word(A, j)
            t_ij = get_word(T, i + j)
            prod = ai * aj
            stats.record_mul(1)
            
            temp = t_ij + prod + carry
            stats.record_add_sub(2)
            carry = temp >> W
            set_word(T, i + j, temp & mask)
        # Always write the carry
        set_word(T, i + N, carry)
            
    # 2. Double the cross-product sum: T = T << 1
    carry = 0
    for i in range(2 * N):
        ti = get_word(T, i)
        temp = (ti << 1) + carry
        carry = temp >> W
        set_word(T, i, temp & mask)
        stats.record_add_sub(1)
    # Always write the carry
    set_word(T, 2 * N, carry)
        
    # 3. Add diagonal squares A_i^2 at index 2*i
    for i in range(N):
        ai = get_word(A, i)
        prod = ai * ai
        stats.record_mul(1)
        
        prod_l = prod & mask
        prod_h = prod >> W
        
        # Add prod_l to T[2*i]
        t_2i = get_word(T, 2 * i)
        temp = t_2i + prod_l
        carry = temp >> W
        set_word(T, 2 * i, temp & mask)
        stats.record_add_sub(1)
        
        # Add prod_h + carry to T[2*i+1]
        t_2i1 = get_word(T, 2 * i + 1)
        temp = t_2i1 + prod_h + carry
        carry = temp >> W
        set_word(T, 2 * i + 1, temp & mask)
        stats.record_add_sub(2)
        
        # Propagate carry to the end of the array (up to index 2*N)
        for k in range(2 * i + 2, 2 * N + 1):
            tk = get_word(T, k)
            temp = tk + carry
            carry = temp >> W
            set_word(T, k, temp & mask)
            stats.record_add_sub(1)
            
    return T
