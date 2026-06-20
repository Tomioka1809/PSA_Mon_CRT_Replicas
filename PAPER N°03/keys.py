import sympy

def generate_rsa_crt_keys(n_bits=256, e=65537):
    """
    Genera claves RSA-CRT y parámetros adicionales kp, kq.
    """
    p_bits = n_bits // 2
    q_bits = n_bits - p_bits
    
    # Generate primes
    p = sympy.randprime(2**(p_bits-1), 2**p_bits - 1)
    q = sympy.randprime(2**(q_bits-1), 2**q_bits - 1)
    
    # Ensure p != q and (p-1) and (q-1) are coprime to e
    while p == q or (p - 1) % e == 0 or (q - 1) % e == 0:
        p = sympy.randprime(2**(p_bits-1), 2**p_bits - 1)
        q = sympy.randprime(2**(q_bits-1), 2**q_bits - 1)
        
    N = p * q
    phi_N = (p - 1) * (q - 1)
    
    # Calculate d
    d = sympy.mod_inverse(e, phi_N)
    
    # Calculate CRT sub-exponents
    dp = d % (p - 1)
    dq = d % (q - 1)
    
    # Calculate kp and kq such that e*dp = kp*(p-1) + 1
    kp = (e * dp - 1) // (p - 1)
    kq = (e * dq - 1) // (q - 1)
    
    # Verification as requested
    assert e * dp == kp * (p - 1) + 1
    assert e * dq == kq * (q - 1) + 1
    assert kp < e
    assert kq < e
    
    return {
        'N': N, 'e': e, 'd': d,
        'p': p, 'q': q,
        'dp': dp, 'dq': dq,
        'kp': kp, 'kq': kq
    }

if __name__ == "__main__":
    keys = generate_rsa_crt_keys(256)
    print("Keys generated successfully!")
    print(f"p: {keys['p']}")
    print(f"q: {keys['q']}")
    print(f"kp: {keys['kp']}, kq: {keys['kq']}")
