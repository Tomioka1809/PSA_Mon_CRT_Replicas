def sliding_window_exp(c, N, d, w):
    """
    Sliding window exponentiation left-to-right.
    Returns: m = c^d mod N, sequence string, list of multiplicands
    """
    precomputed = {1: c}
    c2 = pow(c, 2, N)
    curr = c
    for j in range(1, 2**(w-1)):
        curr = (curr * c2) % N
        precomputed[2*j + 1] = curr

    d_bin = bin(d)[2:]
    l = len(d_bin)
    
    res = 1
    seq = []
    multiplicands = []
    
    i = 0
    while i < l:
        if d_bin[i] == '0':
            res = (res * res) % N
            seq.append('S')
            i += 1
        else:
            max_len = min(w, l - i)
            window_len = 1
            for j in range(max_len - 1, -1, -1):
                if d_bin[i + j] == '1':
                    window_len = j + 1
                    break
                    
            window_bits = d_bin[i : i + window_len]
            u = int(window_bits, 2)
            
            for _ in range(window_len):
                res = (res * res) % N
                seq.append('S')
                
            res = (res * precomputed[u]) % N
            seq.append('M')
            multiplicands.append(u)
            
            i += window_len

    # Grouping logic for output display
    grouped = []
    curr_group = []
    for char in seq:
        curr_group.append(char)
        if char == 'M':
            grouped.append("".join(curr_group))
            curr_group = []
    if curr_group:
        grouped.append("".join(curr_group))
        
    return res, " ".join(grouped), multiplicands
