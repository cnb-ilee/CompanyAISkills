"""
KwickPOS / KwickMenu Online Order Image Scraper & Downloader
=============================================================

Description:
    This script automates downloading product/menu item images from a KwickPOS /
    KwickMenu online ordering site for a specified store. It scans a configurable
    sequential range of image IDs (e.g., 1.jpg to 200.jpg) from
    `https://<store_name>.kwickmenu.com/img/` and saves valid images to a local
    folder named `<store_name>_Images`.

Key Features & Workflow:
    1. Command-Line Parameters:
       Accepts the store name (subdomain) and start/end image numbers as CLI
       arguments so it can be reused across any KwickMenu store without editing code.
    2. Sequential Fetching:
       Iterates from start_number through end_number, constructing target URLs.
    3. Smart Resumption & Deduplication:
       Checks if an image file already exists locally; skips to save bandwidth and time.
    4. Content Validation:
       Inspects HTTP response headers (Content-Type) to confirm the file is an image
       before writing to disk, avoiding corrupt/HTML error downloads.
    5. Anti-Scraping / Rate Limit Protection:
       - Uses a persistent HTTP session with custom User-Agent headers.
       - Adds a polite randomized delay (MIN_DELAY to MAX_DELAY seconds) between requests.
       - Gracefully halts execution if server rate limiting (HTTP 429) is encountered.
    6. Robust Error Handling & Early Exit:
       - Handles 404 (file not found) and general network/connection failures cleanly.
       - Stops gracefully if 10 consecutive image IDs are not found (404 / non-image).
       - Implements a request timeout (20s) to prevent hanging.
    7. Run Summary:
       Outputs totals for downloaded, skipped, and failed attempts upon completion.

Requirements:
    pip install requests

Usage:
    python DownloadImage.py <store_name> [start_number] [end_number]

Examples:
    python DownloadImage.py example_store 1 200
    python DownloadImage.py example_store 50 150
    python DownloadImage.py example_store           # Defaults to 1..200
    python DownloadImage.py example_store 1 100 --output CustomFolder
    python DownloadImage.py example_store 1 100 --min-delay 0.2 --max-delay 0.5
"""

import argparse
import os
import random
import re
import time
import requests

# Default request delay: 0.5–1.5 seconds
DEFAULT_MIN_DELAY = 0.5
DEFAULT_MAX_DELAY = 1.5
MAX_CONSECUTIVE_NOT_FOUND = 10


def parse_args():
    """Parse and validate command-line arguments."""
    parser = argparse.ArgumentParser(
        description="Download sequential menu images from a KwickMenu online ordering store."
    )
    parser.add_argument(
        "store_name",
        help="Store subdomain name on kwickmenu.com (e.g., 'example_store' for example_store.kwickmenu.com).",
    )
    parser.add_argument(
        "start_number",
        nargs="?",
        type=int,
        default=1,
        help="Starting image number (default: 1).",
    )
    parser.add_argument(
        "end_number",
        nargs="?",
        type=int,
        default=200,
        help="Ending image number, inclusive (default: 200).",
    )
    parser.add_argument(
        "-o",
        "--output",
        default=None,
        help="Optional custom output folder (default: <store_name>_Images).",
    )
    parser.add_argument(
        "--min-delay",
        type=float,
        default=DEFAULT_MIN_DELAY,
        help=f"Minimum delay in seconds between requests (default: {DEFAULT_MIN_DELAY}).",
    )
    parser.add_argument(
        "--max-delay",
        type=float,
        default=DEFAULT_MAX_DELAY,
        help=f"Maximum delay in seconds between requests (default: {DEFAULT_MAX_DELAY}).",
    )

    args = parser.parse_args()

    store = args.store_name.strip().lower()
    if not re.fullmatch(r"[a-z0-9-]+", store):
        parser.error("store_name must contain only letters, numbers, or hyphens.")

    if args.start_number < 0:
        parser.error("start_number must be 0 or greater.")
    if args.end_number < args.start_number:
        parser.error("end_number must be greater than or equal to start_number.")
    if args.min_delay < 0 or args.max_delay < args.min_delay:
        parser.error("Delays must be >= 0 and max-delay must be >= min-delay.")

    args.store_name = store
    if not args.output:
        args.output = f"{store}_Images"

    return args


def download_images(
    store_name: str,
    start_number: int,
    end_number: int,
    save_folder: str,
    min_delay: float = DEFAULT_MIN_DELAY,
    max_delay: float = DEFAULT_MAX_DELAY,
) -> None:
    """Download sequential images from <store_name>.kwickmenu.com/img/ into save_folder."""
    base_url = f"https://{store_name}.kwickmenu.com/img/"
    os.makedirs(save_folder, exist_ok=True)

    print(f"Store:  {store_name} ({base_url})")
    print(f"Range:  {start_number} to {end_number}")
    print(f"Output: {save_folder}\n")

    downloaded = 0
    skipped = 0
    failed = 0
    consecutive_not_found = 0

    with requests.Session() as session:
        session.headers.update({"User-Agent": "Mozilla/5.0"})

        for i in range(start_number, end_number + 1):
            filename = f"{i}.jpg"
            image_url = base_url + filename
            save_path = os.path.join(save_folder, filename)

            # Skip existing files
            if os.path.exists(save_path):
                print(f"[SKIP] {filename} already exists")
                skipped += 1
                consecutive_not_found = 0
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
                        consecutive_not_found = 0
                    else:
                        print(f"[SKIP] {filename} is not an image")
                        skipped += 1
                        consecutive_not_found += 1

                elif response.status_code == 404:
                    print(f"[NOT FOUND] {filename}")
                    skipped += 1
                    consecutive_not_found += 1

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

            if consecutive_not_found >= MAX_CONSECUTIVE_NOT_FOUND:
                print(
                    f"\n[INFO] No images found for {MAX_CONSECUTIVE_NOT_FOUND} consecutive IDs. Stopping gracefully."
                )
                break

            # Random delay between requests
            if i < end_number and max_delay > 0:
                time.sleep(random.uniform(min_delay, max_delay))

    print("\n========== SUMMARY ==========")
    print(f"Downloaded: {downloaded}")
    print(f"Skipped:    {skipped}")
    print(f"Failed:     {failed}")
    print("=============================")


if __name__ == "__main__":
    cli_args = parse_args()
    download_images(
        store_name=cli_args.store_name,
        start_number=cli_args.start_number,
        end_number=cli_args.end_number,
        save_folder=cli_args.output,
        min_delay=cli_args.min_delay,
        max_delay=cli_args.max_delay,
    )
