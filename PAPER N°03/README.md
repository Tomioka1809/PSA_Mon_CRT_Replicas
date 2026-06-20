# PAPER N°03 - RSA Sliding Window, Blinding & Side-Channel Attacks

Este proyecto contiene una serie de scripts y experimentos (E1 a E6) enfocados en analizar la implementación de RSA-CRT utilizando la técnica de exponenciación **Sliding Window** y protección por **Blinding**. Además, se evalúan diferentes escenarios de ataque y rendimiento asociados a implementaciones criptográficas.

## Módulos Principales

- `keys.py`: Generación de claves RSA-CRT (usando `sympy`).
- `sliding_window.py`: Implementación del algoritmo de exponenciación Sliding Window.
- `blinding.py`: Aplicación de técnicas de Blinding para prevenir ataques de canal lateral.
- `reversing.py`: Algoritmos para intentar la recuperación de bits de claves.
- `cf_attack.py`: Implementación del ataque de fracciones continuas (Continued Fraction Attack).
- `heninger_shacham.py`: Implementación de Branch and Prune (Heninger-Shacham).
- `trace_noise.py`: Inserción de ruido en trazas simuladas.

## Experimentos

Cada experimento es un script individual que puedes ejecutar para validar las partes teóricas y matemáticas:

- **E1 (`e1.py`)**: Validación del algoritmo Sliding Window (comprobación de secuencias S-M).
- **E2 (`e2.py`)**: Evaluación de la tasa de recuperación de bits (Reversing) frente a diferentes tamaños de ventana `w`.
- **E3 (`e3.py`)**: Análisis de Rendimiento y visualización del costo en multiplicaciones y tiempo (genera una gráfica comparativa).
- **E4 (`e4.py`) a E6 (`e6.py`)**: Experimentos adicionales que prueban el efecto del ruido, ataques a factores, etc.

## Instalación y Configuración (Linux)

Debido a que Arch Linux usa entornos administrados (PEP 668), se debe usar un entorno virtual.

1. **Crear y activar un entorno virtual:**
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```

2. **Instalar dependencias:**
   Todas las dependencias están listadas en el archivo `requirements.txt`.
   ```bash
   pip install --upgrade pip
   pip install -r requirements.txt
   ```

## Ejecución

Una vez que el entorno virtual esté activado y las dependencias instaladas, puedes correr cualquier experimento individualmente.

Por ejemplo, para correr el experimento de rendimiento:
```bash
python e3.py
```
*(Nota: Este experimento generará o actualizará archivos de gráficos locales como `figura_3_replica.png` o `figura_5_replica.png`).*
