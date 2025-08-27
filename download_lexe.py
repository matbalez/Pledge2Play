#!/usr/bin/env python3
"""
Script to download and set up the Lexe sidecar binary.
This is a standalone utility script for development purposes.
"""

import os
import zipfile
import urllib.request
from pathlib import Path
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def download_lexe_sidecar():
    """Download and extract the Lexe sidecar binary"""
    
    # Create bin directory
    bin_dir = Path("./bin")
    bin_dir.mkdir(exist_ok=True)
    
    sidecar_path = bin_dir / "lexe-sidecar"
    
    if sidecar_path.exists():
        logger.info(f"Lexe sidecar binary already exists at {sidecar_path}")
        return str(sidecar_path)
    
    # Download the zip file
    zip_url = "https://github.com/lexe-app/lexe-sidecar-sdk/releases/download/lexe-sidecar-v0.2.0/lexe-sidecar-linux-x86_64.zip"
    zip_path = bin_dir / "lexe-sidecar.zip"
    
    logger.info(f"Downloading Lexe sidecar from {zip_url}")
    try:
        urllib.request.urlretrieve(zip_url, zip_path)
        logger.info(f"Downloaded to {zip_path}")
    except Exception as e:
        logger.error(f"Failed to download Lexe sidecar: {e}")
        raise
    
    # Extract the binary
    try:
        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            zip_ref.extractall(bin_dir)
        logger.info(f"Extracted to {bin_dir}")
    except Exception as e:
        logger.error(f"Failed to extract Lexe sidecar: {e}")
        raise
    
    # Make it executable
    try:
        sidecar_path.chmod(0o755)
        logger.info(f"Made {sidecar_path} executable")
    except Exception as e:
        logger.error(f"Failed to make sidecar executable: {e}")
        raise
    
    # Clean up zip file
    try:
        zip_path.unlink()
        logger.info("Cleaned up zip file")
    except Exception as e:
        logger.warning(f"Failed to clean up zip file: {e}")
    
    logger.info(f"Lexe sidecar ready at {sidecar_path}")
    return str(sidecar_path)

if __name__ == "__main__":
    download_lexe_sidecar()
