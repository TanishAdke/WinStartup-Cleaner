# WinStartup-Cleaner

A lightweight, set-and-forget Windows utility that runs on boot to clear temporary files, browser caches, and game launcher web caches — then closes itself.

![Python](https://img.shields.io/badge/Python-3.x-3776AB?style=flat-square&logo=python&logoColor=white)
![Platform](https://img.shields.io/badge/platform-Windows%2010%2F11-0078D6?style=flat-square&logo=windows&logoColor=white)
![License](https://img.shields.io/badge/license-MIT-2ea043?style=flat-square)

---

## Why This Exists

Windows accumulates gigabytes of volatile data across system temp folders, Windows Update caches, Chrome/Edge caches, and game launcher caches (Steam, Epic Games). Instead of a bloated disk cleaner running a heavy background service, `WinStartup-Cleaner` runs once at login, reports how much space it reclaimed, and exits.

## Features

- **Automated Startup:** Self-registers in the Windows startup registry key to run once per boot.
- **Targeted Cleaning:** Clears standard temp directories plus web caches for Google Chrome, Microsoft Edge, Steam, and Epic Games Launcher.
- **Data Safe:** Only targets volatile caches — never touches saved passwords, browsing history, or cookies.
- **Native Notifications:** Displays a Windows Action Center toast summarizing space freed.
- **Graceful Skipping:** In-use or locked files are skipped without crashing.
- **Standalone Build:** Ships as a PyInstaller executable (`dist/startup_cleaner.exe`).

## Usage

1. Grab `startup_cleaner.exe` from the `dist` folder.
2. Run it once — it cleans immediately, shows a notification, and adds itself to Windows startup.

## Building from Source

```bash
pip install -r requirements.txt
pyinstaller --noconsole --onefile startup_cleaner.py
```

The compiled executable is output to `dist/`.

## Note on Permissions

Runs with standard user privileges to avoid UAC prompts at login, so protected system folders (such as `C:\Windows\Prefetch`) may be skipped safely if admin rights aren't present.

## License

Licensed under the [MIT License](LICENSE).
