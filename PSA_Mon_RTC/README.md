# PSA-Montgomery-CRT: Securing RSA against Side-Channel Attacks

This repository contains the replication code for **"Securing RSA Algorithm Against Side Channel Attacks"** (Gebali & Magdy, 2025) and our custom extension implementing **PSA-Montgomery-CRT** with Garner's recombination.

## Project Structure

```
psa_montgomery_crt/
├── core/
│   ├── rtl.py                 # Algorithm 1: Right-to-Left (RtL) modular exponentiation
│   ├── ppe.py                 # Algorithm 4: Paired-Permutation Exponentiation (PPE)
│   ├── psa.py                 # Algorithm 5: Permute, Split and Accumulate (PSA)
│   ├── montgomery.py          # Montgomery Context, MonPro, and domain conversions
│   ├── psa_montgomery.py      # PSA Exponentiation with Montgomery Stage 1 and 4
│   └── crt.py                 # RSA-CRT Decryption with Garner's Recombination
├── bench/
│   ├── op_counter.py          # Global weighted operations counter
│   ├── measure.py             # Portable environment metrics checker
│   └── runner.py              # Performance benchmark runner (100 & 1000 trials)
├── tvla/
│   └── tvla.py                # Test Vector Leakage Assessment (Welch's t-test)
├── params/
│   ├── base_params.json       # Generated base parameters for replication
│   ├── rsa_keypair.json       # Generated RSA-2048 keypair parameters
│   └── synthetic_dataset.json # Synthetic evaluation dataset
├── report/
│   ├── figures/               # Comparative evaluation charts
│   ├── tables/                # Markdown tables for benchmarks and synthetic runs
│   └── environment.json       # Checked runtime specifications
└── README.md                  # This documentation file
```

## Setup & Execution

### 1. Requirements
Ensure Python 3.9+ is installed. This project expects its dependencies in a `.venv/`
virtual environment. If `.venv/` doesn't exist yet (or you need to recreate it), create
it and install `requirements.txt` into it:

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

The core required libraries are: `gmpy2`, `numpy`, `pandas`, `scipy`, `matplotlib`, `psutil`, and `tabulate`.

> On Windows, replace `.venv/bin/python3` with `.venv\Scripts\python.exe` in every
> command shown below (steps 2-7).

### 2. Generate Parameters & Keypair
To regenerate base parameters and the RSA-2048 keypair, run:
```bash
.venv/bin/python3 generate_params.py
```

### 3. Generate Synthetic Dataset
To regenerate the synthetic evaluation dataset:
```bash
.venv/bin/python3 generate_synthetic_dataset.py
```

### 4. Run Synthetic Dataset Evaluation
To evaluate all 5 variants across the 300 synthetic cases:
```bash
PYTHONPATH=. .venv/bin/python3 evaluate_synthetic.py
```
This checks correctness, timings, and computes aggregates. The summary table is saved to `report/tables/synthetic_evaluation.md`.

### 5. Run Performance Benchmarks
To run the performance suite of 100 and 1000 trials:
```bash
PYTHONPATH=. .venv/bin/python3 bench/runner.py
```
The resulting comparison tables are saved to `report/tables/benchmark_results.md`.

### 6. Run TVLA Assessment
To run the timing leak test (Welch's t-test with fixed vs. random inputs, $N=1000$):
```bash
PYTHONPATH=. .venv/bin/python3 tvla/tvla.py
```
Outputs are written to `report/tables/tvla_summary.md` and `resultados/tvla_results.json`.

### 7. Generate Plots
To regenerate the performance and security charts:
```bash
PYTHONPATH=. .venv/bin/python3 report/generate_plots.py
```
Plots are saved to `report/figures/`.
