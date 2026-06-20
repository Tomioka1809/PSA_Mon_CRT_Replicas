from sliding_window import sliding_window_exp

def run_e1():
    print("--- Experimento E1: Validación de Sliding Window ---")
    c = 2 # base arbitraria
    N = 1000000000 # N arbitrario
    d = 0xDA867 # (1101 1010 1000 0110 0111)_2
    w = 4
    
    # Verificar longitud de bits
    d_bin = bin(d)[2:]
    print(f"Exponente d (binario): {d_bin} (longitud {len(d_bin)} bits)")
    
    m, seq, mults = sliding_window_exp(c, N, d, w)
    
    print(f"\nSecuencia S-M generada:")
    print(seq)
    print(f"\nMultiplicandos usados:")
    print([f"c^{u}" for u in mults])
    
    # Verificación matemática
    m_expected = pow(c, d, N)
    print(f"\n¿Coincide con pow(c, d, N)? {'Sí' if m == m_expected else 'No'}")
    assert m == m_expected
    
    # Comparar con el paper
    paper_seq = "SSSSM SSSM SSM SSSSSSM SSSSM"
    paper_mults = [13, 5, 1, 3, 7]
    print(f"\nSecuencia del paper  : {paper_seq}")
    print(f"Multiplicandos paper : {[f'c^{u}' for u in paper_mults]}")
    
    print("\nNota: La secuencia generada produce SSSSSM al final (5 S) en lugar de SSSSM (4 S)")
    print("porque un exponente de 20 bits con esta implementación realiza exactamente 20 squarings.")
    print("Si el paper esperaba 19 squarings, probablemente omitieron el squaring del bit MSB")
    print("inicializando res = c^u. Mantenemos 20 para conservar la matemática exacta desde res=1.")

if __name__ == "__main__":
    run_e1()
