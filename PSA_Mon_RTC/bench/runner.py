# bench/runner.py

import os
import json
import time
import numpy as np
import pandas as pd
import gmpy2
from core.rtl import rtl
from core.ppe import ppe
from core.psa import psa
from core.psa_montgomery import psa_montgomery
from core.crt import psa_montgomery_crt
from bench import op_counter
from bench.measure import save_environment_report

def run_benchmark_suite(C, keys_dict, num_trials, seed=42):
    p = gmpy2.mpz(keys_dict["p"], 16)
    q = gmpy2.mpz(keys_dict["q"], 16)
    n = gmpy2.mpz(keys_dict["n"], 16)
    d = gmpy2.mpz(keys_dict["d"], 16)
    dp = gmpy2.mpz(keys_dict["dp"], 16)
    dq = gmpy2.mpz(keys_dict["dq"], 16)
    h = gmpy2.mpz(keys_dict["h"], 16)
    
    variants = [
        ("RtL", lambda c: rtl(c, d, n)),
        ("PPE", lambda c: ppe(c, d, n, seed=seed)),
        ("PSA", lambda c: psa(c, d, n, seed=seed)),
        ("PSA-Montgomery", lambda c: psa_montgomery(c, d, n, seed=seed)),
        ("PSA-Montgomery-CRT", lambda c: psa_montgomery_crt(c, p, q, dp, dq, h, seed=seed))
    ]
    
    results = []
    
    for name, func in variants:
        print(f"Running {name} benchmark with {num_trials} trials...")
        
        times = []
        # Run once outside measurement to warm up caches
        func(C)
        
        # We reset op_counter and run trials
        op_counter.reset()
        
        for _ in range(num_trials):
            t0 = time.perf_counter_ns()
            res = func(C)
            t1 = time.perf_counter_ns()
            times.append(t1 - t0)
            
        sq_raw, mul_raw, red_raw, gar_raw = op_counter.get_counts()
        sq_w, mul_w, red_w, gar_w = op_counter.get_weighted_counts()
        
        # Average per trial
        avg_sq = sq_raw / num_trials
        avg_mul = mul_raw / num_trials
        avg_wsq = sq_w / num_trials
        avg_wmul = mul_w / num_trials
        avg_wred = red_w / num_trials
        avg_wgar = gar_w / num_trials
        
        mean_time = np.mean(times) / 1e6  # ms
        std_time = np.std(times) / 1e6    # ms
        
        results.append({
            "Variant": name,
            "Trials": num_trials,
            "Mean Time (ms)": mean_time,
            "StdDev Time (ms)": std_time,
            "Avg Squares": avg_sq,
            "Avg Mults": avg_mul,
            "Avg Weighted Squares": avg_wsq,
            "Avg Weighted Mults": avg_wmul,
            "Avg Total Weighted Ops": avg_wsq + avg_wmul + avg_wred + avg_wgar
        })
        
    return pd.DataFrame(results)

def main():
    # Save environment report first
    env = save_environment_report()
    print("Environment report saved to report/environment.json")
    
    # Load keys
    with open("params/rsa_keypair.json", "r") as f:
        keys_dict = json.load(f)
        
    n = gmpy2.mpz(keys_dict["n"], 16)
    e = gmpy2.mpz(keys_dict["e"], 16)
    
    # Message to encrypt
    M = n // 3
    C = gmpy2.powmod(M, e, n)
    
    os.makedirs("report/tables", exist_ok=True)
    
    # Benchmark with 100 trials
    df_100 = run_benchmark_suite(C, keys_dict, 100)
    print("\n--- BENCHMARK RESULTS (100 Trials) ---")
    print(df_100.to_string(index=False))
    
    # Save 100 trials table
    df_100_print = df_100.copy()
    for col in ["Mean Time (ms)", "StdDev Time (ms)", "Avg Weighted Squares", "Avg Weighted Mults", "Avg Total Weighted Ops"]:
        df_100_print[col] = df_100_print[col].map(lambda val: f"{val:.3f}")
    df_100_print.to_markdown("report/tables/benchmark_100.md", index=False)
    
    # Benchmark with 1000 trials
    df_1000 = run_benchmark_suite(C, keys_dict, 1000)
    print("\n--- BENCHMARK RESULTS (1000 Trials) ---")
    print(df_1000.to_string(index=False))
    
    # Save 1000 trials table
    df_1000_print = df_1000.copy()
    for col in ["Mean Time (ms)", "StdDev Time (ms)", "Avg Weighted Squares", "Avg Weighted Mults", "Avg Total Weighted Ops"]:
        df_1000_print[col] = df_1000_print[col].map(lambda val: f"{val:.3f}")
    df_1000_print.to_markdown("report/tables/benchmark_1000.md", index=False)
    
    # Calculate speedup of PSA-Montgomery-CRT vs Standard PSA
    t_psa_1000 = df_1000[df_1000["Variant"] == "PSA"]["Mean Time (ms)"].values[0]
    t_crt_1000 = df_1000[df_1000["Variant"] == "PSA-Montgomery-CRT"]["Mean Time (ms)"].values[0]
    speedup_1000 = t_psa_1000 / t_crt_1000
    print(f"\nBenchmark 1000 Speedup (PSA / PSA-Montgomery-CRT): {speedup_1000:.2f}x")
    
    # Save a combined benchmark results markdown file
    with open("report/tables/benchmark_results.md", "w") as f:
        f.write("# Benchmark Results\n\n")
        f.write("This report presents the wall time and modular operations benchmarking of the five modular exponentiation implementations.\n\n")
        
        f.write("## 100 Trials Results\n\n")
        f.write(df_100_print.to_markdown(index=False))
        f.write("\n\n")
        
        f.write("## 1000 Trials Results\n\n")
        f.write(df_1000_print.to_markdown(index=False))
        f.write("\n\n")
        
        f.write(f"**Speedup in 1000 trials (PSA Standard / PSA-Montgomery-CRT)**: {speedup_1000:.2f}x\n")

    print("\nAll benchmark tables successfully saved to report/tables/")

if __name__ == "__main__":
    main()
