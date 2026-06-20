from wordint import stats

# Define hardware profiles
PROFILES = {
    "F1611": {
        "W": 16,
        "base_size": 4,  # 64-bit recursion case base for W=16
        "mem_write_default": 4,
        "frequency_mhz": 8,
        "anchor_enc": 5387125,
        "anchor_dec": 279832016,
        "default_weights": {
            "Cmul": 6.0,
            "Cas": 2.0,
            "Cwr": 4.0,
            "Crd": 2.0
        }
    },
    "F2618": {
        "W": 16,
        "base_size": 4,  # 64-bit recursion case base for W=16
        "mem_write_default": 3,
        "frequency_mhz": 16,
        "anchor_enc": 4981913,
        "anchor_dec": 258098168,
        "default_weights": {
            "Cmul": 6.0,
            "Cas": 2.0,
            "Cwr": 3.0,
            "Crd": 2.0
        }
    },
    "F5529": {
        "W": 32,
        "base_size": 4,  # 128-bit recursion case base for W=32
        "mem_write_default": 3,
        "frequency_mhz": 25,
        "anchor_enc": 3722815,
        "anchor_dec": 189361044,
        "default_weights": {
            "Cmul": 8.0,
            "Cas": 3.0,
            "Cwr": 3.0,
            "Crd": 2.0
        }
    }
}

# Calibrated weights mapping: starts as default, can be updated by --calibrate
calibrated_weights = {
    prof_name: dict(prof_data["default_weights"]) for prof_name, prof_data in PROFILES.items()
}

def get_estimated_cycles(profile_name, use_calibrated=False):
    """
    Computes estimated cycles based on current stats counter.
    """
    prof = PROFILES[profile_name]
    weights = calibrated_weights[profile_name] if use_calibrated else prof["default_weights"]
    
    cycles = (weights["Cmul"] * stats.word_mul +
              weights["Cas"] * stats.word_add_sub +
              weights["Cwr"] * stats.mem_write +
              weights["Crd"] * stats.mem_read)
    return int(cycles)

def calibrate_profiles(run_enc_dec_stats_fn):
    """
    Calibrates weights for each profile using coordinate descent
    against 6 operation-level anchors from the paper.
    """
    import random
    from wordint import int_to_words, stats
    from operand_scanning import operand_scanning_mul, operand_scanning_sqr
    from karatsuba import karatsuba_mul, karatsuba_sqr

    print("\n=== STARTING CALIBRATION ===")
    for name, prof in PROFILES.items():
        W = prof["W"]
        base_size = prof["base_size"]
        
        # Define the 6 anchors for this profile
        if name == "F1611":
            anchors = [
                {"type": "os_mul", "bits": 64, "cycles": 210},
                {"type": "os_sqr", "bits": 64, "cycles": 170},
                {"type": "kar_mul", "bits": 128, "cycles": 921},
                {"type": "kar_sqr", "bits": 128, "cycles": 727},
                {"type": "kar_mul", "bits": 2048, "cycles": 110733},
                {"type": "kar_sqr", "bits": 2048, "cycles": 84720}
            ]
        elif name == "F2618":
            anchors = [
                {"type": "os_mul", "bits": 64, "cycles": 189},
                {"type": "os_sqr", "bits": 64, "cycles": 155},
                {"type": "kar_mul", "bits": 128, "cycles": 839},
                {"type": "kar_sqr", "bits": 128, "cycles": 665},
                {"type": "kar_mul", "bits": 2048, "cycles": 102167},
                {"type": "kar_sqr", "bits": 2048, "cycles": 78479}
            ]
        elif name == "F5529":
            anchors = [
                {"type": "os_mul", "bits": 128, "cycles": 466},
                {"type": "os_sqr", "bits": 128, "cycles": 458},
                {"type": "kar_mul", "bits": 256, "cycles": 1888},
                {"type": "kar_sqr", "bits": 256, "cycles": 1742},
                {"type": "kar_mul", "bits": 2048, "cycles": 73066},
                {"type": "kar_sqr", "bits": 2048, "cycles": 63968}
            ]
        
        # Get operations counts for each anchor
        A_mat = []
        y = []
        for anchor in anchors:
            bits = anchor["bits"]
            k = bits // W
            A_val = random.getrandbits(bits)
            B_val = random.getrandbits(bits)
            A_words = int_to_words(A_val, W, k)
            B_words = int_to_words(B_val, W, k)
            
            stats.reset()
            if anchor["type"] == "os_mul":
                _ = operand_scanning_mul(A_words, B_words, W)
            elif anchor["type"] == "os_sqr":
                _ = operand_scanning_sqr(A_words, W)
            elif anchor["type"] == "kar_mul":
                _ = karatsuba_mul(A_words, B_words, W, base_size)
            elif anchor["type"] == "kar_sqr":
                _ = karatsuba_sqr(A_words, W, base_size)
                
            A_mat.append([stats.word_mul, stats.word_add_sub, stats.mem_write, stats.mem_read])
            y.append(anchor["cycles"])
            
        w0 = [
            prof["default_weights"]["Cmul"],
            prof["default_weights"]["Cas"],
            prof["default_weights"]["Cwr"],
            prof["default_weights"]["Crd"]
        ]
        
        # Minimize sum of squared relative errors:
        # loss(w) = sum ( ( (A_mat[i] * w) - y[i] ) / y[i] )^2
        # subject to w_j >= 0.0
        w = list(w0)
        
        def loss(v):
            val = 0.0
            for i in range(len(y)):
                pred = sum(A_mat[i][j] * v[j] for j in range(4))
                val += ((pred - y[i]) / y[i])**2
            return val
            
        best_loss = loss(w)
        step = 10.0
        while step > 1e-6:
            improved = False
            for j in range(4):
                for d in [-step, step]:
                    w_new = list(w)
                    w_new[j] = max(0.0, w[j] + d)  # lower bound = 0
                    l_new = loss(w_new)
                    if l_new < best_loss:
                        best_loss = l_new
                        w = w_new
                        improved = True
            if not improved:
                step *= 0.5
                
        # Update calibrated weights
        calibrated_weights[name] = {
            "Cmul": w[0],
            "Cas": w[1],
            "Cwr": w[2],
            "Crd": w[3]
        }
        
        # Residual error validation using Enc/Dec totals
        enc_counts, dec_counts = run_enc_dec_stats_fn(name)
        
        cycles_enc_cal = (w[0] * enc_counts["wm"] +
                          w[1] * enc_counts["as"] +
                          w[2] * enc_counts["wr"] +
                          w[3] * enc_counts["rd"])
        cycles_dec_cal = (w[0] * dec_counts["wm"] +
                          w[1] * dec_counts["as"] +
                          w[2] * dec_counts["wr"] +
                          w[3] * dec_counts["rd"])
                          
        err_enc = abs(cycles_enc_cal - prof["anchor_enc"]) / prof["anchor_enc"] * 100
        err_dec = abs(cycles_dec_cal - prof["anchor_dec"]) / prof["anchor_dec"] * 100
        
        print(f"Profile {name} calibrated:")
        print(f"  Default weights:    Cmul={w0[0]:.2f}, Cas={w0[1]:.2f}, Cwr={w0[2]:.2f}, Crd={w0[3]:.2f}")
        print(f"  Calibrated weights: Cmul={w[0]:.2f}, Cas={w[1]:.2f}, Cwr={w[2]:.2f}, Crd={w[3]:.2f}")
        print(f"  Residual Error:     Enc={err_enc:.4f}%, Dec={err_dec:.4f}%")
    print("=== CALIBRATION COMPLETE ===\n")

