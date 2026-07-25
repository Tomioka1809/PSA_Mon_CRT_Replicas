# Cryptographic Evaluation Framework (Word-Level Arithmetic)

A Python-based framework for evaluating and benchmarking cryptographic operations at the word level. This project implements fundamental multiprecision arithmetic algorithms, modular arithmetic, RSA with CRT, and blinding countermeasures, along with a cost model for estimating CPU cycles.

## Features

- **Multiprecision Arithmetic**: Operand scanning and Karatsuba multiplication.
- **Modular Arithmetic**: Montgomery reduction, multiplication, and squaring.
- **Exponentiation**: Sliding window method.
- **RSA-CRT**: RSA implementation using the Chinese Remainder Theorem.
- **Countermeasures**: Cryptographic blinding to prevent timing and side-channel attacks.
- **Cost Modeling**: Built-in cost model (`cost_model.py`) for accurate CPU cycle estimation based on word-level operations.
- **Benchmarking Suite**: Automated experiments (`run_all.py`) for evaluating performance, statistical stability, and execution time.

## Project Structure

- `wordint.py`: Core word-level integer representation and statistics tracking.
- `operand_scanning.py`: Standard operand scanning multiplication and squaring.
- `karatsuba.py`: Karatsuba multiplication and squaring.
- `montgomery.py`: Montgomery arithmetic operations.
- `sliding_window.py`: Sliding window exponentiation.
- `rsa_crt.py`: RSA decryption using CRT.
- `blinding.py`: Message and exponent blinding techniques.
- `cost_model.py`: Cost modeling, profiles, and calibration tools.
- `run_all.py`: Main execution script to run benchmarks and experiments.
- `out/`: Directory where execution statistics, CSV logs, and plot images are saved.

## Installation

We recommend using a virtual environment (`.venv`) to install the required dependencies.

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

### Dependencies

Most modules use the Python Standard Library. However, the `requirements.txt` includes optional packages that provide extended capabilities:
- `matplotlib`: For generating plot visuals of the experiment results.
- `gmpy2`: For high-performance verification speedups.

## Usage

The main entry point for running benchmarks is `run_all.py`. You can execute different predefined experiments (`e1` to `e7`) or run all of them.

```bash
# Display help and available options
python run_all.py -h

# Run a specific experiment (e.g., e1)
python run_all.py e1

# Run all experiments
python run_all.py all

# Run experiments with cost model calibration
python run_all.py all --calibrate
```

## Output

The framework outputs its results to the console and generates detailed logs in the `out/` directory, which can include both `.csv` reports and `.png` plots (if `matplotlib` is installed) to visualize the experiment benchmarks.
