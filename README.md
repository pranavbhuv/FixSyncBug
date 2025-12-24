# Sync Now Auto-Clicker

A macOS Python script that automatically detects and clicks a "Sync Now" button on screen using OCR. This literally is only useful for the weird iOS bug that breaks your iMessage due to sync issues. For some reason, this has been an issue for years, with no fix from Apple, so enjoy this "solution."

All you have to do is open the "Screen Mirroring" app on your Mac, go to the iCloud settings where your "Sync Now" is present (on the screenshared iPhone), and run this script.

![You can continue using your laptop normally while it runs.](click_debug.png)

Just have a setup similar to this, and you can continue using your laptop normally while it runs. As long as the "Sync Now" button is visible, the script will click it.

## Features

- Automatically scans the screen for "Sync Now" text using OCR (Tesseract)
- Clicks the button when found (double-click)
- Works with Retina displays (handles 2x scaling automatically)
- Saves/restores mouse position after clicking
- Restores app focus after clicking (so you stay in your current app)
- Saves a debug screenshot showing where it clicked

## Requirements

- macOS
- Python 3.9+
- Tesseract OCR

## Setup

1. Install Tesseract OCR:
   ```bash
   brew install tesseract
   ```

2. Install Python dependencies:
   ```bash
   pip3 install -r requirements.txt
   ```

3. Grant Accessibility permissions:
   - Open System Settings -> Privacy & Security -> Accessibility
   - Add and enable your Terminal app (or the IDE you run the script from)

4. Grant Screen Recording permissions:
   - Open System Settings -> Privacy & Security -> Screen Recording
   - Add and enable your Terminal app (or IDE)

## Usage

Run the script:
```bash
python3 sync_clicker.py
```

The script will:
- Scan the screen every 2 seconds
- When "Sync Now" is found, click it and restore your cursor/focus
- Save a debug screenshot to `click_debug.png` showing the click location

Press `Ctrl+C` to stop.

## Files

- `sync_clicker.py` - Main script
- `requirements.txt` - Python dependencies
- `click_debug.png` - Debug screenshot (created on first click)
