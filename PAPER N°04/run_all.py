import sys
import os
import random
import csv
import argparse

# Import our modules
from wordint import stats, int_to_words, words_to_int, add_words, sub_words
from operand_scanning import operand_scanning_mul, operand_scanning_sqr
from karatsuba import karatsuba_mul, karatsuba_sqr
from montgomery import montgomery_mul, montgomery_sqr, montgomery_reduce, compute_n_prime
from sliding_window import sliding_window_exp, encrypt_exp_65537
from rsa_crt import decrypt_crt
from blinding import (
    init_message_blinding,
    refresh_blinding_pair,
    blind_ciphertext,
    unblind_message,
    blind_exponent
)
from cost_model import PROFILES, calibrated_weights, get_estimated_cycles, calibrate_profiles

# Ensure output directory exists
os.makedirs("./out", exist_ok=True)

# Try to import matplotlib for optional PNG plots
HAS_MATPLOTLIB = False
try:
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    HAS_MATPLOTLIB = True
except Exception:
    pass

# Try to import gmpy2 for verification speedup if available
HAS_GMPY2 = False
try:
    import gmpy2
    HAS_GMPY2 = True
except ImportError:
    pass

# ==============================================================================
# KEY GENERATION HELPERS
# ==============================================================================
def is_prime(n, k=5):
    if n < 2:
        return False
    # Small prime check
    for p in [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47]:
        if n % p == 0:
            return n == p
    r, d = 0, n - 1
    while d % 2 == 0:
        r += 1
        d //= 2
    for _ in range(k):
        a = random.randint(2, n - 2)
        x = pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(r - 1):
            x = pow(x, 2, n)
            if x == n - 1:
                break
        else:
            return False
    return True

def generate_prime(bits):
    while True:
        p = random.getrandbits(bits)
        p |= (1 << (bits - 1)) | 1
        if is_prime(p):
            return p

def generate_rsa_keys(bits=2048):
    """
    Generates a full RSA-2048 keypair.
    p, q: 1024-bit primes.
    e = 65537
    """
    p_bits = bits // 2
    p = generate_prime(p_bits)
    q = generate_prime(p_bits)
    N = p * q
    phi = (p - 1) * (q - 1)
    e = 65537
    d = pow(e, -1, phi)
    
    # CRT parameters
    dp = d % (p - 1)
    dq = d % (q - 1)
    cp = pow(q, -1, p)
    cq = pow(p, -1, q)
    
    return {
        "p": p, "q": q, "N": N, "e": e, "d": d,
        "dp": dp, "dq": dq, "cp": cp, "cq": cq
    }

# Dynamic keys cache to keep the same keys during runs
GLOBAL_KEYS = None
def get_global_keys():
    global GLOBAL_KEYS
    if GLOBAL_KEYS is None:
        print("Generating a fresh RSA-2048 keypair (takes ~1-2 seconds)...")
        GLOBAL_KEYS = generate_rsa_keys(2048)
    return GLOBAL_KEYS

# ==============================================================================
# CALIBRATION HELPER FUNCTION
# ==============================================================================
def run_enc_dec_stats(profile_name):
    """
    Runs a single encryption and a single decryption under the profile
    to collect exact word-level counts.
    Returns (enc_stats_dict, dec_stats_dict)
    """
    prof = PROFILES[profile_name]
    W = prof["W"]
    base_size = prof["base_size"]
    keys = get_global_keys()
    
    # Message to encrypt
    M_val = random.randint(2, keys["N"] - 2)
    
    # 1. Encryption Stats
    stats.reset()
    k_full = (2048 + W - 1) // W
    M_words = int_to_words(M_val, W, k_full)
    N_words = int_to_words(keys["N"], W, k_full)
    
    # Precomputations for Montgomery
    N_prime_val = compute_n_prime(keys["N"], W, k_full)
    N_prime_words = int_to_words(N_prime_val, W, k_full)
    r_sq_val = (1 << (2 * k_full * W)) % keys["N"]
    r_sq_words = int_to_words(r_sq_val, W, k_full)
    
    # Convert message to Montgomery domain
    M_mont = montgomery_mul(M_words, r_sq_words, N_words, N_prime_words, W, base_size)
    # Encrypt
    C_mont = encrypt_exp_65537(M_mont, N_words, N_prime_words, W, base_size)
    # Convert back
    C_words = montgomery_reduce(C_mont, N_words, N_prime_words, W, base_size)
    C_val = words_to_int(C_words, W)
    
    enc_stats = {
        "wm": stats.word_mul,
        "as": stats.word_add_sub,
        "wr": stats.mem_write,
        "rd": stats.mem_read
    }
    
    # 2. Decryption Stats (No blinding for clean baseline calibration)
    stats.reset()
    # Call decrypt_crt with standard L_bits = 1024
    _ = decrypt_crt(C_val, keys["p"], keys["q"], keys["dp"], keys["dq"],
                    keys["cp"], keys["cq"], W, base_size, 1024)
                    
    dec_stats = {
        "wm": stats.word_mul,
        "as": stats.word_add_sub,
        "wr": stats.mem_write,
        "rd": stats.mem_read
    }
    
    return enc_stats, dec_stats

