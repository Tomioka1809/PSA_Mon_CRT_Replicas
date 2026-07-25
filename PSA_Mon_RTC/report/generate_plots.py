import os
import json
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import re

def parse_markdown_table(filepath):
    with open(filepath, "r", encoding="utf-8") as f:
        content = f.read()
    
    # Extract the table lines
    table_lines = []
    in_table = False
    for line in content.split('\n'):
        if line.strip().startswith('| Variant'):
            in_table = True
        if in_table:
            if not line.strip().startswith('|'):
                break
            table_lines.append(line.strip())
            
    # Parse as CSV using pandas
    header = [col.strip() for col in table_lines[0].split('|')[1:-1]]
    data = []
    for line in table_lines[2:]: # skip header and separator
        cols = [col.strip() for col in line.split('|')[1:-1]]
        data.append(cols)
        
    df = pd.DataFrame(data, columns=header)
    
    # Convert numerical columns
    num_cols = ['Median Time (ms)', 'IQR Time (ms)', 'Avg Sq', 'Avg Mul', 'Avg Red', 'Avg Garn', 'W.Total', 'Mem (KB)']
    for col in num_cols:
        df[col] = pd.to_numeric(df[col])
        
    return df

def plot_1_costo(df):
    plt.figure(figsize=(10, 6))
    
    # Filter 'All'
    df_all = df[df['Exponent'] == 'All'].copy()
    
    # Ensure specific order
    order = ["RtL", "PPE", "PSA", "PSA-Montgomery", "PSA-Montgomery-CRT"]
    df_all['Variant'] = pd.Categorical(df_all['Variant'], categories=order, ordered=True)
    df_all = df_all.sort_values('Variant')
    
    colors = ['#7f8c8d', '#5DADE2', '#2980b9', '#e67e22', '#27ae60']
    
    bars = plt.bar(df_all['Variant'], df_all['W.Total'], color=colors, edgecolor='black', alpha=0.9)
    
    plt.ylim(0, 7000)
    plt.ylabel('Operaciones modulares ponderadas (W.Total)', fontsize=12)
    plt.title('Costo computacional por variante (independiente del hardware)', fontsize=14, fontweight='bold')
    plt.grid(axis='y', linestyle='-', alpha=0.3)
    
    # Add values on top of bars
    for bar in bars:
        yval = bar.get_height()
        plt.text(bar.get_x() + bar.get_width()/2.0, yval + 100, f"{int(round(yval))}", ha='center', va='bottom', fontsize=11)
        
    # Add annotation (speedup computed from the data, not hardcoded, so it can't
    # go stale if the dataset/seed is regenerated)
    w_psa = df_all.loc[df_all['Variant'] == 'PSA', 'W.Total'].iloc[0]
    w_crt = df_all.loc[df_all['Variant'] == 'PSA-Montgomery-CRT', 'W.Total'].iloc[0]
    speedup_wops = w_psa / w_crt
    plt.annotate(
        f'{speedup_wops:.2f}x más barato\nque PSA estándar',
        xy=(4, 1600), xycoords='data',
        xytext=(3.3, 4500), textcoords='data',
        arrowprops=dict(arrowstyle="->", color='#1e8449', lw=2),
        ha='center', va='center', color='#1e8449', fontweight='bold', fontsize=12
    )
    
    plt.xticks(rotation=15, fontsize=12)
    plt.yticks(fontsize=12)
    
    os.makedirs("report/figures", exist_ok=True)
    plt.savefig("report/figures/costo_computacional.png", dpi=150, bbox_inches='tight')
    plt.close()

def plot_2_tvla():
    plt.figure(figsize=(10, 6))
    
    with open("report/tables/tvla_results.json", "r") as f:
        tvla_data = json.load(f)
        
    tvla_data_filtered = [r for r in tvla_data if r.get("test_type") == "Fixed vs Random"]
    if not tvla_data_filtered:
        tvla_data_filtered = tvla_data[-5:]
        
    # Order
    order = ["RtL", "PPE", "PSA", "PSA-Montgomery", "PSA-Montgomery-CRT"]
    data_dict = {r["variant"]: r["max_abs_t_value"] for r in tvla_data_filtered}
    t_values = [data_dict[v] for v in order]
    
    colors = ['#c0392b' if t > 4.5 else '#27ae60' for t in t_values]
    
    bars = plt.bar(order, t_values, color=colors, edgecolor='black', alpha=0.9)
    plt.axhline(y=4.5, color='#c0392b', linestyle='--', linewidth=1.5)
    
    # Text for threshold
    plt.text(4, 5.0, "Umbral |t| = 4.5", color='#c0392b', ha='center', va='bottom', fontsize=11)
    
    plt.yscale('log')
    plt.ylim(1, 200)
    plt.ylabel('Máx |t| de Welch  (escala log.)', fontsize=12)
    plt.title('Evaluación de fuga (TVLA): fixed vs random', fontsize=14, fontweight='bold')
    plt.grid(axis='y', linestyle='-', alpha=0.3, which='both')
    
    for bar, t in zip(bars, t_values):
        yval = bar.get_height()
        status = "PASA" if t <= 4.5 else "FALLA"
        plt.text(bar.get_x() + bar.get_width()/2.0, yval * 1.1, f"{t:.2f}\n{status}", ha='center', va='bottom', fontsize=10)
        
    plt.xticks(rotation=15, fontsize=12)
    plt.yticks(fontsize=12)
    
    plt.savefig("report/figures/tvla_fixed_vs_random.png", dpi=150, bbox_inches='tight')
    plt.close()

