def branch_and_prune(N, e, gamma_p, gamma_q, d_prime_p, d_prime_q, p_bits):
    """
    Algoritmo branch-and-prune de Heninger-Shacham extendido.
    Recupera p, q, Dp, Dq de forma bit a bit (Hensel lifting).
    """
    dp_known = d_prime_p[::-1]
    dq_known = d_prime_q[::-1]
    
    def tau(val):
        t = 0
        while (val & 1) == 0 and val > 0:
            val >>= 1
            t += 1
        return t
        
    tau_p = tau(gamma_p)
    tau_q = tau(gamma_q)
    
    # Inicialización de los subexponentes (usando inverso modular)
    Dp_init = pow(e, -1, 1 << (1 + tau_p)) if (1 + tau_p) > 0 else 1
    Dq_init = pow(e, -1, 1 << (1 + tau_q)) if (1 + tau_q) > 0 else 1
    
    # Poda inicial con los bits conocidos
    for j in range(1 + tau_p):
        if j < len(dp_known) and dp_known[j] != 'x':
            if ((Dp_init >> j) & 1) != int(dp_known[j]):
                return []
    for j in range(1 + tau_q):
        if j < len(dq_known) and dq_known[j] != 'x':
            if ((Dq_init >> j) & 1) != int(dq_known[j]):
                return []
                
    # Estado inicial: (p_val, q_val, Dp_val, Dq_val)
    states = [(1, 1, Dp_init, Dq_init)]
    
    for i in range(1, p_bits):
        new_states = []
        for p_val, q_val, Dp_val, Dq_val in states:
            # Ramificar sobre el i-ésimo bit de p
            for p_bit in [0, 1]:
                # 1. Determinar q_bit
                N_rem = (N - p_val * q_val) >> i
                q_bit = (N_rem % 2 - p_bit) % 2
                
                next_p = p_val | (p_bit << i)
                next_q = q_val | (q_bit << i)
                
                # 2. Determinar Dp_bit
                rem_p = (gamma_p * (p_val - 1) + 1 - e * Dp_val) >> (i + tau_p)
                Dp_bit = (rem_p % 2 - p_bit) % 2
                next_Dp = Dp_val | (Dp_bit << (i + tau_p))
                
                # 3. Determinar Dq_bit
                rem_q = (gamma_q * (q_val - 1) + 1 - e * Dq_val) >> (i + tau_q)
                Dq_bit = (rem_q % 2 - q_bit) % 2
                next_Dq = Dq_val | (Dq_bit << (i + tau_q))
                
                # 4. Poda
                valid = True
                if (i + tau_p) < len(dp_known):
                    k_bit = dp_known[i + tau_p]
                    if k_bit != 'x' and int(k_bit) != Dp_bit:
                        valid = False
                        
                if valid and (i + tau_q) < len(dq_known):
                    k_bit = dq_known[i + tau_q]
                    if k_bit != 'x' and int(k_bit) != Dq_bit:
                        valid = False
                        
                if valid:
                    new_states.append((next_p, next_q, next_Dp, next_Dq))
                    
        states = new_states
        if not states:
            break
            
    final_states = []
    for p_val, q_val, Dp_val, Dq_val in states:
        if p_val > 1 and N % p_val == 0:
            final_states.append((p_val, q_val, Dp_val, Dq_val))
            
    return final_states

if __name__ == "__main__":
    from keys import generate_rsa_crt_keys
    from sliding_window import sliding_window_exp
    from reversing import reversing_van_vredendaal
    
    print("--- Sanity Check: Heninger-Shacham Clásico (SIN Blinding) ---")
    keys = generate_rsa_crt_keys(256)
    p, q, dp, dq = keys['p'], keys['q'], keys['dp'], keys['dq']
    w = 5
    
    _, seq_p, _ = sliding_window_exp(2, p, dp, w)
    _, seq_q, _ = sliding_window_exp(2, q, dq, w)
    d_prime_p = reversing_van_vredendaal(seq_p, w)
    d_prime_q = reversing_van_vredendaal(seq_q, w)
    
    gamma_p = keys['kp']
    gamma_q = keys['kq']
    
    states = branch_and_prune(keys['N'], keys['e'], gamma_p, gamma_q, d_prime_p, d_prime_q, 128)
    print(f"Estados recuperados: {len(states)}")
    if states:
        print(f"¿p recuperado correcto? {states[0][0] == p}")
        print(f"¿q recuperado correcto? {states[0][1] == q}")
