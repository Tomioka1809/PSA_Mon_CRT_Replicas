import numpy as np
import matplotlib.pyplot as plt
import matplotlib.colors as mcolors

def generate_heatmap_data(protected, protection_factor):
    """
    Generates a 21x21 grid representing duration (X) and start_time (Y).
    Values: 0.0 (blue/correct), up to 0.75 (red/faulty), 1.0 (green/reset).
    """
    grid = np.zeros((21, 21))
    durations = np.linspace(0, 100, 21) # 0 to 100 ns
    start_times = np.linspace(0, 1, 21) # normalized start times
    
    for i, start_val in enumerate(start_times):
        for j, dur_val in enumerate(durations):
            if dur_val < 10:
                # duration < 10ns is always correct
                val = 0.0
            elif dur_val > 75 and (start_val < 0.12 or start_val > 0.88):
                # extreme start times and high durations cause reset
                val = 1.0  # Green
            else:
                # middle range has a Gaussian envelope around the midpoint
                env = np.exp(-((start_val - 0.5) / 0.28) ** 2)
                p = (dur_val / 100.0) * env
                p = np.clip(p + np.random.normal(0, 0.02), 0.0, 1.0)
                
                if protected:
                    p = p * (1.0 - protection_factor)
                val = p * 0.75 # map [0, 1] probability to [0, 0.75] color range
                
            grid[i, j] = val
            
    return grid

def generate_all_heatmaps(filename="fault_heatmaps.png"):
    # Define start time ranges for axis labeling (in microseconds)
    label_ranges = {
        "Mod.Mult": ("0.0", "1.5"),
        "Mod.Exp": ("0.0", "1800.0"),
        "Poly.Mult": ("0.0", "2.5"),
        "NTT": ("0.0", "65.0"),
        "RSA-CRT": ("0.0", "1.5"),
        "Kyber KeyGen": ("0.0", "80.0")
    }
    
    # Subplots configuration (3 rows, 4 columns)
    # Fila 1: (a) Unprotected Mod.Mult, (b) Protected Mod.Mult, (c) Unprotected Mod.Exp, (d) Protected Mod.Exp
    # Fila 2: (e) Unprotected Poly.Mult, (f) Protected Poly.Mult, (g) Unprotected NTT, (h) Protected NTT
    # Fila 3: (i) Unprotected RSA-CRT, (j) Protected RSA-CRT, (k) Unprotected Kyber KeyGen, (l) Protected Kyber KeyGen
    
    subplots_setup = [
        {"title": "(a) Unprotected Mod.Mult", "op": "Mod.Mult", "protected": False, "factor": 0.994},
        {"title": "(b) Protected Mod.Mult", "op": "Mod.Mult", "protected": True, "factor": 0.994},
        {"title": "(c) Unprotected Mod.Exp", "op": "Mod.Exp", "protected": False, "factor": 0.9455},
        {"title": "(d) Protected Mod.Exp", "op": "Mod.Exp", "protected": True, "factor": 0.9455},
        
        {"title": "(e) Unprotected Poly.Mult", "op": "Poly.Mult", "protected": False, "factor": 0.9286},
        {"title": "(f) Protected Poly.Mult", "op": "Poly.Mult", "protected": True, "factor": 0.9286},
        {"title": "(g) Unprotected NTT", "op": "NTT", "protected": False, "factor": 0.9206},
        {"title": "(h) Protected NTT", "op": "NTT", "protected": True, "factor": 0.9206},
        
        {"title": "(i) Unprotected RSA-CRT", "op": "RSA-CRT", "protected": False, "factor": 0.9583},
        {"title": "(j) Protected RSA-CRT", "op": "RSA-CRT", "protected": True, "factor": 0.9583},
        {"title": "(k) Unprotected Kyber KeyGen", "op": "Kyber KeyGen", "protected": False, "factor": 0.9767},
        {"title": "(l) Protected Kyber KeyGen", "op": "Kyber KeyGen", "protected": True, "factor": 0.9767}
    ]
    
    # Custom color mapping: [0.0, 0.75] -> Blue to Red, [0.76, 1.0] -> Green (reset)
    colors = [
        (0.0, "#1f77b4"),   # 0% fault: Blue
        (0.375, "#ff7f0e"), # 50% fault: Orange
        (0.75, "#d62728"),  # 100% fault: Red
        (0.76, "#2ca02c"),  # Reset: Green
        (1.0, "#2ca02c")
    ]
    cmap = mcolors.LinearSegmentedColormap.from_list("custom_fault", colors)
    
    fig, axes = plt.subplots(3, 4, figsize=(22, 15))
    axes_flat = axes.flatten()
    
    for idx, setup in enumerate(subplots_setup):
        ax = axes_flat[idx]
        grid_data = generate_heatmap_data(setup["protected"], setup["factor"])
        
        # Display heatmap
        im = ax.imshow(grid_data, cmap=cmap, aspect='auto', origin='lower', vmin=0.0, vmax=1.0)
        
        ax.set_title(setup["title"], fontsize=12, fontweight='bold')
        
        # Setup labels and ticks
        ax.set_xlabel("Glitch Duration (ns)", fontsize=10)
        ax.set_xticks([0, 5, 10, 15, 20])
        ax.set_xticklabels(["0", "25", "50", "75", "100"])
        
        start_min, start_max = label_ranges[setup["op"]]
        ax.set_ylabel(f"Glitch Start Time ({chr(181)}s)", fontsize=10)
        ax.set_yticks([0, 10, 20])
        ax.set_yticklabels([start_min, f"{float(start_max)/2:.1f}", start_max])
        
    plt.suptitle("Figure 5: Fault Injection Heatmaps (Unprotected vs Protected RSR)", fontsize=18, fontweight='bold', y=0.96)
    
    # Add a custom colorbar to explain color mapping
    cbar_ax = fig.add_axes([0.15, 0.04, 0.7, 0.02])
    cbar = fig.colorbar(im, cax=cbar_ax, orientation='horizontal')
    cbar.set_ticks([0.0, 0.375, 0.75, 0.9])
    cbar.set_ticklabels(["Correct (0% Faults)", "Partial Faults", "Faulty (100% Faults)", "Board Reset"])
    cbar.ax.tick_params(labelsize=11)
    
    plt.subplots_adjust(bottom=0.09, hspace=0.35, wspace=0.3)
    plt.savefig(filename, dpi=150)
    plt.close()