def plot_3_timing(df):
    plt.figure(figsize=(10, 6))
    
    levels = ["low", "medium", "high"]
    x_labels = ["bajo (low)", "medio (medium)", "alto (high)"]
    variants = ["RtL", "PPE", "PSA", "PSA-Montgomery", "PSA-Montgomery-CRT"]
    colors = ['#7f8c8d', '#5DADE2', '#2980b9', '#e67e22', '#27ae60']
    
    for var, color in zip(variants, colors):
        df_var = df[(df['Variant'] == var) & (df['Exponent'].isin(levels))].copy()
        # sort exactly by low, medium, high
        df_var['Exponent'] = pd.Categorical(df_var['Exponent'], categories=levels, ordered=True)
        df_var = df_var.sort_values('Exponent')
        
        plt.plot(x_labels, df_var['Median Time (ms)'], marker='o', markersize=8, linewidth=2.5, label=var, color=color)
        
    plt.xlabel('Peso de Hamming del exponente', fontsize=12)
    plt.ylabel('Tiempo de ejecución mediano (ms)', fontsize=12)
    plt.title('Tiempo de ejecución según el peso de Hamming', fontsize=14, fontweight='bold')
    plt.grid(True, linestyle='-', alpha=0.3)
    plt.legend(loc='upper left')
    
    # Annotation
    plt.annotate(
        'plano: independiente\ndel peso de Hamming',
        xy=(1, 6.4), xycoords='data',
        xytext=(0.8, 4.5), textcoords='data',
        arrowprops=dict(arrowstyle="->", color='#1e8449', lw=1.5),
        ha='center', va='center', color='#1e8449', fontweight='bold', fontsize=11
    )
    
    plt.xticks(fontsize=12)
    plt.yticks(fontsize=12)
    
    plt.savefig("report/figures/timing_vs_hw.png", dpi=150, bbox_inches='tight')
    plt.close()

def plot_4_ops(df):
    plt.figure(figsize=(10, 6))
    
    df_med = df[df['Exponent'] == 'medium'].copy()
    order = ["RtL", "PPE", "PSA", "PSA-Montgomery", "PSA-Montgomery-CRT"]
    df_med['Variant'] = pd.Categorical(df_med['Variant'], categories=order, ordered=True)
    df_med = df_med.sort_values('Variant')
    
    variants = df_med['Variant'].tolist()
    sq = df_med['Avg Sq'].values
    mul = df_med['Avg Mul'].values
    red = df_med['Avg Red'].values
    garn = df_med['Avg Garn'].values
    
    x = np.arange(len(variants))
    
    plt.bar(x, sq, label='Cuadrados', color='#2980b9', edgecolor='black', linewidth=0.5, alpha=0.9)
    plt.bar(x, mul, bottom=sq, label='Multiplicaciones', color='#5DADE2', edgecolor='black', linewidth=0.5, alpha=0.9)
    plt.bar(x, red, bottom=sq+mul, label='Reducciones Montgomery', color='#e67e22', edgecolor='black', linewidth=0.5, alpha=0.9)
    plt.bar(x, garn, bottom=sq+mul+red, label='Recombinación Garner', color='#27ae60', edgecolor='black', linewidth=0.5, alpha=0.9)
    
    plt.ylabel('Número de operaciones (conteo bruto)', fontsize=12)
    plt.title('Desglose de operaciones por tipo y variante', fontsize=14, fontweight='bold')
    plt.xticks(x, variants, rotation=15, fontsize=12)
    plt.yticks(fontsize=12)
    plt.grid(axis='y', linestyle='-', alpha=0.3)
    plt.legend(loc='upper left')
    
    plt.savefig("report/figures/ops_breakdown.png", dpi=150, bbox_inches='tight')
    plt.close()

def main():
    print("Generating plots for report...")
    
    df = parse_markdown_table("report/tables/synthetic_evaluation.md")
    
    print("Generating Costo Computacional (Plot 1)...")
    plot_1_costo(df)
    
    print("Generating TVLA (Plot 2)...")
    plot_2_tvla()
    
    print("Generating Timing vs HW (Plot 3)...")
    plot_3_timing(df)
    
    print("Generating Ops Breakdown (Plot 4)...")
    plot_4_ops(df)
    
    print("All 4 plots successfully generated in report/figures/ !")

if __name__ == "__main__":
    main()
