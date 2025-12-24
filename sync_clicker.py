#!/usr/bin/env python3
"""
Sync Now Auto-Clicker
Automatically detects and clicks a "Sync Now" button on screen using OCR.
"""

import time
import sys

try:
    import pyautogui
    from PIL import ImageDraw
    import pytesseract
except ImportError:
    print("Missing required packages. Please install them with:")
    print("  pip3 install -r requirements.txt")
    print("\nAlso install Tesseract OCR with:")
    print("  brew install tesseract")
    sys.exit(1)

DEBUG_SCREENSHOT_PATH = "click_debug.png"
SEARCH_TEXT = "Sync Now"
CHECK_INTERVAL = 2


def get_retina_scale_factor() -> float:
    """Get the Retina display scale factor (typically 2.0 on Retina, 1.0 on non-Retina)."""
    try:
        from AppKit import NSScreen
        return NSScreen.mainScreen().backingScaleFactor()
    except ImportError:
        return 1.0


def scale_coordinates(x: int, y: int) -> tuple[int, int]:
    """Scale screenshot coordinates to screen points for Retina displays."""
    scale = get_retina_scale_factor()
    return (int(x / scale), int(y / scale))


def save_debug_screenshot(x: int, y: int) -> None:
    """Save a screenshot with a red crosshair marking where the click will happen."""
    screenshot = pyautogui.screenshot()
    draw = ImageDraw.Draw(screenshot)
    radius = 30
    draw.ellipse([x - radius, y - radius, x + radius, y + radius], outline="red", width=4)
    draw.line([x - radius - 10, y, x + radius + 10, y], fill="red", width=3)
    draw.line([x, y - radius - 10, x, y + radius + 10], fill="red", width=3)
    screenshot.save(DEBUG_SCREENSHOT_PATH)


def get_mouse_position() -> tuple[int, int]:
    """Get current mouse position in screen points."""
    try:
        from Quartz import CGEventCreate, CGEventGetLocation
        event = CGEventCreate(None)
        loc = CGEventGetLocation(event)
        return (int(loc.x), int(loc.y))
    except ImportError:
        pos = pyautogui.position()
        return (pos.x, pos.y)


def get_frontmost_app():
    """Get the currently focused application."""
    try:
        from AppKit import NSWorkspace
        return NSWorkspace.sharedWorkspace().frontmostApplication()
    except ImportError:
        return None


def restore_app_focus(app) -> None:
    """Restore focus to the given application."""
    if app is None:
        return
    try:
        app.activateWithOptions_(1 << 1)  # NSApplicationActivateIgnoringOtherApps
    except Exception:
        pass


def find_sync_now_simple() -> tuple[int, int] | None:
    """Find 'Sync Now' text on screen using simple word matching."""
    screenshot = pyautogui.screenshot()
    data = pytesseract.image_to_data(screenshot, output_type=pytesseract.Output.DICT)
    words = data['text']

    for i, word in enumerate(words):
        if word.lower() == 'sync' and i + 1 < len(words):
            if words[i + 1].lower() == 'now':
                x1, y1 = data['left'][i], data['top'][i]
                x2 = data['left'][i + 1] + data['width'][i + 1]
                y2 = data['top'][i + 1] + data['height'][i + 1]
                return ((x1 + x2) // 2, (y1 + y2) // 2)
    return None


def find_text_on_screen(search_text: str) -> tuple[int, int] | None:
    """Find arbitrary text on screen using fuzzy matching."""
    screenshot = pyautogui.screenshot()
    data = pytesseract.image_to_data(screenshot, output_type=pytesseract.Output.DICT)
    search_lower = search_text.lower()
    words = data['text']

    for i, word in enumerate(words):
        if not word:
            continue
        if search_lower in word.lower() or word.lower() in search_lower:
            start_idx, end_idx = i, i
            for j in range(i, min(i + 5, len(words))):
                if words[j] and search_lower in ' '.join(words[i:j+1]).lower():
                    end_idx = j
                    break

            if search_lower in ' '.join(words[start_idx:end_idx+1]).lower():
                x = data['left'][start_idx]
                y = data['top'][start_idx]
                w = sum(data['width'][start_idx:end_idx+1]) + (end_idx - start_idx) * 5
                h = max(data['height'][start_idx:end_idx+1]) if data['height'][start_idx:end_idx+1] else 0
                return (x + w // 2, y + h // 2)
    return None


def click_at(x: int, y: int) -> None:
    """Click at the given screenshot coordinates, restoring mouse position and app focus after."""
    scaled_x, scaled_y = scale_coordinates(x, y)
    original_x, original_y = get_mouse_position()
    original_app = get_frontmost_app()

    try:
        from Quartz.CoreGraphics import (
            CGEventCreateMouseEvent, CGEventPost,
            kCGEventLeftMouseDown, kCGEventLeftMouseUp, kCGEventMouseMoved,
            kCGHIDEventTap, CGPointMake, CGWarpMouseCursorPosition,
        )
        from Quartz import CGEventSetIntegerValueField, kCGMouseEventClickState

        point = CGPointMake(scaled_x, scaled_y)

        # Move to target
        CGWarpMouseCursorPosition(point)
        time.sleep(0.05)

        # Mouse moved event
        move_event = CGEventCreateMouseEvent(None, kCGEventMouseMoved, point, 0)
        if move_event:
            CGEventPost(kCGHIDEventTap, move_event)
        time.sleep(0.05)

        # Double-click
        for click_count in [1, 2]:
            mouse_down = CGEventCreateMouseEvent(None, kCGEventLeftMouseDown, point, 0)
            if mouse_down:
                CGEventSetIntegerValueField(mouse_down, kCGMouseEventClickState, click_count)
                CGEventPost(kCGHIDEventTap, mouse_down)

            mouse_up = CGEventCreateMouseEvent(None, kCGEventLeftMouseUp, point, 0)
            if mouse_up:
                CGEventSetIntegerValueField(mouse_up, kCGMouseEventClickState, click_count)
                CGEventPost(kCGHIDEventTap, mouse_up)
            time.sleep(0.05)

        # Restore mouse position and app focus
        CGWarpMouseCursorPosition(CGPointMake(original_x, original_y))
        time.sleep(0.1)
        restore_app_focus(original_app)

    except ImportError:
        pyautogui.moveTo(scaled_x, scaled_y)
        pyautogui.doubleClick(scaled_x, scaled_y)
        pyautogui.moveTo(original_x, original_y)
        restore_app_focus(original_app)


def main():
    print("=" * 50)
    print("Sync Now Auto-Clicker")
    print("=" * 50)
    print(f'Looking for: "{SEARCH_TEXT}"')
    print(f"Check interval: {CHECK_INTERVAL} seconds")
    print("Press Ctrl+C to stop\n")

    pyautogui.FAILSAFE = True
    clicks_count = 0

    try:
        while True:
            print(f"[{time.strftime('%H:%M:%S')}] Scanning...", end=" ")

            coordinates = find_sync_now_simple()
            if not coordinates:
                coordinates = find_text_on_screen(SEARCH_TEXT)

            if coordinates:
                x, y = coordinates
                print("FOUND! Clicking...")
                save_debug_screenshot(x, y)
                click_at(x, y)
                clicks_count += 1
                print(f"  Clicks: {clicks_count}")
                time.sleep(1)
            else:
                print("Not found")

            time.sleep(CHECK_INTERVAL)

    except KeyboardInterrupt:
        print(f"\n\nStopped. Total clicks: {clicks_count}")
        sys.exit(0)


if __name__ == "__main__":
    main()
