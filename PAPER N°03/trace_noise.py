import random

def introduce_noise(seq_str, p_err):
    """
    Simula errores de clasificación en la traza Side-Channel.
    seq_str: secuencia de operaciones 'S' y 'M' separadas por espacios o juntas.
    p_err: probabilidad de que un 'S' se clasifique como 'M' y viceversa.
    """
    seq = seq_str.replace(" ", "")
    noisy_seq = []
    
    for op in seq:
        if random.random() < p_err:
            noisy_seq.append('M' if op == 'S' else 'S')
        else:
            noisy_seq.append(op)
            
    return "".join(noisy_seq)
