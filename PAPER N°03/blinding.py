import random

def apply_blinding(dp, dq, p, q, b):
    """
    Aplica exponent blinding a los subexponentes dp, dq.
    b: longitud en bits de la máscara aleatoria.
    Devuelve: Dp, Dq, rp, rq
    """
    # Generar máscaras rp y rq de exactamente b bits
    rp = random.randint(2**(b-1), 2**b - 1)
    rq = random.randint(2**(b-1), 2**b - 1)
    
    Dp = dp + rp * (p - 1)
    Dq = dq + rq * (q - 1)
    
    return Dp, Dq, rp, rq

if __name__ == "__main__":
    # Test simple
    from keys import generate_rsa_crt_keys
    keys = generate_rsa_crt_keys(256)
    Dp, Dq, rp, rq = apply_blinding(keys['dp'], keys['dq'], keys['p'], keys['q'], 16)
    print(f"rp (16 bits): {bin(rp)}")
    print(f"rq (16 bits): {bin(rq)}")
    
    # Verificación del teorema de Euler: c^Dp = c^dp mod p
    c = 12345
    assert pow(c, Dp, keys['p']) == pow(c, keys['dp'], keys['p'])
    print("Blinding verificado con Teorema de Euler.")