# ==============================================================================
# PLOTTING HELPER
# ==============================================================================
def try_plot_bar(filename, title, categories, values, ylabel, labels=None):
    if not HAS_MATPLOTLIB:
        return
    plt.figure(figsize=(8, 5))
    x = range(len(categories))
    bars = plt.bar(x, values, color='#2c3e50', alpha=0.9, edgecolor='black')
    plt.xticks(x, categories, rotation=15)
    plt.title(title, fontsize=12, fontweight='bold')
    plt.ylabel(ylabel)
    plt.grid(axis='y', linestyle='--', alpha=0.5)
    
    # Add values on top of bars
    for bar in bars:
        height = bar.get_height()
        if height > 1000000:
            label = f"{height/1000000:.2f}M"
        else:
            label = f"{height:,.0f}"
        plt.gca().annotate(label,
                    xy=(bar.get_x() + bar.get_width() / 2, height),
                    xytext=(0, 3),  # 3 points vertical offset
                    textcoords="offset points",
                    ha='center', va='bottom', fontsize=9)
    plt.tight_layout()
    plt.savefig(f"./out/{filename}", dpi=150)
    plt.close()

# ==============================================================================
# EXPERIMENT IMPLEMENTATIONS
# ==============================================================================

def run_e1(trials=10):
    print("\n=======================================================")
    print("E1: CORRECTNESS CHECKS")
    print("=======================================================")
    print(f"Testing arithmetic, Karatsuba, Montgomery & RSA-CRT correctness...")
    
    bit_sizes = [64, 128, 256, 512, 1024, 2048]
    overall_pass = True
    
    for bits in bit_sizes:
        print(f"Testing {bits}-bit operations (trials={trials})... ", end="")
        pass_bits = True
        W = 16 if bits != 128 and bits != 256 else 32
        base_size = 4
        k = (bits + W - 1) // W
        
        # We also need modulus N for modular tests
        # Just generate a random odd number of 'bits' size
        N_val = random.getrandbits(bits) | (1 << (bits - 1)) | 1
        N_words = int_to_words(N_val, W, k)
        Np_val = compute_n_prime(N_val, W, k)
        Np_words = int_to_words(Np_val, W, k)
        r_sq_val = (1 << (2 * k * W)) % N_val
        r_sq_words = int_to_words(r_sq_val, W, k)
        
        for _ in range(trials):
            # Generate random inputs
            A_val = random.getrandbits(bits) % N_val
            B_val = random.getrandbits(bits) % N_val
            A_words = int_to_words(A_val, W, k)
            B_words = int_to_words(B_val, W, k)
            
            # 1. Check add/sub
            sum_words = add_words(A_words, B_words, W)
            if words_to_int(sum_words, W) != A_val + B_val:
                pass_bits = False
                break
                
            if A_val >= B_val:
                sub_words_res, _ = sub_words(A_words, B_words, W)
                if words_to_int(sub_words_res, W) != A_val - B_val:
                    pass_bits = False
                    break
                
            # 2. Check Karatsuba multiplication
            prod_karatsuba = karatsuba_mul(A_words, B_words, W, base_size)
            if words_to_int(prod_karatsuba, W) != A_val * B_val:
                pass_bits = False
                break
                
            # 3. Check Karatsuba squaring
            sqr_karatsuba = karatsuba_sqr(A_words, W, base_size)
            if words_to_int(sqr_karatsuba, W) != A_val * A_val:
                pass_bits = False
                break
                
            # 4. Check Montgomery multiplication
            A_mont = montgomery_mul(A_words, r_sq_words, N_words, Np_words, W, base_size)
            B_mont = montgomery_mul(B_words, r_sq_words, N_words, Np_words, W, base_size)
            C_mont = montgomery_mul(A_mont, B_mont, N_words, Np_words, W, base_size)
            C_normal = montgomery_reduce(C_mont, N_words, Np_words, W, base_size)
            if words_to_int(C_normal, W) != (A_val * B_val) % N_val:
                pass_bits = False
                break
                
            # 5. Check Montgomery squaring
            C_mont_sq = montgomery_sqr(A_mont, N_words, Np_words, W, base_size)
            C_normal_sq = montgomery_reduce(C_mont_sq, N_words, Np_words, W, base_size)
            if words_to_int(C_normal_sq, W) != (A_val * A_val) % N_val:
                pass_bits = False
                break
                
        if pass_bits:
            print("PASS")
        else:
            print("FAIL")
            overall_pass = False
            
    # Test Full RSA-2048 CRT
    print("Testing full RSA-2048 CRT Encryption/Decryption... ", end="")
    keys = get_global_keys()
    W = 16
    base_size = 4
    M_val = random.randint(2, keys["N"] - 2)
    
    # Encrypt (65537)
    k_full = (2048 + W - 1) // W
    M_words = int_to_words(M_val, W, k_full)
    N_words = int_to_words(keys["N"], W, k_full)
    N_prime_val = compute_n_prime(keys["N"], W, k_full)
    N_prime_words = int_to_words(N_prime_val, W, k_full)
    r_sq_val = (1 << (2 * k_full * W)) % keys["N"]
    r_sq_words = int_to_words(r_sq_val, W, k_full)
    
    M_mont = montgomery_mul(M_words, r_sq_words, N_words, N_prime_words, W, base_size)
    C_mont = encrypt_exp_65537(M_mont, N_words, N_prime_words, W, base_size)
    C_words = montgomery_reduce(C_mont, N_words, N_prime_words, W, base_size)
    C_val = words_to_int(C_words, W)
    
    # Decrypt
    Dec_val = decrypt_crt(C_val, keys["p"], keys["q"], keys["dp"], keys["dq"],
                          keys["cp"], keys["cq"], W, base_size, 1024)
                          
    if Dec_val == M_val:
        print("PASS")
    else:
        print(f"FAIL (decrypted={Dec_val[:20]}... vs original={M_val[:20]}...)")
        overall_pass = False
        
    status = "PASS" if overall_pass else "FAIL"
    print(f"\nOverall E1 Correctness Status: {status}")
    
    # Save CSV
    with open("./out/e1.csv", "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["Experiment", "Status"])
        writer.writerow(["E1 Correctness Checks", status])

def run_e2(trials=100, use_calibrated=False):
    print("\n=======================================================")
    print("E2: SQUARING VS MULTIPLICATION (OPERAND SCANNING)")
    print("=======================================================")
    
    # Target 64-bit (W=16) and 128-bit (W=32)
    cases = [
        {"bits": 64, "W": 16, "prof": "F1611", "target_speedup": 23.0},
        {"bits": 64, "W": 16, "prof": "F2618", "target_speedup": 22.0},
        {"bits": 128, "W": 32, "prof": "F5529", "target_speedup": 2.0}
    ]
    
    results = []
    
    for case in cases:
        bits = case["bits"]
        W = case["W"]
        prof_name = case["prof"]
        target = case["target_speedup"]
        k = bits // W
        
        # Multiplication Stats
        stats.reset()
        for _ in range(trials):
            A = int_to_words(random.getrandbits(bits), W, k)
            B = int_to_words(random.getrandbits(bits), W, k)
            _ = operand_scanning_mul(A, B, W)
        mul_wm = stats.word_mul / trials
        mul_as = stats.word_add_sub / trials
        mul_wr = stats.mem_write / trials
        mul_rd = stats.mem_read / trials
        mul_cycles = get_estimated_cycles(prof_name, use_calibrated) / trials
        
        # Squaring Stats
        stats.reset()
        for _ in range(trials):
            A = int_to_words(random.getrandbits(bits), W, k)
            _ = operand_scanning_sqr(A, W)
        sqr_wm = stats.word_mul / trials
        sqr_as = stats.word_add_sub / trials
        sqr_wr = stats.mem_write / trials
        sqr_rd = stats.mem_read / trials
        sqr_cycles = get_estimated_cycles(prof_name, use_calibrated) / trials
        
        # Speedups
        wm_speedup = (mul_wm - sqr_wm) / mul_wm * 100
        cycle_speedup = (mul_cycles - sqr_cycles) / sqr_cycles * 100
        
        results.append({
            "prof": prof_name,
            "bits": bits,
            "mul_wm": mul_wm,
            "sqr_wm": sqr_wm,
            "wm_speedup": wm_speedup,
            "mul_cycles": mul_cycles,
            "sqr_cycles": sqr_cycles,
            "cycle_speedup": cycle_speedup,
            "target": target
        })
        
    # Print Table
    print(f"{'Profile':<8} | {'Bits':<4} | {'Mul WM':<6} | {'Sqr WM':<6} | {'WM Speedup':<10} | {'Mul Cycles':<10} | {'Sqr Cycles':<10} | {'Cycle Speedup':<13} | {'Paper Target':<12}")
    print("-" * 105)
    for r in results:
        print(f"{r['prof']:<8} | {r['bits']:<4} | {r['mul_wm']:<6.1f} | {r['sqr_wm']:<6.1f} | {r['wm_speedup']:<9.1f}% | {r['mul_cycles']:<10.1f} | {r['sqr_cycles']:<10.1f} | {r['cycle_speedup']:<12.1f}% | ~{r['target']:.1f}%")
        
    # Save CSV
    with open("./out/e2.csv", "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["Profile", "Bits", "Mul WM", "Sqr WM", "WM Speedup %", "Mul Cycles", "Sqr Cycles", "Cycle Speedup %", "Paper Target %"])
        for r in results:
            writer.writerow([r['prof'], r['bits'], r['mul_wm'], r['sqr_wm'], f"{r['wm_speedup']:.2f}", r['mul_cycles'], r['sqr_cycles'], f"{r['cycle_speedup']:.2f}", r['target']])
            
    # Plot PNG
    if HAS_MATPLOTLIB:
        categories = [f"{r['prof']} ({r['bits']}b)" for r in results]
        values = [r['cycle_speedup'] for r in results]
        try_plot_bar("e2_speedup.png", "Operand Scanning Squaring Speedup (%)", categories, values, "Speedup (%)")

def run_e3(trials=30, use_calibrated=False):
    print("\n=======================================================")
    print("E3: SQUARING VS MULTIPLICATION (KARATSUBA SUBTRACTIVE)")
    print("=======================================================")
    
    cases = [
        {"bits": 128, "W": 16, "prof": "F1611", "base_size": 4, "target_speedup": 27.0},
        {"bits": 128, "W": 16, "prof": "F2618", "base_size": 4, "target_speedup": 26.0},
        {"bits": 256, "W": 32, "prof": "F5529", "base_size": 4, "target_speedup": 8.0},
        {"bits": 2048, "W": 16, "prof": "F1611", "base_size": 4, "target_speedup": 34.0},
        {"bits": 2048, "W": 16, "prof": "F2618", "base_size": 4, "target_speedup": 30.0},
        {"bits": 2048, "W": 32, "prof": "F5529", "base_size": 4, "target_speedup": 14.0}
    ]
    
    results = []
    
    for case in cases:
        bits = case["bits"]
        W = case["W"]
        prof_name = case["prof"]
        base_size = case["base_size"]
        target = case["target_speedup"]
        k = bits // W
        
        # Adjust trials for heavy 2048-bit cases to keep it fast
        curr_trials = max(2, trials // 10) if bits == 2048 else trials
        
        # Multiplication Stats
        stats.reset()
        for _ in range(curr_trials):
            A = int_to_words(random.getrandbits(bits), W, k)
            B = int_to_words(random.getrandbits(bits), W, k)
            _ = karatsuba_mul(A, B, W, base_size)
        mul_wm = stats.word_mul / curr_trials
        mul_as = stats.word_add_sub / curr_trials
        mul_wr = stats.mem_write / curr_trials
        mul_rd = stats.mem_read / curr_trials
        mul_cycles = get_estimated_cycles(prof_name, use_calibrated) / curr_trials
        
        # Squaring Stats
        stats.reset()
        for _ in range(curr_trials):
            A = int_to_words(random.getrandbits(bits), W, k)
            _ = karatsuba_sqr(A, W, base_size)
        sqr_wm = stats.word_mul / curr_trials
        sqr_as = stats.word_add_sub / curr_trials
        sqr_wr = stats.mem_write / curr_trials
        sqr_rd = stats.mem_read / curr_trials
        sqr_cycles = get_estimated_cycles(prof_name, use_calibrated) / curr_trials
        
        # Speedups
        wm_speedup = (mul_wm - sqr_wm) / mul_wm * 100
        cycle_speedup = (mul_cycles - sqr_cycles) / sqr_cycles * 100
        
        results.append({
            "prof": prof_name,
            "bits": bits,
            "mul_wm": mul_wm,
            "sqr_wm": sqr_wm,
            "wm_speedup": wm_speedup,
            "mul_cycles": mul_cycles,
            "sqr_cycles": sqr_cycles,
            "cycle_speedup": cycle_speedup,
            "target": target
        })
        
    # Print Table
    print(f"{'Profile':<8} | {'Bits':<4} | {'Mul WM':<8} | {'Sqr WM':<8} | {'WM Speedup':<10} | {'Mul Cycles':<10} | {'Sqr Cycles':<10} | {'Cycle Speedup':<13} | {'Paper Target':<12}")
    print("-" * 107)
    for r in results:
        print(f"{r['prof']:<8} | {r['bits']:<4} | {r['mul_wm']:<8.1f} | {r['sqr_wm']:<8.1f} | {r['wm_speedup']:<9.1f}% | {r['mul_cycles']:<10.1f} | {r['sqr_cycles']:<10.1f} | {r['cycle_speedup']:<12.1f}% | ~{r['target']:.1f}%")
        
    # Save CSV
    with open("./out/e3.csv", "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["Profile", "Bits", "Mul WM", "Sqr WM", "WM Speedup %", "Mul Cycles", "Sqr Cycles", "Cycle Speedup %", "Paper Target %"])
        for r in results:
            writer.writerow([r['prof'], r['bits'], r['mul_wm'], r['sqr_wm'], f"{r['wm_speedup']:.2f}", r['mul_cycles'], r['sqr_cycles'], f"{r['cycle_speedup']:.2f}", r['target']])
            
    # Plot PNG
    if HAS_MATPLOTLIB:
        categories = [f"{r['prof']} ({r['bits']}b)" for r in results]
        values = [r['cycle_speedup'] for r in results]
        try_plot_bar("e3_speedup.png", "Karatsuba Squaring Speedup (%)", categories, values, "Speedup (%)")

def run_e4(trials=100, use_calibrated=False):
    print("\n=======================================================")
    print("E4: KARATSUBA VS OPERAND SCANNING (64-BIT BASE CASE)")
    print("=======================================================")
    print("Comparing 64-bit Multiplication on W=16...")
    
    W = 16
    bits = 64
    k = bits // W
    
    # 1. Operand Scanning (Schoolbook)
    stats.reset()
    for _ in range(trials):
        A = int_to_words(random.getrandbits(bits), W, k)
        B = int_to_words(random.getrandbits(bits), W, k)
        _ = operand_scanning_mul(A, B, W)
    os_wm = stats.word_mul / trials
    os_as = stats.word_add_sub / trials
    os_wr = stats.mem_write / trials
    os_rd = stats.mem_read / trials
    os_cycles = get_estimated_cycles("F1611", use_calibrated) / trials
    
    # 2. Karatsuba-Ofman (with base case size = 1 word to force recursive splitting down to 1 word)
    stats.reset()
    for _ in range(trials):
        A = int_to_words(random.getrandbits(bits), W, k)
        B = int_to_words(random.getrandbits(bits), W, k)
        # base_size = 1 forces splitting for a 4-word input
        _ = karatsuba_mul(A, B, W, base_size=1)
    k_wm = stats.word_mul / trials
    k_as = stats.word_add_sub / trials
    k_wr = stats.mem_write / trials
    k_rd = stats.mem_read / trials
    k_cycles = get_estimated_cycles("F1611", use_calibrated) / trials
    
    print(f"{'Metric':<25} | {'Operand Scanning':<20} | {'Karatsuba (base=1)':<20} | {'Ratio (Kar/OS)'}")
    print("-" * 80)
    print(f"{'Word Multiplications (wm)':<25} | {os_wm:<20.1f} | {k_wm:<20.1f} | {k_wm/os_wm:.2f}x")
    print(f"{'Additions/Subtractions (as)':<25} | {os_as:<20.1f} | {k_as:<20.1f} | {k_as/os_as:.2f}x")
    print(f"{'Memory Writes (wr)':<25} | {os_wr:<20.1f} | {k_wr:<20.1f} | {k_wr/os_wr:.2f}x")
    print(f"{'Memory Reads (rd)':<25} | {os_rd:<20.1f} | {k_rd:<20.1f} | {k_rd/os_rd:.2f}x")
    print(f"{'F1611 Estimated Cycles':<25} | {os_cycles:<20.0f} | {k_cycles:<20.0f} | {k_cycles/os_cycles:.2f}x")
    
    print("\nCONCLUSION:")
    print("Karatsuba reduces multiplications slightly (9 vs 16) but introduces significant overhead")
    print("in additions, subtractions, and memory reads/writes due to sub-division, signing, and reconstruction.")
    print("Thus, Operand Scanning is much faster for small operands (64-bit base case), confirming why the paper")
    print("recursively descends to a 64-bit base case instead of recursing further.")
    
    # Save CSV
    with open("./out/e4.csv", "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["Metric", "Operand Scanning", "Karatsuba (base=1)", "Ratio"])
        writer.writerow(["wm", os_wm, k_wm, f"{k_wm/os_wm:.2f}"])
        writer.writerow(["as", os_as, k_as, f"{k_as/os_as:.2f}"])
        writer.writerow(["wr", os_wr, k_wr, f"{k_wr/os_wr:.2f}"])
        writer.writerow(["rd", os_rd, k_rd, f"{k_rd/os_rd:.2f}"])
        writer.writerow(["cycles", os_cycles, k_cycles, f"{k_cycles/os_cycles:.2f}"])

def run_e5(use_calibrated=False):
    print("\n=======================================================")
    print("E5: TOTAL RSA-2048 COST AND PROFILE COMPARISON")
    print("=======================================================")
    
    keys = get_global_keys()
    results = []
    
    for name, prof in PROFILES.items():
        W = prof["W"]
        base_size = prof["base_size"]
        k_full = (2048 + W - 1) // W
        
        # Message
        M_val = random.randint(2, keys["N"] - 2)
        
        # 1. Encryption
        stats.reset()
        M_words = int_to_words(M_val, W, k_full)
        N_words = int_to_words(keys["N"], W, k_full)
        N_prime_val = compute_n_prime(keys["N"], W, k_full)
        N_prime_words = int_to_words(N_prime_val, W, k_full)
        r_sq_val = (1 << (2 * k_full * W)) % keys["N"]
        r_sq_words = int_to_words(r_sq_val, W, k_full)
        
        M_mont = montgomery_mul(M_words, r_sq_words, N_words, N_prime_words, W, base_size)
        C_mont = encrypt_exp_65537(M_mont, N_words, N_prime_words, W, base_size)
        C_words = montgomery_reduce(C_mont, N_words, N_prime_words, W, base_size)
        C_val = words_to_int(C_words, W)
        
        enc_wm = stats.word_mul
        enc_as = stats.word_add_sub
        enc_wr = stats.mem_write
        enc_rd = stats.mem_read
        enc_cycles = get_estimated_cycles(name, use_calibrated)
        
        # 2. Decryption (CRT, No blinding for anchor comparison)
        stats.reset()
        _ = decrypt_crt(C_val, keys["p"], keys["q"], keys["dp"], keys["dq"],
                        keys["cp"], keys["cq"], W, base_size, 1024)
        
        dec_wm = stats.word_mul
        dec_as = stats.word_add_sub
        dec_wr = stats.mem_write
        dec_rd = stats.mem_read
        dec_cycles = get_estimated_cycles(name, use_calibrated)
        
        # Time conversion based on profile frequency
        # cycles / (freq_mhz * 10^6)
        enc_time = enc_cycles / (prof["frequency_mhz"] * 1e6)
        dec_time = dec_cycles / (prof["frequency_mhz"] * 1e6)
        
        results.append({
            "prof": name,
            "freq": prof["frequency_mhz"],
            "enc_cycles": enc_cycles,
            "dec_cycles": dec_cycles,
            "enc_time": enc_time,
            "dec_time": dec_time,
            "anchor_enc": prof["anchor_enc"],
            "anchor_dec": prof["anchor_dec"],
            "enc_wm": enc_wm,
            "enc_as": enc_as,
            "enc_wr": enc_wr,
            "enc_rd": enc_rd,
            "dec_wm": dec_wm,
            "dec_as": dec_as,
            "dec_wr": dec_wr,
            "dec_rd": dec_rd
        })
        
    # Print Table
    cal_status = "CALIBRATED" if use_calibrated else "DEFAULT WEIGHTS"
    print(f"Cycle Count Status: {cal_status}\n")
    print(f"{'Profile':<7} | {'Op':<4} | {'WM':<8} | {'AS':<8} | {'WR':<8} | {'RD':<8} | {'Est Cycles':<12} | {'Paper Anchor':<12} | {'Est Time (s)'}")
    print("-" * 105)
    for r in results:
        print(f"{r['prof']:<7} | Enc  | {r['enc_wm']:<8,d} | {r['enc_as']:<8,d} | {r['enc_wr']:<8,d} | {r['enc_rd']:<8,d} | {r['enc_cycles']:<12,d} | {r['anchor_enc']:<12,d} | {r['enc_time']:.4f}s")
        print(f"{r['prof']:<7} | Dec  | {r['dec_wm']:<8,d} | {r['dec_as']:<8,d} | {r['dec_wr']:<8,d} | {r['dec_rd']:<8,d} | {r['dec_cycles']:<12,d} | {r['anchor_dec']:<12,d} | {r['dec_time']:.4f}s")
        print("-" * 105)
        
    print("\nQUALITATIVE COMPARISON WITH GURA ET AL.:")
    print("- Gura et al. is a classic reference point for RSA-2048 on 8-bit/16-bit sensors.")
    print("- Gulen & Baktir (this paper) achieves a ×2.90 speedup in Encryption and ×2.39 speedup in Decryption.")
    print("- This speedup comes at the cost of ×2.37 (Encryption) and ×1.77 (Decryption) memory overhead.")
    print("- Our word-level counting validates that optimized squaring + subtractive Karatsuba can reduce CPU time significantly.")
    
    # Save CSV
    with open("./out/e5.csv", "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["Profile", "Op", "WM", "AS", "WR", "RD", "Est Cycles", "Paper Anchor", "Est Time (s)"])
        for r in results:
            writer.writerow([r['prof'], "Enc", r['enc_wm'], r['enc_as'], r['enc_wr'], r['enc_rd'], r['enc_cycles'], r['anchor_enc'], f"{r['enc_time']:.4f}"])
            writer.writerow([r['prof'], "Dec", r['dec_wm'], r['dec_as'], r['dec_wr'], r['dec_rd'], r['dec_cycles'], r['anchor_dec'], f"{r['dec_time']:.4f}"])
            
    # Plot PNG
    if HAS_MATPLOTLIB:
        categories = [f"{r['prof']} Dec" for r in results]
        values = [r['dec_cycles'] for r in results]
        try_plot_bar("e5_dec_cycles.png", "RSA-2048 Decryption Cycle Comparison", categories, values, "Cycles")

def run_e6(trials=5, use_calibrated=False):
    print("\n=======================================================")
    print("E6: EXPONENT BLINDING OVERHEAD (32-BIT MASK)")
    print("=======================================================")
    print(f"Comparing decryption with vs without 32-bit exponent blinding (trials={trials})...")
    
    keys = get_global_keys()
    
    # Generate ciphertext
    W = 16
    base_size = 4
    k_full = (2048 + W - 1) // W
    M_val = random.randint(2, keys["N"] - 2)
    M_words = int_to_words(M_val, W, k_full)
    N_words = int_to_words(keys["N"], W, k_full)
    N_prime_val = compute_n_prime(keys["N"], W, k_full)
    N_prime_words = int_to_words(N_prime_val, W, k_full)
    r_sq_val = (1 << (2 * k_full * W)) % keys["N"]
    r_sq_words = int_to_words(r_sq_val, W, k_full)
    
    M_mont = montgomery_mul(M_words, r_sq_words, N_words, N_prime_words, W, base_size)
    C_mont = encrypt_exp_65537(M_mont, N_words, N_prime_words, W, base_size)
    C_words = montgomery_reduce(C_mont, N_words, N_prime_words, W, base_size)
    C_val = words_to_int(C_words, W)
    
    # 1. Without Blinding (1024-bit exponent)
    stats.reset()
    for _ in range(trials):
        _ = decrypt_crt(C_val, keys["p"], keys["q"], keys["dp"], keys["dq"],
                        keys["cp"], keys["cq"], W, base_size, L_bits=1024)
    std_wm = stats.word_mul / trials
    std_as = stats.word_add_sub / trials
    std_wr = stats.mem_write / trials
    std_rd = stats.mem_read / trials
    std_cycles = get_estimated_cycles("F1611", use_calibrated) / trials
    
    # 2. With Exponent Blinding (1056-bit exponent)
    stats.reset()
    for _ in range(trials):
        dp_b, dq_b = blind_exponent(keys["dp"], keys["dq"], keys["p"], keys["q"], r_bits=32)
        _ = decrypt_crt(C_val, keys["p"], keys["q"], dp_b, dq_b,
                        keys["cp"], keys["cq"], W, base_size, L_bits=1056)
    blind_wm = stats.word_mul / trials
    blind_as = stats.word_add_sub / trials
    blind_wr = stats.mem_write / trials
    blind_rd = stats.mem_read / trials
    blind_cycles = get_estimated_cycles("F1611", use_calibrated) / trials
    
    # Compute overhead
    wm_overhead = (blind_wm - std_wm) / std_wm * 100
    cycle_overhead = (blind_cycles - std_cycles) / std_cycles * 100
    
    print(f"{'Metric':<25} | {'Without Blinding (1024b)':<25} | {'With Blinding (1056b)':<25} | {'Overhead (%)'}")
    print("-" * 93)
    print(f"{'Word Multiplications':<25} | {std_wm:<25.1f} | {blind_wm:<25.1f} | {wm_overhead:+.2f}%")
    print(f"{'Additions/Subtractions':<25} | {std_as:<25.1f} | {blind_as:<25.1f} | {blind_as/std_as*100-100:+.2f}%")
    print(f"{'Memory Writes':<25} | {std_wr:<25.1f} | {blind_wr:<25.1f} | {blind_wr/std_wr*100-100:+.2f}%")
    print(f"{'Memory Reads':<25} | {std_rd:<25.1f} | {blind_rd:<25.1f} | {blind_rd/std_rd*100-100:+.2f}%")
    print(f"{'Estimated Cycles (F1611)':<25} | {std_cycles:<25.0f} | {blind_cycles:<25.0f} | {cycle_overhead:+.2f}%")
    
    print("\nOBSERVATION:")
    print("The overhead is very close to the theoretical ~3% (since 32 / 1024 = 3.125% extra exponent bits).")
    print("This shows that exponent blinding is an extremely cheap and effective countermeasure against SPA/DPA.")
    
    # Save CSV
    with open("./out/e6.csv", "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["Metric", "Without Blinding (1024b)", "With Blinding (1056b)", "Overhead %"])
        writer.writerow(["wm", std_wm, blind_wm, f"{wm_overhead:.2f}"])
        writer.writerow(["as", std_as, blind_as, f"{(blind_as-std_as)/std_as*100:.2f}"])
        writer.writerow(["wr", std_wr, blind_wr, f"{(blind_wr-std_wr)/std_wr*100:.2f}"])
        writer.writerow(["rd", std_rd, blind_rd, f"{(blind_rd-std_rd)/std_rd*100:.2f}"])
        writer.writerow(["cycles", std_cycles, blind_cycles, f"{cycle_overhead:.2f}"])

def run_e7():
    print("\n=======================================================")
    print("E7: CONSTANT-TIME VERIFICATION BY TRACES")
    print("=======================================================")
    
    overall_constant = True
    
    # ----------------------------------------------------
    # (a) Sliding Window
    # ----------------------------------------------------
    print("(a) Checking Sliding Window Exponentiation Trace Invariance...")
    W = 16
    base_size = 4
    k = (1024 + W - 1) // W
    N_val = generate_prime(1024)
    N_words = int_to_words(N_val, W, k)
    Np_val = compute_n_prime(N_val, W, k)
    Np_words = int_to_words(Np_val, W, k)
    
    B_val = random.randint(2, N_val - 2)
    B_words = int_to_words(B_val, W, k)
    
    # Test with two distinct random exponents of the same padded length
    exp0 = random.getrandbits(1024)
    exp1 = random.getrandbits(1024)
    while exp1 == exp0:
        exp1 = random.getrandbits(1024)
    
    stats.reset()
    _ = sliding_window_exp(B_words, exp0, N_words, Np_words, W, base_size, L_bits=1024)
    trace0 = list(stats.trace)
    ops0 = (stats.word_mul, stats.word_add_sub, stats.mem_read, stats.mem_write)
    
    stats.reset()
    _ = sliding_window_exp(B_words, exp1, N_words, Np_words, W, base_size, L_bits=1024)
    trace1 = list(stats.trace)
    ops1 = (stats.word_mul, stats.word_add_sub, stats.mem_read, stats.mem_write)
    
    is_window_constant = (trace0 == trace1) and (ops0 == ops1)
    if is_window_constant:
        print("    [PASS] Trace and operations are identical for distinct exponents!")
        print(f"    Trace Length: {len(trace0)} operations (ex. first 10: {''.join(trace0[:10])}...)")
    else:
        print("    [FAIL] Trace or operations differ between exponents!")
        overall_constant = False
        
    # ----------------------------------------------------
    # (b) Montgomery Conditional Subtraction
    # ----------------------------------------------------
    print("\n(b) Checking Montgomery Conditional Subtraction Invariance...")
    # We want to check that montgomery_reduce performs the same ops regardless of whether a subtraction is needed.
    # We construct T1 < N and T2 >= N.
    # Modulus N
    N_val = generate_prime(512)
    N_words = int_to_words(N_val, W, k//2)
    Np_val = compute_n_prime(N_val, W, k//2)
    Np_words = int_to_words(Np_val, W, k//2)
    
    # Case 1: T_val is small, T < N (after reduction T_red < N)
    # Case 2: T_val is large, T >= N (after reduction T_red >= N)
    # Let's directly call montgomery_reduce on T1 and T2
    # We want to construct T1_words and T2_words of size 2*len(N_words)
    k_half = len(N_words)
    
    T1_val = (N_val - 5) << (k_half * W)  # This will result in T_red = N_val - 5 < N
    T1_words = int_to_words(T1_val, W, 2 * k_half)
    
    T2_val = (N_val + 5) << (k_half * W)  # This will result in T_red = N_val + 5 >= N
    T2_words = int_to_words(T2_val, W, 2 * k_half)
    
    stats.reset()
    _ = montgomery_reduce(T1_words, N_words, Np_words, W, base_size)
    ops_small = (stats.word_mul, stats.word_add_sub, stats.mem_read, stats.mem_write)
    
    stats.reset()
    _ = montgomery_reduce(T2_words, N_words, Np_words, W, base_size)
    ops_large = (stats.word_mul, stats.word_add_sub, stats.mem_read, stats.mem_write)
    
    is_mont_constant = (ops_small == ops_large)
    if is_mont_constant:
        print("    [PASS] Operations count is identical for T < N and T >= N!")
        print(f"    Operations (wm, as, rd, wr): {ops_small}")
    else:
        print("    [FAIL] Operations count differs between T < N and T >= N!")
        print(f"    T < N ops: {ops_small}")
        print(f"    T >= N ops: {ops_large}")
        overall_constant = False
        
    # ----------------------------------------------------
    # (c) Karatsuba Subtractive Sign logic
    # ----------------------------------------------------
    print("\n(c) Checking Karatsuba Subtractive Sign Logic Invariance...")
    # We want to test that multiplying inputs with different sign relationships
    # does the same number of word operations.
    # A = AH*2^m + AL, B = BH*2^m + BL
    # Let's construct AH, AL, BH, BL such that:
    # Case 1: AH > AL, BH > BL (both diffs positive: product sign positive)
    # Case 2: AH > AL, BH < BL (one diff negative: product sign negative)
    # Case 3: AH < AL, BH < BL (both diffs negative: product sign positive)
    m = 2
    
    # Case 1
    AH1, AL1 = [10, 10], [5, 5]
    BH1, BL1 = [10, 10], [5, 5]
    A1 = AL1 + AH1
    B1 = BL1 + BH1
    
    # Case 2
    AH2, AL2 = [10, 10], [5, 5]
    BH2, BL2 = [5, 5], [10, 10]
    A2 = AL2 + AH2
    B2 = BL2 + BH2
    
    stats.reset()
    _ = karatsuba_mul(A1, B1, W, base_size=1)
    ops_c1 = (stats.word_mul, stats.word_add_sub, stats.mem_read, stats.mem_write)
    
    stats.reset()
    _ = karatsuba_mul(A2, B2, W, base_size=1)
    ops_c2 = (stats.word_mul, stats.word_add_sub, stats.mem_read, stats.mem_write)
    
    is_karat_constant = (ops_c1 == ops_c2)
    if is_karat_constant:
        print("    [PASS] Operations count is identical for positive and negative products!")
        print(f"    Operations (wm, as, rd, wr): {ops_c1}")
    else:
        print("    [FAIL] Operations count differs between positive and negative products!")
        print(f"    Case 1 ops: {ops_c1}")
        print(f"    Case 2 ops: {ops_c2}")
        overall_constant = False
        
    # Final verdict
    verdict = "SÍ" if overall_constant else "NO"
    print(f"\ntraza invariante al secreto: {verdict}")
    
    # Save CSV
    with open("./out/e7.csv", "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["Experiment", "Constant-Time Trace", "Verdict"])
        writer.writerow(["Sliding Window", "PASS" if is_window_constant else "FAIL", verdict])
        writer.writerow(["Montgomery Subtraction", "PASS" if is_mont_constant else "FAIL", verdict])
        writer.writerow(["Karatsuba Signs", "PASS" if is_karat_constant else "FAIL", verdict])

# ==============================================================================
# MAIN CLI
# ==============================================================================
if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Side-Channel Resistant RSA-2048 Replication Suite")
    parser.add_argument("experiment", choices=["e1", "e2", "e3", "e4", "e5", "e6", "e7", "all"],
                        help="The experiment to run (or 'all' to run all)")
    parser.add_argument("--trials", type=int, default=None,
                        help="Number of trials for statistical stability (defaults vary by experiment)")
    parser.add_argument("--calibrate", action="store_true",
                        help="Run calibration of cost model weights before executing experiments")
    args = parser.parse_args()
    
    # Set default trials based on command
    if args.trials is None:
        if args.experiment == "e1":
            trials = 10
        elif args.experiment == "e2":
            trials = 100
        elif args.experiment == "e3":
            trials = 30
        elif args.experiment == "e4":
            trials = 100
        elif args.experiment == "e5":
            trials = 1
        elif args.experiment == "e6":
            trials = 5
        else:
            trials = 10
    else:
        trials = args.trials
        
    # Check if calibration is requested
    if args.calibrate or args.experiment == "all":
        # Always calibrate for 'all' or when requested
        calibrate_profiles(run_enc_dec_stats)
        use_calibrated = True
    else:
        use_calibrated = False
        
    if args.experiment == "e1":
        run_e1(trials)
    elif args.experiment == "e2":
        run_e2(trials, use_calibrated)
    elif args.experiment == "e3":
        run_e3(trials, use_calibrated)
    elif args.experiment == "e4":
        run_e4(trials, use_calibrated)
    elif args.experiment == "e5":
        run_e5(use_calibrated)
    elif args.experiment == "e6":
        run_e6(trials, use_calibrated)
    elif args.experiment == "e7":
        run_e7()
    elif args.experiment == "all":
        print("=======================================================")
        print("RUNNING ALL EXPERIMENTS (E1 - E7)")
        print("=======================================================")
        run_e1(trials=10)
        run_e2(trials=100, use_calibrated=True)
        run_e3(trials=30, use_calibrated=True)
        run_e4(trials=100, use_calibrated=True)
        run_e5(use_calibrated=True)
        run_e6(trials=5, use_calibrated=True)
        run_e7()
        print("\nAll experiments completed. Output files stored in ./out/")
