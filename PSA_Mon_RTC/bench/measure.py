# bench/measure.py

import os
import json
import time
import psutil

def get_environment_info():
    env = {
        "wall_time": {
            "available": True,
            "source": "time.perf_counter_ns"
        },
        "op_counter": {
            "available": True,
            "source": "bench.op_counter"
        },
        "cpu": {
            "count": psutil.cpu_count(),
            "frequency": None
        },
        "intel_pcm": {
            "available": False,
            "reason": "command/library not found"
        },
        "perf_stat": {
            "available": False,
            "reason": "command not found"
        },
        "rapl_energy": {
            "available": False,
            "reason": "permission denied or file not found"
        }
    }
    
    try:
        freq = psutil.cpu_freq()
        if freq:
            env["cpu"]["frequency"] = {
                "current": freq.current,
                "min": freq.min,
                "max": freq.max
            }
    except Exception:
        pass
        
    # Check if RAPL is accessible
    rapl_path = "/sys/class/powercap/intel-rapl/intel-rapl:0/energy_uj"
    if os.path.exists(rapl_path):
        try:
            with open(rapl_path, "r") as f:
                f.read()
            env["rapl_energy"]["available"] = True
            env["rapl_energy"]["source"] = rapl_path
            env["rapl_energy"].pop("reason", None)
        except PermissionError:
            env["rapl_energy"]["reason"] = "Permission denied"
        except Exception as e:
            env["rapl_energy"]["reason"] = str(e)
            
    return env

def save_environment_report():
    env = get_environment_info()
    os.makedirs("report", exist_ok=True)
    with open("report/environment.json", "w") as f:
        json.dump(env, f, indent=4)
    return env
