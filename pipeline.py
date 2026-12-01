#!/usr/bin/env python3
"""Daily Instagram automation pipeline - download then upload for @iimdiaries and @phootage_iitm."""

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
CONFIG = HERE / "config.json"


def run_download():
    """Run the download step."""
    print("=" * 60)
    print("STEP 1: Downloading Instagram content")
    print("=" * 60)
    import subprocess
    result = subprocess.run(
        [sys.executable, str(HERE / "download_instagram.py")],
        capture_output=True, text=True,
    )
    print(result.stdout)
    if result.stderr:
        print("STDERR:", result.stderr)
    if result.returncode != 0:
        print(f"Download failed with code {result.returncode}")
        return False
    print("Download step completed successfully")
    return True


def run_upload(dry_run=False, verify=False, trial=False, limit=5, account="account_1"):
    """Run the upload step."""
    print("=" * 60)
    print("STEP 2: Uploading to Instagram")
    print("=" * 60)
    cmd = [
        sys.executable, str(HERE / "upload_instagram.py"),
        "--account", account,
        "--limit", str(limit),
    ]
    if dry_run:
        cmd.append("--dry-run")
    if verify:
        cmd.append("--verify")
    if trial:
        cmd.append("--trial")
    result = subprocess.run(cmd, capture_output=True, text=True)
    print(result.stdout)
    if result.stderr:
        print("STDERR:", result.stderr)
    if result.returncode != 0:
        print(f"Upload failed with code {result.returncode}")
        return False
    print("Upload step completed successfully")
    return True


def main():
    # Load config to get settings
    with open(CONFIG, "r", encoding="utf-8-sig") as f:
        cfg = json.load(f)

    account = cfg.get("upload_account", "account_1")
    limit = cfg.get("daily_shorts", 5)
    target = cfg.get("target_account", "phootage_iitm")

    print(f"Instagram Automation Pipeline for @{target}")
    print(f"Upload account: {account}, Limit: {limit} shorts")
    print()

    # Step 1: Download
    download_ok = run_download()
    if not download_ok:
        print("\nAborting pipeline due to download failure.")
        sys.exit(1)

    # Step 2: Upload (ask user for mode)
    print("\nChoose upload mode:")
    print("  [1] Normal upload (full batch)")
    print("  [2] Trial mode (one reel only)")
    print("  [3] Dry run (validate only)")
    print("  [4] Verify login only")
    choice = input("Enter choice (1-4): ").strip()

    trial_mode = choice == "2"
    dry_run_mode = choice == "3"
    verify_mode = choice == "4"

    upload_ok = run_upload(
        dry_run=dry_run_mode,
        verify=verify_mode,
        trial=trial_mode,
        limit=limit,
        account=account,
    )
    if not upload_ok:
        print("\nPipeline completed with upload errors.")
        sys.exit(1)

    print("\n" + "=" * 60)
    print("PIPELINE COMPLETE - Daily Instagram automation finished")
    print("=" * 60)


if __name__ == "__main__":
    main()