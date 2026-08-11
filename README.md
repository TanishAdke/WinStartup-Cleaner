# WinStartup-Cleaner

A lightweight, set-and-forget Windows utility that automatically runs on boot to clear out temporary files, browser caches, and game launcher data.

## Why this exists

Windows has a habit of holding onto a lot of junk data over time. Things like system temp files, Windows update downloads, Chrome/Edge cache, and game launcher web caches (Steam, Epic) can silently eat up gigabytes of storage space.

While there are plenty of disk cleaning tools out there, most of them require manual intervention, have bloated UIs, or run heavy background services. I wanted something simple that just runs quickly in the background every time I turn on my computer, cleans what needs to be cleaned, and closes itself. 

## Features

- **Automated Startup:** Automatically registers itself to the Windows registry to run once per boot. 
- **Targeted Cleaning:** Safely clears standard temporary directories along with web caches for Google Chrome, Microsoft Edge, Steam, and Epic Games Launcher.
- **Data Safe:** It specifically targets volatile caches. It will not touch your saved passwords, browsing history, or cookies.
- **Native Notifications:** Sends a native Windows Action Center notification summarizing exactly how much space was freed up. If there was nothing to clean, it lets you know.
- **Zero Dependencies:** Bundled as a standalone executable. No installation required.

## How to use it

1. Download the `startup_cleaner.exe` from the `dist` folder.
2. Double click the executable. 

The first time you run it, it will clean your current temp files, show you a desktop notification with the results, and automatically add itself to your Windows startup registry. From then on, it will silently run in the background every time you boot your computer.

If a file is currently in use or locked by the system, the script will gracefully skip it and continue cleaning the rest.

## Build it yourself

If you prefer to compile the executable yourself rather than using the provided one:

1. Clone this repository.
2. Open a terminal in the project directory.
3. Run PyInstaller to build the project:

```bash
pyinstaller --noconsole --onefile startup_cleaner.py
```

The new executable will be generated in the `dist` folder.

## Note on permissions

The script is designed to run with standard user privileges to avoid annoying UAC popups every time you start your computer. Because of this, it might silently skip certain protected system folders (like `C:\Windows\Prefetch`) if it doesn't have the necessary admin rights. This is intentional and expected behavior.
