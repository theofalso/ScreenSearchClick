import cv2
import pyautogui
import numpy as np
import time
import os
import sys
import json


BASE_DIR = os.path.dirname(sys.executable if getattr(sys, 'frozen', False) else os.path.abspath(__file__))

IMAGES_DIR = os.path.join(BASE_DIR, 'images')

CONFIG_PATH = os.path.join(BASE_DIR, 'config.json')
try:
    with open(CONFIG_PATH, 'r') as config_file:
        config = json.load(config_file)
        click_interval_seconds = float(config.get('click_interval_seconds', 7))
except Exception as e:
    print(f"Warning: Could not load config.json ({e}), using default interval of 7 seconds.")
    click_interval_seconds = 7

if not os.path.exists(IMAGES_DIR):
    print(f"Error: The images folder was not found at '{IMAGES_DIR}'. Please make sure it exists next to the executable or script.")
    input("Press Enter to exit...")
    exit(1)
image_filenames = [f for f in os.listdir(IMAGES_DIR) if f.lower().endswith(('.png', '.jpg', '.jpeg', '.bmp'))]
if not image_filenames:
    print(f"Error: No image files found in the folder '{IMAGES_DIR}'. Please add at least one image file (png, jpg, jpeg, bmp).")
    input("Press Enter to exit...")
    exit(1)
templates = []
template_sizes = []
for filename in image_filenames:
    image_path = os.path.join(IMAGES_DIR, filename)
    template = cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)
    if template is not None:
        templates.append(template)
        template_sizes.append(template.shape[:2])  # (height, width)
    else:
        print(f"Warning: Could not load image {image_path}")

# mian function to find and click
def find_and_click():
    screenshot = pyautogui.screenshot()
    screenshot_array = np.array(screenshot)
    screen_gray = cv2.cvtColor(screenshot_array, cv2.COLOR_RGB2GRAY)

    for idx, template in enumerate(templates):
        result = cv2.matchTemplate(screen_gray, template, cv2.TM_CCOEFF_NORMED)
        _, max_val, _, max_loc = cv2.minMaxLoc(result)
        threshold = 0.7
        if max_val >= threshold:
            print(f"Button '{image_filenames[idx]}' found!")
            button_x, button_y = max_loc
            template_h, template_w = template_sizes[idx]
            center_x = button_x + template_w // 2
            center_y = button_y + template_h // 2
            pyautogui.moveTo(center_x, center_y, duration=0.5)
            pyautogui.click()
            return 0
    print("Button not found. Awaiting 7 seconds")
    return 0

print("Set Wabbajack to fullscreen mode.")
input("Press Enter to begin. (Press CTRL + C to close the program.)\n")

while True:
    find_and_click()
    time.sleep(click_interval_seconds)