# PSA-Montgomery-CRT: side-channel resistant RSA-2048

Replication code and original contribution for the paper **"Optimization of the PSA
algorithm for side-channel resistant RSA-2048 through the integration of Montgomery
Reduction and the Chinese Remainder Theorem"** (Achahui Jiménez, Chuchon Valdez,
Gallegos Silva, Quispe Llavilla — Advanced Algorithms, UNSAAC).

The repository has two parts: four replications of related works that support each
pillar of the contribution, and the original contribution (**PSA-Montgomery-CRT**),
which integrates Montgomery Reduction and CRT into the randomization scheme of the PSA
algorithm (Gebali & Magdy, 2025) to reduce the computational cost of RSA-2048 decryption
without compromising its resistance to side-channel attacks.

## Repository structure

| Folder | Contents | Replication of |
|---|---|---|
| [`PAPER N°01`](./PAPER%20N°01/) | RtL, PPE and PSA with correctness verification, benchmarking and TVLA (timing and operational); establishes the reference test bench. | Gebali & Magdy (2025), *Securing RSA Algorithm Against Side Channel Attacks* |
| [`PAPER N°02`](./PAPER%20N°02/) | RSR (Random Self-Reducibility) over modular operations, RSA-CRT and NTT; TVLA + simulated fault injection. | Erata et al. (2024), *Systematic Use of Random Self-Reducibility Against Physical Attacks* |
| [`PAPER N°03`](./PAPER%20N°03/) | RSA-CRT with Sliding Window exponentiation, blinding, and bit recovery attacks (Heninger-Shacham, continued fractions). | Ueno & Homma (2023), *How Secure Is Exponent-Blinded RSA-CRT with Sliding Window Exponentiation?* |
| [`PAPER N°04`](./PAPER%20N°04/) | Word-level cost model (operand scanning, Karatsuba, Montgomery, RSA-CRT, blinding) calibrated against an MSP430 profile. | Gulen & Baktir (2023), *Side-Channel Resistant 2048-bit RSA Implementation for WSN/IoT* |
| [`PSA_Mon_RTC`](./PSA_Mon_RTC/) | **Original contribution**: PSA-Montgomery-CRT — implementation, synthetic test bench (300 cases), benchmarks, TVLA and generation of the paper's reports/figures. | — |

Each folder is a standalone Python project with its own `README.md`,
`requirements.txt` and virtual environment (`.venv/`) — they do not share dependencies
with each other.

## Common requirements

All projects use Python 3 and, for the most part, [`gmpy2`](https://gmpy2.readthedocs.io/)
for multiple-precision arithmetic. Each folder documents in its own README how to create
its `.venv` (Linux/macOS and Windows) and install its dependencies — there is no single
shared environment for the whole repository.

## Where to start

- To understand the contribution and its results: [`PSA_Mon_RTC/README.md`](./PSA_Mon_RTC/README.md).
- To reproduce the baseline work that motivates the project: [`PAPER N°01/README.md`](./PAPER%20N°01/README.md).

## Source code

https://github.com/Tomioka1809/PSA_Mon_RTC_Replicas
