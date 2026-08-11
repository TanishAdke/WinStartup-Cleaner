import psutil
import winreg
import logging
import json

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def kill_process(pid: int):
    """Forcefully terminates the process using psutil."""
    try:
        process = psutil.Process(pid)
        name = process.name()
        process.kill()
        logging.info(f"Killed process {pid} ({name})")
        return True
    except psutil.NoSuchProcess:
        logging.warning(f"Process {pid} not found.")
        return False
    except psutil.AccessDenied:
        logging.error(f"Access denied to kill process {pid}.")
        return False
    except Exception as e:
        logging.error(f"Error killing process {pid}: {e}")
        return False

def force_igpu(executable_path: str):
    """Modifies the Windows DirectX user GPU preferences registry key to force the application to use power-saving graphics."""
    try:
        key = winreg.CreateKey(winreg.HKEY_CURRENT_USER, r"SOFTWARE\Microsoft\DirectX\UserGpuPreferences")
        winreg.SetValueEx(key, executable_path, 0, winreg.REG_SZ, "GpuPreference=1;")
        winreg.CloseKey(key)
        logging.info(f"Set {executable_path} to use iGPU (GpuPreference=1;)")
        return True
    except Exception as e:
        logging.error(f"Error setting registry key for {executable_path}: {e}")
        return False

def handle_toast_action(args):
    """Callback for win11toast buttons."""
    arguments = args.get('arguments', '')
    try:
        data = json.loads(arguments)
        action = data.get('action')
        if action == 'kill':
            pid = data.get('pid')
            if pid:
                kill_process(pid)
        elif action == 'force_igpu':
            path = data.get('path')
            pid = data.get('pid')
            if path:
                force_igpu(path)
            if pid:
                kill_process(pid) # Also kill it so it can be restarted with new settings
    except json.JSONDecodeError:
        logging.error(f"Failed to parse toast arguments: {arguments}")
    except Exception as e:
        logging.error(f"Error in handle_toast_action: {e}")
