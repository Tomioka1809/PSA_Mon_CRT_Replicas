# RSR Protection and Fault Injection Simulation

Este proyecto implementa y evalúa técnicas de protección contra inyección de fallos, específicamente simulando el comportamiento de Redundant Shift Registers (RSR) para proteger operaciones criptográficas. Además, incluye herramientas para la evaluación de fugas de información a través de TVLA (Test Vector Leakage Assessment).

## Características Principales

*   **Operaciones Modulares**: Implementación de versiones protegidas y no protegidas de multiplicación modular y exponenciación modular.
*   **Criptografía Asimétrica**: Funciones de simulación para RSA-CRT con y sin protección.
*   **Criptografía Post-Cuántica (NTT)**: Implementación de la Transformada Teórica de Números (Number Theoretic Transform) utilizada en esquemas post-cuánticos como Kyber, incluyendo versiones protegidas.
*   **Evaluación TVLA**: Generación de trazas sintéticas y aplicación del Test de Welch (t-test) para evaluar la resistencia contra análisis de canal lateral (Side-Channel Analysis).
*   **Simulación de Inyección de Fallos**: Evaluación de la robustez de las operaciones protegidas frente a inyecciones de fallos aleatorios (bit-flips).
*   **Visualización**: Generación automática de gráficos TVLA (`tvla_plots.png`) y mapas de calor (heatmaps) de inyección de fallos (`fault_heatmaps.png`).

## Requisitos

El proyecto requiere Python 3 y las siguientes dependencias:
- `numpy`
- `gmpy2`
- `matplotlib`

## Instalación

Se recomienda usar un entorno virtual (`.venv`), aunque es opcional.

**Linux / macOS:**
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

**Windows (cmd):**
```cmd
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

**Windows (PowerShell):**
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Uso

El punto de entrada principal del proyecto es `main.py`. Al ejecutar este script, se realizarán las siguientes acciones de forma secuencial:

1.  **Verificación de Correctitud**: Comprueba que las operaciones protegidas y no protegidas (NTT, Mod Op, Mod Mult, Mod Exp, RSA-CRT) produzcan los mismos resultados.
2.  **Evaluación TVLA**: Simula trazas de consumo/emisión y ejecuta el análisis TVLA, guardando los resultados en `tvla_plots.png`.
3.  **Simulación de Inyección de Fallos**: Realiza miles de pruebas inyectando fallos aleatorios para cuantificar el porcentaje de reducción de fallos al usar la protección.
4.  **Generación de Mapas de Calor**: Genera mapas de calor visuales (`fault_heatmaps.png`) que muestran la probabilidad de fallo en función de la duración y el momento de inicio del "glitch" (fallo inducido).

Para ejecutar todo el conjunto de pruebas:

```bash
python main.py
```

## Estructura del Proyecto

- `main.py`: Script principal que orquesta todas las pruebas y simulaciones.
- `operations.py`: Implementación de las operaciones matemáticas base (protegidas y no protegidas).
- `rsa_crt.py`: Implementación de firma y verificación RSA-CRT.
- `ntt.py`: Implementación de la Number Theoretic Transform.
- `rsr_core.py`: Lógica principal del Redundant Shift Register, incluyendo votación mayoritaria y división aleatoria.
- `fault_injection.py`: Utilidades para corromper valores y simular inyección de fallos durante las operaciones.
- `tvla.py`: Generación de trazas sintéticas, interpolación y test de Welch para la evaluación de fugas.
- `plots.py`: Herramientas para graficar los resultados de TVLA.
- `heatmaps.py`: Generación de los mapas de calor de inyección de fallos.
