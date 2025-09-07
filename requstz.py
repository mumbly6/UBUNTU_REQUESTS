
import requests
import os
from urllib.parse import urlparse
import hashlib

SAVE_DIR = "Fetched_Images"
MAX_FILE_SIZE = 10 * 1024 * 1024  #

def sanitize_filename(filename: str) -> str:
    """Remove unsafe characters from filenames."""
    return "".join(c for c in filename if c.isalnum() or c in (".", "_", "-")).strip()

def fetch_image(url):
    """Fetch and save an image from a given URL with safety checks."""
    try:
        os.makedirs(SAVE_DIR, exist_ok=True)

        headers = {"User-Agent": "UbuntuImageFetcher/1.0 (Respectful Bot)"}
        response = requests.get(url, timeout=10, headers=headers, stream=True)
        response.raise_for_status()

        # --- HTTP Header Safety Checks ---
        content_type = response.headers.get("Content-Type", "")
        if not content_type.startswith("image/"):
            print(f"✗ Skipped (not an image): {url} (Content-Type: {content_type})")
            return

        content_length = response.headers.get("Content-Length")
        if content_length and int(content_length) > MAX_FILE_SIZE:
            print(f"✗ Skipped (file too large): {url} ({int(content_length)/1024:.1f} KB)")
            return

        # --- Filename Handling ---
        parsed_url = urlparse(url)
        filename = os.path.basename(parsed_url.path)
        if not filename:
            filename = f"image_{hashlib.md5(url.encode()).hexdigest()[:10]}.jpg"

        filename = sanitize_filename(filename)
        filepath = os.path.join(SAVE_DIR, filename)

        # --- Duplicate Prevention (filename) ---
        if os.path.exists(filepath):
            print(f"⚠ Skipped (already exists): {filename}")
            return

        # --- Download & Duplicate Prevention (hash content) ---
        content = response.content
        file_hash = hashlib.md5(content).hexdigest()
        for existing_file in os.listdir(SAVE_DIR):
            with open(os.path.join(SAVE_DIR, existing_file), "rb") as f:
                if hashlib.md5(f.read()).hexdigest() == file_hash:
                    print(f"⚠ Skipped (duplicate image of {existing_file}): {url}")
                    return

        # --- Save File ---
        with open(filepath, "wb") as f:
            f.write(content)

        print(f"✓ Successfully fetched: {filename}")
        print(f"✓ Image saved to {filepath}")

    except requests.exceptions.RequestException as e:
        print(f"✗ Connection error for {url}: {e}")
    except Exception as e:
        print(f"✗ Unexpected error for {url}: {e}")


def main():
    print("Welcome to the Ubuntu Image Fetcher")
    print("A tool for mindfully collecting images from the web\n")

    urls = input("Please enter image URL(s), separated by commas or spaces:\n").replace(",", " ").split()

    for url in urls:
        fetch_image(url)

    print("\nConnection strengthened. Community enriched.")


if __name__ == "__main__":
    main()
