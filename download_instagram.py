#!/usr/bin/env python3
"""Download Instagram content from target accounts with carousel handling."""

import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
RAW_DIR = HERE / "raw"
CONFIG = HERE / "config.json"


def load_config():
    """Load configuration from config.json."""
    with open(CONFIG, "r", encoding="utf-8-sig") as f:
        return json.load(f)


def get_client_from_config(cfg):
    """Initialize instagrapi Client from config, trying cookies first then credentials."""
    try:
        from instagrapi import Client
    except ImportError as exc:
        raise RuntimeError("instagrapi is not installed") from exc

    client = Client()
    client.delay_range = [1, 3]

    # Try to login using session cookie from accounts dir
    accounts_dir = HERE / "accounts"
    if accounts_dir.is_dir():
        for acct_dir in accounts_dir.iterdir():
            if not acct_dir.is_dir():
                continue
            cookie_files = sorted(p for p in acct_dir.glob("*.txt") if p.is_file())
            if not cookie_files:
                continue
            cookie_path = cookie_files[0]
            try:
                data = json.loads(cookie_path.read_text(encoding="utf-8-sig"))
            except Exception:
                continue
            for cookie in data:
                if isinstance(cookie, dict) and cookie.get("name") == "sessionid":
                    value = str(cookie.get("value", ""))
                    if len(value) > 30:
                        try:
                            client.login_by_sessionid(value)
                            print(f"Logged in via cookie from {acct_dir.name}")
                            return client
                        except Exception:
                            continue

    # Fallback: ask for credentials
    username = cfg.get("instagram_username", "")
    password = input(f"Enter Instagram password for {username}: ")
    client.login(username, password)
    return client


def download_daily_batch(client, user_id, max_items=5, output_dir=RAW_DIR):
    """Download exactly max_items from the user, treating carousels as one item."""
    output_dir.mkdir(parents=True, exist_ok=True)
    print(f"Downloading up to {max_items} items for user ID {user_id} (carousel mode: each carousel counts as one)")

    downloaded_count = 0
    processed_ids = set()

    try:
        all_medias = client.user_medias(user_id, amount=50)
    except Exception as exc:
        print(f"Error fetching medias: {exc}")
        return []

    # Filter to exactly max_items, treating carousels as one item
    selected = []
    for media in all_medias:
        if downloaded_count >= max_items:
            break

        # Skip if this is a carousel we've already counted
        if hasattr(media, 'carousel_media'):
            is_carousel = True
            carousel_items = media.carousel_media.clips if media.carousel_media else []
            if any(item_id in processed_ids for item_id in carousel_items):
                continue
            # Count this carousel as one item
            selected.append(media)
            processed_ids.update(carousel_items)
            downloaded_count += 1
        else:
            # Single post - count as one
            if media.pk not in processed_ids:
                selected.append(media)
                processed_ids.add(media.pk)
                downloaded_count += 1

        time.sleep(2)

    # Download each selected item
    results = []
    for idx, media in enumerate(selected, 1):
        print(f"Processing item {idx}/{len(selected)}: {media.code}")
        try:
            video_path = client.video_download(media)
            if video_path:
                import shutil
                final_path = output_dir / f"item_{idx:03d}_{media.code}.mp4"
                if isinstance(video_path, Path):
                    shutil.move(str(video_path), str(final_path))
                else:
                    Path(video_path).rename(final_path)
                results.append(final_path)
            else:
                photo_path = client.photo_download(media)
                if photo_path:
                    final_path = output_dir / f"item_{idx:03d}_{media.code}.jpg"
                    if isinstance(photo_path, Path):
                        shutil.move(str(photo_path), str(final_path))
                    else:
                        Path(photo_path).rename(final_path)
                    results.append(final_path)
        except Exception as exc:
            print(f"  Error downloading {media.code}: {exc}")
        time.sleep(2)

    # Save list of downloaded files
    downloaded_list = [p.name for p in RAW_DIR.glob("*.mp4")] + [p.name for p in RAW_DIR.glob("*.jpg")]
    list_path = RAW_DIR / "downloaded_list.txt"
    list_path.write_text("\n".join(downloaded_list), encoding="utf-8")

    print(f"\nDownloaded {len(results)} media files to {RAW_DIR}")
    return results


def main():
    cfg = load_config()
    username = cfg.get("instagram_username", "iimdiaries")
    target = cfg.get("target_account", "phootage_iitm")
    max_items = cfg.get("max_items_per_download", 5)

    client = get_client_from_config(cfg)

    # Get user ID from username
    try:
        user_id = client.user_id_from_username(target)
        print(f"User ID for @{target}: {user_id}")
    except Exception as exc:
        print(f"Error getting user ID for @{target}: {exc}")
        sys.exit(1)

    # Download medias (carousel-aware, max_items per day)
    downloaded = download_daily_batch(client, user_id, max_items=max_items)

    print(f"\nDone. Downloaded {len(downloaded)} items.")


if __name__ == "__main__":
    main()