# PAPER N°03 - RSA Sliding Window, Blinding & Side-Channel Attacks

This project contains a series of scripts and experiments (E1 to E6) focused on analyzing the RSA-CRT implementation using the **Sliding Window** exponentiation technique and **Blinding** protection. It also evaluates different attack and performance scenarios associated with cryptographic implementations.

## Main Modules

- `keys.py`: RSA-CRT key generation (using `sympy`).
- `sliding_window.py`: Implementation of the Sliding Window exponentiation algorithm.
- `blinding.py`: Application of Blinding techniques to prevent side-channel attacks.
- `reversing.py`: Algorithms for attempting key bit recovery.
- `cf_attack.py`: Implementation of the Continued Fraction Attack.
- `heninger_shacham.py`: Implementation of Branch and Prune (Heninger-Shacham).
- `trace_noise.py`: Noise insertion into simulated traces.

## Experiments

Each experiment is a standalone script you can run to validate the theoretical and mathematical parts:

- **E1 (`e1.py`)**: Validation of the Sliding Window algorithm (S-M sequence check).
- **E2 (`e2.py`)**: Evaluation of the bit recovery (Reversing) rate against different window sizes `w`.
- **E3 (`e3.py`)**: Performance analysis and visualization of the cost in multiplications and time (generates a comparative plot).
- **E4 (`e4.py`) to E6 (`e6.py`)**: Additional experiments testing the effect of noise, attacks on factors, etc.

## Installation and Setup

On distributions with managed environments (e.g. Arch Linux, PEP 668) using a virtual
environment is mandatory; on other systems it is equally recommended in order to isolate
the dependencies.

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

All dependencies are listed in `requirements.txt`.

## Execution

Once the virtual environment is activated and the dependencies are installed, you can run any experiment individually.

For example, to run the performance experiment:
```bash
python e3.py
```
*(Note: This experiment will generate or update local plot files such as `figura_3_replica.png` or `figura_5_replica.png`.)*
