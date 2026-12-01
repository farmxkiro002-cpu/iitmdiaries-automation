# aname - Instagram Content Automation

Project for automated Instagram content downloading and uploading for @iimdiaries and @phootage_iitm

## Daily Automation Workflow

1. **Download** up to 5 items from target Instagram account (carousels count as one each)
2. **Parse** metadata (TITLE/DESCRIPTION/TAGS) for each video
3. **Upload** to Instagram with proper captions and thumbnails
4. **State tracking** prevents re-uploads across sessions

## Project Structure

```
aname/
├── config.json             - Instagram downloader/uploader settings
├── requirements.txt        - Python dependencies
├── download_instagram.py   - Download carousels and media from Instagram
├── upload_instagram.py     - Upload Shorts batch to Instagram
├── pipeline.py             - Orchestrate daily download-upload workflow
└── README.md              - This file
```

## Configuration (`config.json`)

Key settings:
- `target_account`: Instagram handle to download from (e.g., `phootage_iitm`)
- `max_items_per_download`: Max items to download daily (default: 5)
- `download_mode`: How to count carousels (`carousel_as_one`)
- `daily_shorts`: Target number of Shorts per day
- `frame_width`/`frame_height`: Video dimensions (1080x1920)
- `telegram_*`: Telegram notification settings
- `openrouter_*`: AI model settings (for captions)

## Requirements

```
instagrapi==3.0.19
yt-dlp>=2024.1.0
ffmpeg-python
```

## Usage

```bash
# Download up to 5 items from @phootage_iitm
python download_instagram.py

# Upload batch to Instagram account
python upload_instagram.py --account account_1 --limit 5

# Dry run (validate, no network)
python upload_instagram.py --account account_1 --dry-run

# Verify login only
python upload_instagram.py --account account_1 --verify

# Trial mode (one reel only)
python upload_instagram.py --account account_1 --trial
```

## Pipeline

Run the full daily automation:
```
python pipeline.py
```

Choose upload mode interactively (normal, trial, dry-run, or verify).

## State Management

- JSON state files track uploaded media per account/batch
- Prevents re-uploads across sessions
- Records failures for awareness with error messages