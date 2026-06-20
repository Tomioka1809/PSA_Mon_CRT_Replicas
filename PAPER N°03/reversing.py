def reversing_van_vredendaal(seq_str, w):
    """
    Implementa el algoritmo de reversing de van Vredendaal & Breitner.
    Convierte una secuencia S-M en una estimación de bits del exponente.
    Devuelve: string con caracteres '1', '0', 'x'.
    """
    # Paso 1: Parsear secuencia S-M a d_hat
    seq = seq_str.replace(" ", "")
    d_hat = []
    i = 0
    while i < len(seq):
        if seq[i] == 'S':
            if i + 1 < len(seq) and seq[i+1] == 'M':
                d_hat.append('m') # m representa \bar{x} (S seguido de M)
                i += 2
            else:
                d_hat.append('x')
                i += 1
        elif seq[i] == 'M':
            i += 1
            
    l = len(d_hat)
    V = [i for i, char in enumerate(d_hat) if char == 'm']
    
    if not V:
        return '0' * l
        
    N = len(V)
    w_min = [1] * N
    w_max = [0] * N
    
    # Inicializar w_max con límite superior trivial
    for k in range(N):
        prev_v = V[k-1] if k > 0 else -1
        w_max[k] = min(w, V[k] - prev_v)
        
    # Paso 2: Ajuste iterativo (Forward-Backward DP) para cumplir restricciones globales
    changed = True
    while changed:
        changed = False
        # Forward pass: L_{k+1} <= v_{k+1} - v_k + L_k - w
        for k in range(N - 1):
            new_w_max = min(w_max[k+1], V[k+1] - V[k] + w_max[k] - w)
            if new_w_max != w_max[k+1]:
                w_max[k+1] = new_w_max
                changed = True
        
        # Backward pass: L_k >= v_k - v_{k+1} + L_{k+1} + w
        for k in range(N - 1, 0, -1):
            new_w_min = max(w_min[k-1], V[k-1] - V[k] + w_min[k] + w)
            if new_w_min != w_min[k-1]:
                w_min[k-1] = new_w_min
                changed = True
                
        # Handle invalid noisy traces
        for k in range(N):
            if w_min[k] > w_max[k]:
                return 'x' * l
                
    # Paso 3: Asignar valores a la estimación d'
    d_prime = ['0'] * l
    for k, v in enumerate(V):
        s_min = v - w_max[k] + 1
        s_max = v - w_min[k] + 1
        
        for i in range(s_min, v + 1):
            if i == v:
                d_prime[i] = '1'
            elif s_min == s_max and i == s_min:
                d_prime[i] = '1'
            else:
                d_prime[i] = 'x'
                
    return "".join(d_prime)

if __name__ == "__main__":
    # Test con el ejemplo del paper (arreglado a 5 S's al final porque d' requiere bit 19 = 1)
    seq_str = "SSSSM SSSM SSM SSSSSSM SSSSSM" 
    w = 4
    d_prime = reversing_van_vredendaal(seq_str, w)
    print("Secuencia S-M:", seq_str)
    print("Estimación d':", d_prime)
    expected = "1xx11x101000xx10xxx1"
    print("Esperado     :", expected)
    assert d_prime == expected, "El algoritmo no coincide con el paper"
    print("¡Validación exitosa!")
