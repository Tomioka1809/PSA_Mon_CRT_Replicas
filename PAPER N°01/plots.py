import matplotlib.pyplot as plt
import numpy as np

def graficar_trazas(trazas_dict, titulo, ylabel, filename):
    """trazas_dict = {'RtL': array, 'PPE': array, 'PSA': array}"""
    plt.figure(figsize=(10, 4))
    colores = {'RtL': 'orange', 'PPE': 'blue', 'PSA': 'green'}
    for nombre, traza in trazas_dict.items():
        t = np.linspace(0, 0.06, len(traza))
        plt.plot(t, traza, label=nombre,
                 color=colores[nombre], linewidth=0.7, alpha=0.8)
    plt.xlabel("Time (s)")
    plt.ylabel(ylabel)
    plt.title(titulo)
    plt.legend()
    plt.tight_layout()
    plt.savefig(filename, dpi=150)
    plt.show()
    print(f"Guardado: {filename}")