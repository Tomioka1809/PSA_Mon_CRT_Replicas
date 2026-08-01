# Exponentiation Algorithm Evaluator and TVLA

This project is a benchmarking and security analysis tool for modular exponentiation algorithms used in cryptography. Three different algorithms are evaluated and compared:
- **RtL (Right-to-Left)**
- **PPE**
- **PSA**

The analysis includes correctness verification, runtime performance testing and evaluation of side-channel attack resistance through the **TVLA (Test Vector Leakage Assessment)** methodology. In addition, the project generates simulated hardware metrics.

## Features

1. **Correctness Verification**: Ensures that the three algorithms produce the same result as a standard exponentiation.
2. **Timing Benchmarking**: Measures execution time over multiple iterations (e.g. 100 and 1000 iterations), generating comparative plots.
3. **TVLA Analysis (Timing and Operational)**:
   - Runs the timing-based TVLA test to detect potential information leakage.
   - Runs an operational TVLA test evaluating internal operation sequences (such as multiplications and squarings).
4. **Simulated Hardware Metrics**: Generates visualizations of hardware behavior for attributes such as frequency, energy, cycles and IPC.

## Requirements

The project requires **Python 3** and the following libraries, which are listed in `requirements.txt`:
- `gmpy2` (for multiple-precision arithmetic)
- `numpy`
- `matplotlib`
- `scipy`
- `psutil`

## Installation and Setup

Using a virtual environment (`.venv`) is recommended to install the dependencies in
isolation.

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

## Execution

To run all the tests and security evaluations and generate the plots, simply run the main file inside the virtual environment:

```bash
python main.py
```

## Program Output

The script prints to the console whether the algorithms pass or fail the standard TVLA threshold ($|t| \le 4.5$).

It also generates several image files (plots) in the project folder:
- `tiempo_100runs.png` / `tiempo_1000runs.png`: Execution time comparison.
- `freq.png`: Frequency simulation.
- `acyc.png`: Cycle simulation.
- `ipc.png`: Instructions per cycle (IPC) simulation.
- `energy.png`: Energy consumption simulation.
- `temp.png`: Temperature simulation.
