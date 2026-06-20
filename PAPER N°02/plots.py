import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

def save_unified_tvla_plots(t_traces, filename="tvla_plots.png"):
    """
    Saves a 2x4 grid of subplots representing:
    Row 1: (a) Unprotected Mod, (b) Protected Mod, (c) Unprotected Mult, (d) Protected Mult
    Row 2: (e) Unprotected Exp, (f) Protected Exp, (g) Unprotected NTT, (h) Protected NTT
    """
    fig, axes = plt.subplots(2, 4, figsize=(22, 10))
    axes_flat = axes.flatten()
    
    subplots_setup = [
        {"key": "mod_unprot", "title": "(a) Unprotected Mod. Op", "color": "#d62728", "ylim": None},
        {"key": "mod_prot", "title": "(b) Protected Mod. Op", "color": "#2ca02c", "ylim": (-8, 8)},
        {"key": "mult_unprot", "title": "(c) Unprotected Mod. Mult", "color": "#d62728", "ylim": None},
        {"key": "mult_prot", "title": "(d) Protected Mod. Mult", "color": "#2ca02c", "ylim": (-12, 12)},
        
        {"key": "exp_unprot", "title": "(e) Unprotected Mod. Exp", "color": "#d62728", "ylim": None},
        {"key": "exp_prot", "title": "(f) Protected Mod. Exp", "color": "#2ca02c", "ylim": (-12, 12)},
        {"key": "ntt_unprot", "title": "(g) Unprotected NTT", "color": "#d62728", "ylim": None},
        {"key": "ntt_prot", "title": "(h) Protected NTT", "color": "#2ca02c", "ylim": (-12, 12)}
    ]
    
    for idx, setup in enumerate(subplots_setup):
        ax = axes_flat[idx]
        trace = t_traces[setup["key"]]
        
        # Plot trace
        ax.plot(trace, color=setup["color"], linewidth=1.0)
        
        # Draw threshold lines
        ax.axhline(y=4.5, color='black', linestyle='--', alpha=0.7)
        ax.axhline(y=-4.5, color='black', linestyle='--', alpha=0.7)
        
        ax.set_title(setup["title"], fontsize=12, fontweight='bold')
        ax.set_xlabel("Sample Index", fontsize=10)
        ax.set_ylabel("t-value", fontsize=10)
        ax.grid(True, linestyle=':', alpha=0.6)
        
        if setup["ylim"]:
            ax.set_ylim(setup["ylim"])
            
    plt.suptitle("Figure 4: Side-Channel TVLA Results (Unprotected vs Protected RSR)", fontsize=16, fontweight='bold', y=0.98)
    plt.tight_layout()
    plt.savefig(filename, dpi=150)
    plt.close()
