# RSR Protection and Fault Injection Simulation

This project implements and evaluates protection techniques against fault injection, specifically simulating the behavior of Redundant Shift Registers (RSR) to protect cryptographic operations. It also includes tools for assessing information leakage through TVLA (Test Vector Leakage Assessment).

## Main Features

*   **Modular Operations**: Implementation of protected and unprotected versions of modular multiplication and modular exponentiation.
*   **Asymmetric Cryptography**: Simulation functions for RSA-CRT with and without protection.
*   **Post-Quantum Cryptography (NTT)**: Implementation of the Number Theoretic Transform used in post-quantum schemes such as Kyber, including protected versions.
*   **TVLA Evaluation**: Generation of synthetic traces and application of Welch's t-test to assess resistance against Side-Channel Analysis.
*   **Fault Injection Simulation**: Evaluation of the robustness of the protected operations against random fault injections (bit-flips).
*   **Visualization**: Automatic generation of TVLA plots (`tvla_plots.png`) and fault injection heatmaps (`fault_heatmaps.png`).

## Requirements

The project requires Python 3 and the following dependencies:
- `numpy`
- `gmpy2`
- `matplotlib`

## Installation

Using a virtual environment (`.venv`) is recommended, though optional.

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

## Usage

The main entry point of the project is `main.py`. Running this script performs the following actions in sequence:

1.  **Correctness Verification**: Checks that the protected and unprotected operations (NTT, Mod Op, Mod Mult, Mod Exp, RSA-CRT) produce the same results.
2.  **TVLA Evaluation**: Simulates power/emission traces and runs the TVLA analysis, saving the results to `tvla_plots.png`.
3.  **Fault Injection Simulation**: Runs thousands of tests injecting random faults to quantify the percentage of fault reduction achieved by the protection.
4.  **Heatmap Generation**: Generates visual heatmaps (`fault_heatmaps.png`) showing the fault probability as a function of the duration and start time of the induced glitch.

To run the full test suite:

```bash
python main.py
```

## Project Structure

- `main.py`: Main script orchestrating all tests and simulations.
- `operations.py`: Implementation of the base mathematical operations (protected and unprotected).
- `rsa_crt.py`: RSA-CRT signature and verification implementation.
- `ntt.py`: Number Theoretic Transform implementation.
- `rsr_core.py`: Core Redundant Shift Register logic, including majority voting and random splitting.
- `fault_injection.py`: Utilities for corrupting values and simulating fault injection during operations.
- `tvla.py`: Synthetic trace generation, interpolation and Welch's t-test for leakage assessment.
- `plots.py`: Tools for plotting the TVLA results.
- `heatmaps.py`: Generation of the fault injection heatmaps.
