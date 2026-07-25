# Evaluador de Algoritmos de Exponenciación y TVLA

Este proyecto es una herramienta de benchmarking y análisis de seguridad para algoritmos de exponenciación modular utilizados en criptografía. Se evalúan y comparan tres algoritmos diferentes:
- **RtL (Right-to-Left)**
- **PPE**
- **PSA**

El análisis incluye verificación de correctitud, pruebas de rendimiento en tiempo de ejecución y evaluación de la resistencia a ataques de canal lateral a través de la metodología **TVLA (Test Vector Leakage Assessment)**. Adicionalmente, el proyecto genera métricas de hardware simuladas.

## Características

1. **Verificación de Correctitud**: Asegura que los tres algoritmos producen el mismo resultado frente a una exponenciación estándar.
2. **Benchmarking de Tiempos**: Mide el tiempo de ejecución en múltiples iteraciones (ej. 100 y 1000 iteraciones) generando gráficos comparativos.
3. **Análisis TVLA (Timing y Operacional)**: 
   - Realiza el test TVLA basado en tiempo para detectar posibles fugas de información.
   - Realiza un test TVLA operacional evaluando secuencias de operaciones internas (como multiplicaciones y elevaciones al cuadrado).
4. **Métricas de Hardware Simuladas**: Genera visualizaciones sobre el comportamiento en hardware para atributos como frecuencia, energía, ciclos e IPC.

## Requisitos

El proyecto requiere **Python 3** y las siguientes bibliotecas, las cuales están listadas en el `requirements.txt`:
- `gmpy2` (para aritmética de precisión múltiple)
- `numpy`
- `matplotlib`
- `scipy`
- `psutil`

## Instalación y Configuración

Se recomienda utilizar un entorno virtual (`.venv`) para instalar las dependencias de
manera aislada.

**Linux / macOS:**
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

**Windows (cmd):**
```cmd
python -m venv .venv
.venv\Scripts\activate
pip install --upgrade pip
pip install -r requirements.txt
```

**Windows (PowerShell):**
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install --upgrade pip
pip install -r requirements.txt
```

## Ejecución

Para ejecutar todas las pruebas, evaluaciones de seguridad y generar los gráficos, simplemente ejecuta el archivo principal dentro del entorno virtual:

```bash
python main.py
```

## Salida del Programa

El script mostrará en la consola si los algoritmos pasan o fallan el umbral estandarizado del TVLA ($|t| \le 4.5$). 

Además, generará varios archivos de imagen (gráficos) en la carpeta del proyecto:
- `tiempo_100runs.png` / `tiempo_1000runs.png`: Comparación de tiempos de ejecución.
- `freq.png`: Simulación de frecuencia.
- `acyc.png`: Simulación de ciclos.
- `ipc.png`: Simulación de instrucciones por ciclo (IPC).
- `energy.png`: Simulación de consumo energético.
- `temp.png`: Simulación de temperatura.
