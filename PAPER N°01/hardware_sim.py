import numpy as np
import matplotlib.pyplot as plt

def generate_synthetic_hardware_metrics(duration=0.06, samples=200):
    t = np.linspace(0, duration, samples)
    metrics = {}

    for algo in ['RTL', 'PPE', 'PSA']:
        metrics[algo] = {}
        
        # 1. FREQ (Core Frequency) - base ~0.4, random spikes
        freq = np.random.normal(0.42, 0.02, samples)
        # Add random spikes
        num_spikes = np.random.randint(5, 15)
        spike_indices = np.random.choice(samples, num_spikes, replace=False)
        freq[spike_indices] += np.random.uniform(0.2, 0.6, num_spikes)
        metrics[algo]['FREQ'] = freq

        # 2. ACYC (Active CPU Cycles) - base ~1.3, random spikes
        acyc = np.random.normal(1.35, 0.1, samples)
        num_spikes = np.random.randint(8, 20)
        spike_indices = np.random.choice(samples, num_spikes, replace=False)
        acyc[spike_indices] += np.random.uniform(1.0, 3.0, num_spikes)
        if algo == 'PSA': # Add a huge spike like in the paper
            acyc[np.random.randint(0, samples)] += 5.0
        metrics[algo]['ACYC'] = acyc

        # 3. IPC (Instructions Per Cycle) - base ~0.75, random drops
        ipc = np.random.normal(0.74, 0.02, samples)
        num_drops = np.random.randint(5, 15)
        drop_indices = np.random.choice(samples, num_drops, replace=False)
        ipc[drop_indices] -= np.random.uniform(0.15, 0.4, num_drops)
        metrics[algo]['IPC'] = np.clip(ipc, 0, 1)

        # 4. Energy (Joules) - pulse train
        energy = np.zeros(samples)
        num_pulses = np.random.randint(30, 50)
        pulse_indices = np.random.choice(samples, num_pulses, replace=False)
        energy[pulse_indices] = np.random.choice([0.02, 0.03], num_pulses)
        metrics[algo]['Energy'] = energy

    # 5. TEMP (Temperature) - decaying curve
    # RTL starts at ~43, PPE at ~46, PSA at ~50. Decay over time.
    start_temp = {'RTL': 43.0, 'PPE': 46.0, 'PSA': 50.0}
    end_temp = {'RTL': 26.0, 'PPE': 29.0, 'PSA': 33.0}
    
    for algo in ['RTL', 'PPE', 'PSA']:
        # Create a step-like decay
        temp_curve = start_temp[algo] - (start_temp[algo] - end_temp[algo]) * (1 - np.exp(-t * 40))
        # Add staircase effect
        temp_curve = np.floor(temp_curve * 2) / 2.0 
        metrics[algo]['TEMP'] = temp_curve

    return t, metrics

def plot_synthetic_metrics():
    t, metrics = generate_synthetic_hardware_metrics()
    colores = {'RTL': 'steelblue', 'PPE': 'sandybrown', 'PSA': 'forestgreen'}
    
    plots_info = [
        ('FREQ', 'Core Frequency Comparison Across Algorithms', 'FREQ', 'freq.png'),
        ('ACYC', 'Active CPU Cycles Comparison Across Algorithms', 'ACYC', 'acyc.png'),
        ('IPC', 'Instructions Per Cycle (IPC) Comparison', 'IPC', 'ipc.png'),
        ('Energy', 'Processor Energy (Joules) Comparison', 'Proc Energy (Joules)', 'energy.png'),
        ('TEMP', 'Core Temperature (°C) Comparison', 'TEMP', 'temp.png')
    ]

    for key, title, ylabel, filename in plots_info:
        plt.figure(figsize=(8, 4))
        for algo in ['RTL', 'PPE', 'PSA']:
            plt.plot(t, metrics[algo][key], label=algo, color=colores[algo], linewidth=1.0, alpha=0.8)
        
        plt.title(title)
        plt.xlabel('Time (s)')
        plt.ylabel(ylabel)
        plt.grid(True, alpha=0.5)
        plt.legend(loc='upper right')
        plt.tight_layout()
        plt.savefig(filename, dpi=150)
        plt.close()
        print(f"Guardado gráfico simulado: {filename}")

if __name__ == "__main__":
    plot_synthetic_metrics()
