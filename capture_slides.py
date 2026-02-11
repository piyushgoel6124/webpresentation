import pyautogui
import keyboard
import os
import time

# Configuration
# Provided coordinates: x, y, w, h
X, Y, W, H = 66, 147, 1537, 866
SAVE_FOLDER = "pyslides"

def start_capture():
    # Ensure output folder exists
    if not os.path.exists(SAVE_FOLDER):
        os.makedirs(SAVE_FOLDER)
        print(f"Created folder: {SAVE_FOLDER}")

    # Determine the starting index for sequential naming
    # This prevents overwriting files if the script is restarted
    existing_files = [f for f in os.listdir(SAVE_FOLDER) if f.startswith("slide_") and f.endswith(".png")]
    if existing_files:
        indices = []
        for f in existing_files:
            try:
                # Extract number from 'slide_N.png'
                num = int(f.split('_')[1].split('.')[0])
                indices.append(num)
            except (IndexError, ValueError):
                continue
        count = max(indices) + 1 if indices else 1
    else:
        count = 1

    print("--- Screenshot Capture Tool ---")
    print(f"Target Region: x={X}, y={Y}, width={W}, height={H}")
    print(f"Save Path: {os.path.abspath(SAVE_FOLDER)}")
    print("Instructions:")
    print("  - Press 'CTRL' to capture the region")
    print("  - Press 'ESC' to exit the script")
    print("-------------------------------")

    while True:
        try:
            # Check for escape key to exit
            if keyboard.is_pressed('esc'):
                print("Exiting capture tool...")
                break

            # Check for ctrl key
            if keyboard.is_pressed('ctrl'):
                # Take the region screenshot
                # Note: pyautogui uses (x, y, width, height)
                screenshot = pyautogui.screenshot(region=(X, Y, W, H))
                
                # Prepare filename
                filename = f"slide_{count:03d}.png"  # Using 03d for better sorting (slide_001.png)
                filepath = os.path.join(SAVE_FOLDER, filename)
                
                # Save the image
                screenshot.save(filepath)
                print(f"[{count}] Captured: {filename}")
                
                count += 1
                
                # Debounce: Wait until the key is released so we don't spam screenshots
                while keyboard.is_pressed('ctrl'):
                    time.sleep(0.1)
            
            # Brief sleep to keep CPU usage minimal
            time.sleep(0.01)
            
        except KeyboardInterrupt:
            print("\nStopped by user.")
            break
        except Exception as e:
            print(f"An unexpected error occurred: {e}")
            time.sleep(1)

if __name__ == "__main__":
    start_capture()
