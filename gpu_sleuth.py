import time
import logging
import psutil
import wmi
import json
import numpy as np
from collections import defaultdict, deque
from win11toast import toast
from actions import handle_toast_action

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

# Configuration
INTERVAL = 5 # seconds
HISTORY_LEN = 20 # 100 seconds of history
Z_SCORE_THRESHOLD = 2.5 # Z-score to trigger anomaly

# Track history per PID: pid -> { 'cpu': deque, 'io': deque, 'gpu': deque }
history = defaultdict(lambda: {'cpu': deque(maxlen=HISTORY_LEN), 'io': deque(maxlen=HISTORY_LEN), 'gpu': deque(maxlen=HISTORY_LEN)})
last_io = {}
notified_pids = set()

def get_gpu_processes():
    gpu_procs = defaultdict(float)
    try:
        c = wmi.WMI()
        for gpu in c.Win32_PerfFormattedData_GPUPerformanceCounters_GPUEngine():
            if 'pid_' in gpu.Name and gpu.UtilizationPercentage:
                util = float(gpu.UtilizationPercentage)
                if util > 0:
                    parts = gpu.Name.split('_')
                    if len(parts) >= 2 and parts[1].isdigit():
                        pid = int(parts[1])
                        gpu_procs[pid] += util
        return dict(gpu_procs)
    except Exception as e:
        logging.error(f"Error accessing WMI GPU Counters: {e}")
        return {}

def trigger_alert(pid, name, exe_path, reason):
    if pid in notified_pids:
        return
    
    logging.warning(f"Anomaly detected for {name} (PID: {pid}): {reason}")
    notified_pids.add(pid)
    
    buttons = [
        {
            'activationType': 'protocol',
            'arguments': json.dumps({'action': 'kill', 'pid': pid}),
            'content': 'Kill Process'
        }
    ]
    if exe_path:
        buttons.append({
            'activationType': 'protocol',
            'arguments': json.dumps({'action': 'force_igpu', 'pid': pid, 'path': exe_path}),
            'content': 'Force to iGPU & Kill'
        })
    
    toast(
        "Discrete GPU Sleuth Alert",
        f"Background task '{name}' is draining battery!\nReason: {reason}",
        on_click=handle_toast_action,
        buttons=buttons,
        duration="long"
    )

def calculate_z_score(val, history_deque):
    if len(history_deque) < 5:
        return 0
    mean = np.mean(history_deque)
    std = np.std(history_deque)
    if std == 0:
        return 0
    return (val - mean) / std

def main():
    logging.info("Starting Discrete GPU Sleuth...")
    
    while True:
        # --- TEST OVERRIDE ---
        # Temporarily force to True for testing while plugged in
        on_battery = True 
        
        # Original logic:
        # battery = psutil.sensors_battery()
        # on_battery = battery is not None and not battery.power_plugged
        
        logging.info("Querying WMI for GPU usage... (This may take ~30s)")
        gpu_procs = get_gpu_processes()
        logging.info(f"WMI query complete. Found {len(gpu_procs)} processes using the GPU.")
        
        # We only monitor processes that are using the GPU to find dGPU hijackers
        for pid, gpu_util in gpu_procs.items():
            try:
                proc = psutil.Process(pid)
                name = proc.name()
                exe_path = proc.exe()
                cpu = proc.cpu_percent(interval=None) # Non-blocking
                
                io_counters = proc.io_counters()
                current_io = io_counters.read_bytes + io_counters.write_bytes if io_counters else 0
                io_rate = current_io - last_io.get(pid, current_io)
                last_io[pid] = current_io
                
                hist = history[pid]
                
                # Check anomalies if we have enough history and on battery
                if on_battery:
                    cpu_z = calculate_z_score(cpu, hist['cpu'])
                    io_z = calculate_z_score(io_rate, hist['io'])
                    gpu_z = calculate_z_score(gpu_util, hist['gpu'])
                    
                    if cpu_z > Z_SCORE_THRESHOLD:
                        trigger_alert(pid, name, exe_path, f"CPU spike (Z={cpu_z:.1f})")
                    elif io_z > Z_SCORE_THRESHOLD:
                        trigger_alert(pid, name, exe_path, f"Disk I/O spike (Z={io_z:.1f})")
                    elif gpu_z > Z_SCORE_THRESHOLD:
                        trigger_alert(pid, name, exe_path, f"GPU Utilization spike (Z={gpu_z:.1f})")
                
                # Update history
                hist['cpu'].append(cpu)
                hist['io'].append(io_rate)
                hist['gpu'].append(gpu_util)
                
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                if pid in history:
                    del history[pid]
                if pid in last_io:
                    del last_io[pid]
        
        time.sleep(INTERVAL)

if __name__ == "__main__":
    main()
