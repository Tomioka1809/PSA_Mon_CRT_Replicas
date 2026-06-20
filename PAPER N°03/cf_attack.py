import math
import itertools

def recover_mask_gcd_complete(Dp1, Dp2, Dp3):
    """
    Sanity check: Recuperación de phi(p) usando GCD con 3 exponentes ciegos completos.
    """
    diff1 = abs(Dp1 - Dp2)
    diff2 = abs(Dp1 - Dp3)
    phi_p = math.gcd(diff1, diff2)
    return phi_p

def cf_convergents(num, den, limit):
    """
    Genera los convergentes (h_i, k_i) de num/den mientras h_i <= limit y k_i <= limit.
    """
    if den == 0: return
    h_prev, h_curr = 0, 1
    k_prev, k_curr = 1, 0
    
    while den != 0:
        a = num // den
        num, den = den, num % den
        
        h_next = a * h_curr + h_prev
        k_next = a * k_curr + k_prev
        
        if h_next > limit or k_next > limit:
            break
            
        yield h_next, k_next
        
        h_prev, h_curr = h_curr, h_next
        k_prev, k_curr = k_curr, k_next

def get_p_candidates(D1, D2, D3, b, p_bits):
    limit = 2**(b-1)
    num = abs(D1 - D3)
    den = abs(D1 - D2)
    
    candidates = []
    for x_prime, y_prime in cf_convergents(num, den, limit):
        if x_prime == 0 and y_prime == 0: continue
        
        if x_prime <= y_prime:
            if x_prime > 0:
                candidates.append(num // x_prime)
        else:
            if y_prime > 0:
                candidates.append(den // y_prime)
                
    # Filtrar por rango válido del primo p
    valid_candidates = []
    for p_prime in candidates:
        if (1 << (p_bits - 1)) < p_prime < (1 << p_bits):
            valid_candidates.append(p_prime)
    return valid_candidates

def valuation_f(alpha):
    if alpha < 1:
        return 11/12 - (31 * alpha) / 60
    elif 1 <= alpha < 2:
        return -1/12 + alpha / 60 + 2 / (3 * alpha**2) - 1 / (5 * alpha**4)
    else:
        return 4 / (3 * alpha**3) - 1 / (alpha**4)

def calculate_valuations(p_candidates, p_bits, b):
    sorted_p = sorted(p_candidates)
    S = 2**(p_bits - 2*b)
    
    valuations = []
    for h in range(len(sorted_p)):
        val = 0
        for omega in [-4, -3, -2, -1, 1, 2, 3, 4]:
            idx = h + omega
            if 0 <= idx < len(sorted_p):
                alpha = abs(sorted_p[h] - sorted_p[idx]) / S
                if alpha > 0:
                    val += valuation_f(alpha)
                else:
                    val += 11/12
        valuations.append((val, sorted_p[h]))
    return valuations

def generate_guesses(d_prime_str, top_k):
    top_part = d_prime_str[:top_k]
    bottom_part = d_prime_str[top_k:].replace('x', '0')
    
    x_indices = [i for i, char in enumerate(top_part) if char == 'x']
    num_x = len(x_indices)
    
    base_top = list(top_part.replace('x', '0'))
    
    guesses = []
    for bits in itertools.product("01", repeat=num_x):
        current_top = base_top.copy()
        for idx, bit in zip(x_indices, bits):
            current_top[idx] = bit
        
        full_str = "".join(current_top) + bottom_part
        guesses.append(int(full_str, 2))
        
    return guesses

def continued_fraction_attack(d_primes, b, p_bits):
    """
    Ataque de fracción continua modificado (Schindler-Wiemers).
    Devuelve la lista de valoraciones ordenada: [(val, p_candidato), ...]
    """
    nu = len(d_primes)
    top_k = 2 * b - 2
    
    exponent_guesses = []
    for d_str in d_primes:
        guesses = generate_guesses(d_str, top_k)
        exponent_guesses.append(guesses)
        
    all_p_candidates = []
    
    for i in range(nu):
        for j in range(i + 1, nu):
            for k in range(j + 1, nu):
                for D1 in exponent_guesses[i]:
                    for D2 in exponent_guesses[j]:
                        for D3 in exponent_guesses[k]:
                            cands = get_p_candidates(D1, D2, D3, b, p_bits)
                            all_p_candidates.extend(cands)
                            
    valuations = calculate_valuations(all_p_candidates, p_bits, b)
    valuations.sort(key=lambda x: x[0], reverse=True)
    return valuations

if __name__ == "__main__":
    from keys import generate_rsa_crt_keys
    from blinding import apply_blinding
    
    print("--- Sanity Check: GCD con exponentes completos ---")
    keys = generate_rsa_crt_keys(256)
    dp, p, q = keys['dp'], keys['p'], keys['q']
    b = 32
    Dp1, _, _, _ = apply_blinding(dp, keys['dq'], p, q, b)
    Dp2, _, _, _ = apply_blinding(dp, keys['dq'], p, q, b)
    Dp3, _, _, _ = apply_blinding(dp, keys['dq'], p, q, b)
    
    phi_p = recover_mask_gcd_complete(Dp1, Dp2, Dp3)
    print(f"phi(p) real      : {p - 1}")
    print(f"phi(p) recuperado: {phi_p}")
    assert phi_p == p - 1 or (p-1) % phi_p == 0, "Fallo en sanity check GCD"
    print("¡Recuperación por GCD exitosa!")
