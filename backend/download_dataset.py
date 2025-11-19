"""
Download and extract the DTD (Describable Textures Dataset)
"""
import os
import requests
import tarfile
from pathlib import Path

def download_dtd():
    """Download DTD dataset from official source"""

    dataset_dir = Path("dtd")

    if dataset_dir.exists():
        print("DTD dataset already exists. Skipping download.")
        return

    print("Downloading DTD dataset...")
    url = "https://www.robots.ox.ac.uk/~vgg/data/dtd/download/dtd-r1.0.1.tar.gz"

    # Download
    response = requests.get(url, stream=True)
    tar_path = "dtd.tar.gz"

    total_size = int(response.headers.get('content-length', 0))
    block_size = 8192
    downloaded = 0

    with open(tar_path, 'wb') as f:
        for chunk in response.iter_content(chunk_size=block_size):
            if chunk:
                f.write(chunk)
                downloaded += len(chunk)
                if total_size:
                    percent = int((downloaded / total_size) * 100)
                    print(f"\rDownloading: {percent}%", end='')

    print("\nExtracting dataset...")
    with tarfile.open(tar_path, 'r:gz') as tar:
        tar.extractall()

    # Clean up
    os.remove(tar_path)
    print("DTD dataset downloaded and extracted successfully!")

    # Count images
    if dataset_dir.exists():
        image_dirs = [d for d in dataset_dir.glob("images/*") if d.is_dir()]
        total_images = sum(len(list(d.glob("*.jpg"))) for d in image_dirs)
        print(f"Found {len(image_dirs)} categories with {total_images} total images")

if __name__ == "__main__":
    download_dtd()
