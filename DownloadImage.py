
"""
KwickPOS / KwickMenu Online Order Image Scraper & Downloader
=============================================================

Description:
    This script automates downloading product/menu item images from a KwickPOS /
    KwickMenu online ordering site (e.g., Mama Chicken). It scans a configurable
    sequential range of image IDs (e.g., 1.jpg to 200.jpg) and saves valid images
    to a designated local folder.

Key Features & Workflow:
    1. Sequential Fetching:
       Iterates from START_NUMBER through END_NUMBER, constructing target URLs.
    2. Smart Resumption & Deduplication:
       Checks if an image file already exists locally; skips to save bandwidth and time.
    3. Content Validation:
       Inspects HTTP response headers (Content-Type) to confirm the file is an image
       before writing to disk, avoiding corrupt/HTML error downloads.
    4. Anti-Scraping / Rate Limit Protection:
       - Uses a persistent HTTP session with custom User-Agent headers.
       - Adds a polite randomized delay (MIN_DELAY to MAX_DELAY seconds) between requests.
       - Gracefully halts execution if server rate limiting (HTTP 429) is encountered.
    5. Robust Error Handling:
       - Handles 404 (file not found) and general network/connection failures cleanly.
       - Implements a request timeout (20s) to prevent hanging.
    6. Run Summary:
       Outputs totals for downloaded, skipped, and failed attempts upon completion.

Requirements:
    pip install requests

Configuration:
    - BASE_URL: The base image endpoint URL.
    - SAVE_FOLDER: Directory where downloaded images will be stored.
    - START_NUMBER / END_NUMBER: Range of numeric image filenames to attempt.
    - MIN_DELAY / MAX_DELAY: Range of random delay (seconds) between requests.
"""

import os
import time
import random
import requests

BASE_URL = "https://example_store.kwickmenu.com/img/"
SAVE_FOLDER = "ExampleStore_Images"

START_NUMBER = 1
END_NUMBER = 200

# Request delay: 3–6 seconds
MIN_DELAY = 3
MAX_DELAY = 6

os.makedirs(SAVE_FOLDER, exist_ok=True)

session = requests.Session()
session.headers.update({
    "User-Agent": "Mozilla/5.0"
})

downloaded = 0
skipped = 0
failed = 0

for i in range(START_NUMBER, END_NUMBER + 1):

    filename = f"{i}.jpg"
    image_url = BASE_URL + filename
    save_path = os.path.join(SAVE_FOLDER, filename)

    # Skip existing files
    if os.path.exists(save_path):
        print(f"[SKIP] {filename} already exists")
        skipped += 1
        continue

    try:
        response = session.get(image_url, timeout=20)

        if response.status_code == 200:

            content_type = response.headers.get("Content-Type", "")

            if content_type.lower().startswith("image/"):
                with open(save_path, "wb") as file:
                    file.write(response.content)

                print(f"[OK] Downloaded {filename}")
                downloaded += 1

            else:
                print(f"[SKIP] {filename} is not an image")
                skipped += 1

        elif response.status_code == 404:
            print(f"[NOT FOUND] {filename}")
            skipped += 1

        elif response.status_code == 429:
            print("[WARNING] Server rate limit detected.")
            print("Stopping to avoid further requests.")
            failed += 1
            break

        else:
            print(f"[ERROR] {filename}: HTTP {response.status_code}")
            failed += 1

    except requests.RequestException as e:
        print(f"[ERROR] {filename}: {e}")
        failed += 1

    # Random delay between requests
    if i < END_NUMBER:
        delay = random.uniform(MIN_DELAY, MAX_DELAY)
        print(f"Waiting {delay:.1f} seconds...\n")
        time.sleep(delay)

session.close()

print("\n========== SUMMARY ==========")
print(f"Downloaded: {downloaded}")
print(f"Skipped:    {skipped}")
print(f"Failed:     {failed}")
print("=============================")
