from keys import generate_rsa_crt_keys
from sliding_window import sliding_window_exp
from reversing import reversing_van_vredendaal

def debug_pruning():
    keys = generate_rsa_crt_keys(256)
    p, q, dp, dq = keys['p'], keys['q'], keys['dp'], keys['dq']
    N, e = keys['N'], keys['e']
    w = 5
    
    _, seq_p, _ = sliding_window_exp(2, p, dp, w)
    _, seq_q, _ = sliding_window_exp(2, q, dq, w)
    d_prime_p = reversing_van_vredendaal(seq_p, w)
    d_prime_q = reversing_van_vredendaal(seq_q, w)
    
    dp_known = d_prime_p[::-1]
    dq_known = d_prime_q[::-1]
    
    gamma_p, gamma_q = keys['kp'], keys['kq']
    
    def tau(val):
        t = 0
        while (val & 1) == 0 and val > 0:
            val >>= 1; t += 1
        return t
        
    tau_p = tau(gamma_p)
    tau_q = tau(gamma_q)
    
    Dp_init = pow(e, -1, 1 << (1 + tau_p)) if (1 + tau_p) > 0 else 1
    Dq_init = pow(e, -1, 1 << (1 + tau_q)) if (1 + tau_q) > 0 else 1
    
    states = [(1, 1, Dp_init, Dq_init)]
    
    for i in range(1, 128):
        new_states = []
        true_state_survived = False
        true_p_val = p & ((1 << (i+1)) - 1)
        true_q_val = q & ((1 << (i+1)) - 1)
        true_Dp_val = dp & ((1 << (i+1+tau_p)) - 1)
        true_Dq_val = dq & ((1 << (i+1+tau_q)) - 1)
        
        for p_val, q_val, Dp_val, Dq_val in states:
            is_true_parent = (p_val == (p & ((1 << i) - 1)))
            
            for p_bit in [0, 1]:
                N_rem = (N - p_val * q_val) >> i
                q_bit = (N_rem % 2 - p_bit) % 2
                
                next_p = p_val | (p_bit << i)
                next_q = q_val | (q_bit << i)
                
                rem_p = (gamma_p * (p_val - 1) + 1 - e * Dp_val) >> (i + tau_p)
                Dp_bit = (rem_p % 2 - p_bit) % 2
                next_Dp = Dp_val | (Dp_bit << (i + tau_p))
                
                rem_q = (gamma_q * (q_val - 1) + 1 - e * Dq_val) >> (i + tau_q)
                Dq_bit = (rem_q % 2 - q_bit) % 2
                next_Dq = Dq_val | (Dq_bit << (i + tau_q))
                
                valid = True
                fail_reason = ""
                
                if (i + tau_p) < len(dp_known):
                    k_bit = dp_known[i + tau_p]
                    if k_bit != 'x' and int(k_bit) != Dp_bit:
                        valid = False
                        fail_reason += f"Dp mismatch (got {Dp_bit}, expected {k_bit}) "
                        
                if valid and (i + tau_q) < len(dq_known):
                    k_bit = dq_known[i + tau_q]
                    if k_bit != 'x' and int(k_bit) != Dq_bit:
                        valid = False
                        fail_reason += f"Dq mismatch (got {Dq_bit}, expected {k_bit}) "
                        
                if is_true_parent and p_bit == ((p >> i) & 1):
                    if not valid:
                        print(f"TRUE STATE PRUNED at i={i}!")
                        print(f"Reason: {fail_reason}")
                        print(f"true_p_bit={p_bit}, derived_q_bit={q_bit} (actual {(q>>i)&1})")
                        print(f"derived_Dp_bit={Dp_bit} (actual {(dp>>(i+tau_p))&1})")
                        print(f"derived_Dq_bit={Dq_bit} (actual {(dq>>(i+tau_q))&1})")
                    else:
                        true_state_survived = True
                        
                if valid:
                    new_states.append((next_p, next_q, next_Dp, next_Dq))
                    
        states = new_states
        if not true_state_survived:
            print(f"True state lost at step {i}!")
            return

debug_pruning()
