#!/usr/bin/env python3
"""Download Instagram content from target accounts."""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
RAW_DIR = HERE / "raw"
CONFIG = HERE / "config.json"


def load_config():
    """Load configuration from config.json."""
    import json
    with open(CONFIG, "r", encoding="utf-8-sig") as f:
        return json.load(f)


def main():
    cfg = load_config()
    print(f"Config loaded: {cfg.get('target_account', 'unknown')}")
    print(f"Daily limit: {cfg.get('max_items_per_download', 5)} items")
    print(f"Download mode: {cfg.get('download_mode', 'carousel_as_one')}")
    print("Download script skeleton - ready for implementation")
    return 0


if __name__ == "__main__":
    sys.exit(main())