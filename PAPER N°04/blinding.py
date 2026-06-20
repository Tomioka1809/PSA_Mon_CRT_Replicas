import random

def init_message_blinding(d_val, N_val):
    """
    Initializes a message blinding pair (Vi, Vf) such that Vi^d * Vf = 1 mod N.
    """
    while True:
        Vi = random.randint(2, N_val - 1)
        # Check if Vi is coprime to N
        # We can use native math
        import math
        if math.gcd(Vi, N_val) == 1:
            break
            
    # Compute Vi^d mod N
    Vid = pow(Vi, d_val, N_val)
    # Compute Vf = (Vi^d)^-1 mod N
    Vf = pow(Vid, -1, N_val)
    return Vi, Vf

def refresh_blinding_pair(Vi, Vf, N_val):
    """
    Refreshes the blinding pair by squaring:
    Vi = Vi^2 mod N, Vf = Vf^2 mod N
    """
    Vi_new = (Vi * Vi) % N_val
    Vf_new = (Vf * Vf) % N_val
    return Vi_new, Vf_new

def blind_ciphertext(C_val, Vi, N_val):
    """
    Blinds ciphertext C by multiplying it with Vi mod N:
    C_blind = C * Vi mod N
    """
    return (C_val * Vi) % N_val

def unblind_message(M_blind, Vf, N_val):
    """
    Unblinds decrypted message by multiplying it with Vf mod N:
    M = M_blind * Vf mod N
    """
    return (M_blind * Vf) % N_val

def blind_exponent(dp, dq, p, q, r_bits=32):
    """
    Blinds the CRT exponents dp, dq:
    d'p = dp + r1 * (p - 1)
    d'q = dq + r2 * (q - 1)
    r1, r2 are random r_bits-bit integers.
    """
    r1 = random.getrandbits(r_bits)
    r2 = random.getrandbits(r_bits)
    dp_blind = dp + r1 * (p - 1)
    dq_blind = dq + r2 * (q - 1)
    return dp_blind, dq_blind
