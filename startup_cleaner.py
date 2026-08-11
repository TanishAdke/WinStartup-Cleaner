import os
import shutil
import winreg
import sys
import logging

# Set up logging for debugging (will output to a file if run as a background exe)
log_file = os.path.join(os.environ.get('TEMP', 'C:\\'), 'startup_cleaner.log')
logging.basicConfig(filename=log_file, level=logging.INFO, format='%(asctime)s - %(message)s')

def clean_directory(folder_path):
    if not folder_path or not os.path.exists(folder_path):
        return 0
        
    logging.info(f"Cleaning: {folder_path}")
    cleared_count = 0
    failed_count = 0
    bytes_freed = 0
    
    try:
        items = os.listdir(folder_path)
    except Exception as e:
        logging.warning(f"Access denied to read directory {folder_path}: {e}")
        return 0
        
    for item in items:
        item_path = os.path.join(folder_path, item)
        try:
            # Calculate size before deletion
            item_size = 0
            if os.path.isfile(item_path) or os.path.islink(item_path):
                item_size = os.path.getsize(item_path)
            elif os.path.isdir(item_path):
                for dirpath, _, filenames in os.walk(item_path):
                    for f in filenames:
                        fp = os.path.join(dirpath, f)
                        if not os.path.islink(fp):
                            try:
                                item_size += os.path.getsize(fp)
                            except Exception:
                                pass # Skip if can't read size
                            
            if os.path.isfile(item_path) or os.path.islink(item_path):
                os.remove(item_path)
            elif os.path.isdir(item_path):
                shutil.rmtree(item_path)
                
            cleared_count += 1
            bytes_freed += item_size
        except Exception as e:
            # Files in use will throw PermissionError or OSError, we just skip them.
            failed_count += 1
            
    logging.info(f"Finished {folder_path}. Cleared: {cleared_count}, Failed/Locked: {failed_count}")
    return bytes_freed

def add_to_startup():
    """Adds this executable to the Windows Registry to run on startup."""
    try:
        # Get the path to the running executable (or script if running in python)
        exe_path = sys.executable if getattr(sys, 'frozen', False) else os.path.abspath(__file__)
        
        # Define the registry key
        key_path = r"Software\Microsoft\Windows\CurrentVersion\Run"
        app_name = "StartupCleaner"
        
        # Open the registry key for writing
        key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, key_path, 0, winreg.KEY_ALL_ACCESS)
        
        # Check if it's already there to avoid unnecessary writes
        try:
            current_val, _ = winreg.QueryValueEx(key, app_name)
            if current_val == f'"{exe_path}"':
                winreg.CloseKey(key)
                return
        except WindowsError:
            pass
            
        # Add the registry key with quotes to handle spaces in paths
        winreg.SetValueEx(key, app_name, 0, winreg.REG_SZ, f'"{exe_path}"')
        winreg.CloseKey(key)
        logging.info("Successfully registered application in startup registry.")
        
    except Exception as e:
        logging.error(f"Failed to add to startup: {e}")

def main():
    logging.info("--- Startup Cleaner Started ---")
    
    # 1. Register to startup (so if it's run manually the first time, it registers itself)
    add_to_startup()
    
    local_app_data = os.environ.get('LOCALAPPDATA', '')
    
    # 2. Define folders to clean
    folders_to_clean = [
        os.environ.get('TEMP'),
        os.environ.get('TMP'),
        r'C:\Windows\Temp',
        r'C:\Windows\Prefetch',
        r'C:\Windows\SoftwareDistribution\Download',
    ]
    
    if local_app_data:
        folders_to_clean.extend([
            os.path.join(local_app_data, r'Google\Chrome\User Data\Default\Cache'),
            os.path.join(local_app_data, r'Google\Chrome\User Data\Default\Cache\Cache_Data'),
            os.path.join(local_app_data, r'Microsoft\Edge\User Data\Default\Cache'),
            os.path.join(local_app_data, r'Microsoft\Edge\User Data\Default\Cache\Cache_Data'),
            os.path.join(local_app_data, r'Steam\htmlcache'),
            os.path.join(local_app_data, r'EpicGamesLauncher\Saved\webcache')
        ])
    
    # 3. Clean each folder and track space freed
    total_bytes_freed = 0
    for folder in set(folders_to_clean): # set removes duplicates if TEMP and TMP are the same
        if folder:
            total_bytes_freed += clean_directory(folder)
            
    # 4. Display Toast Notification
    mb_freed = total_bytes_freed / (1024 * 1024)
    if mb_freed == 0:
        toast_msg = "Your PC is already clean! (0 MB freed)"
    elif mb_freed > 1024:
        gb_freed = mb_freed / 1024
        toast_msg = f"Freed up {gb_freed:.2f} GB of junk files."
    else:
        toast_msg = f"Freed up {mb_freed:.2f} MB of junk files."
        
    logging.info(toast_msg)
    try:
        import base64
        ps_script = f"""
[Windows.UI.Notifications.ToastNotificationManager, Windows.UI.Notifications, ContentType = WindowsRuntime] | Out-Null
$template = [Windows.UI.Notifications.ToastNotificationManager]::GetTemplateContent([Windows.UI.Notifications.ToastTemplateType]::ToastText02)
$textNodes = $template.GetElementsByTagName('text')
$textNodes.Item(0).AppendChild($template.CreateTextNode('Startup Cleaner')) | Out-Null
$textNodes.Item(1).AppendChild($template.CreateTextNode('{toast_msg}')) | Out-Null
$toast = [Windows.UI.Notifications.ToastNotification]::new($template)
$notifier = [Windows.UI.Notifications.ToastNotificationManager]::CreateToastNotifier('StartupCleaner')
$notifier.Show($toast)
"""
        encoded = base64.b64encode(ps_script.encode('utf-16le')).decode('utf-8')
        
        import ctypes
        # SW_HIDE = 0
        ctypes.windll.shell32.ShellExecuteW(
            None, 
            "open", 
            "powershell", 
            f"-NoProfile -WindowStyle Hidden -EncodedCommand {encoded}", 
            None, 
            0
        )
    except Exception as e:
        logging.error(f"Failed to show toast: {e}")
            
    logging.info("--- Startup Cleaner Finished ---")
    
if __name__ == "__main__":
    main()
    sys.exit(0) # Kill itself
