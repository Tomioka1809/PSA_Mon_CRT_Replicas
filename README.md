# PSA-Montgomery-CRT: RSA-2048 resistente a ataques de canal lateral

Código de replicación y aporte propio para el artículo **"Optimización del algoritmo PSA
para RSA-2048 resistente a ataques de canal lateral mediante la integración de
Montgomery Reduction y el Teorema Chino del Resto"** (Achahui Jiménez, Chuchon Valdez,
Gallegos Silva, Quispe Llavilla — Algoritmos Avanzados, UNSAAC).

El repositorio tiene dos partes: cuatro réplicas de trabajos relacionados que sustentan
cada pilar del aporte, y el aporte propio (**PSA-Montgomery-CRT**), que integra
Reducción de Montgomery y CRT dentro del esquema de aleatorización del algoritmo PSA
(Gebali & Magdy, 2025) para reducir el costo computacional del descifrado RSA-2048 sin
comprometer su resistencia frente a ataques de canal lateral.

## Estructura del repositorio

| Carpeta | Contenido | Réplica de |
|---|---|---|
| [`PAPER N°01`](./PAPER%20N°01/) | RtL, PPE y PSA con verificación de correctitud, benchmarking y TVLA (temporal y operacional); fija el banco de pruebas de referencia. | Gebali & Magdy (2025), *Securing RSA Algorithm Against Side Channel Attacks* |
| [`PAPER N°02`](./PAPER%20N°02/) | RSR (Random Self-Reducibility) sobre operaciones modulares, RSA-CRT y NTT; TVLA + inyección de fallos simulada. | Erata et al. (2024), *Systematic Use of Random Self-Reducibility Against Physical Attacks* |
| [`PAPER N°03`](./PAPER%20N°03/) | RSA-CRT con exponenciación Sliding Window, blinding, y ataques de recuperación de bits (Heninger-Shacham, fracciones continuas). | Ueno & Homma (2023), *How Secure Is Exponent-Blinded RSA-CRT with Sliding Window Exponentiation?* |
| [`PAPER N°04`](./PAPER%20N°04/) | Modelo de costo a nivel de palabra (operand scanning, Karatsuba, Montgomery, RSA-CRT, blinding) calibrado contra un perfil MSP430. | Gulen & Baktir (2023), *Side-Channel Resistant 2048-bit RSA Implementation for WSN/IoT* |
| [`PSA_Mon_RTC`](./PSA_Mon_RTC/) | **Aporte propio**: PSA-Montgomery-CRT — implementación, banco de pruebas sintético (300 casos), benchmarks, TVLA y generación de reportes/gráficos del paper. | — |

Cada carpeta es un proyecto Python independiente con su propio `README.md`,
`requirements.txt` y entorno virtual (`.venv/`) — no comparten dependencias entre sí.

## Requisitos comunes

Todos los proyectos usan Python 3 y, en su mayoría, [`gmpy2`](https://gmpy2.readthedocs.io/)
para aritmética de precisión múltiple. Cada carpeta documenta en su propio README cómo
crear su `.venv` (Linux/macOS y Windows) e instalar sus dependencias — no hay un único
entorno compartido para todo el repositorio.

## Por dónde empezar

- Para entender el aporte y sus resultados: [`PSA_Mon_RTC/README.md`](./PSA_Mon_RTC/README.md).
- Para reproducir el trabajo base que motiva el proyecto: [`PAPER N°01/README.md`](./PAPER%20N°01/README.md).

## Código fuente

https://github.com/Tomioka1809/PSA_Mon_RTC_Replicas
