"""
Bulk runner for the improved video pipeline (generate_video_improved.py) -
round-robins across every category the same way generate_all_videos.py did,
but produces the correct 9:16 + logo + scrolling-caption style for every
page, and replaces any old-style video that isn't already in that format.

Run this in a plain terminal, not through an AI session - it's pure Python
(no LLM calls), fully unattended, can take hours for the full site and is
safe to stop and re-run any time (it always resumes from wherever it left off).

Usage: python generate_all_videos_v2.py
"""
import os
import sys
import asyncio
import subprocess
import imageio_ffmpeg

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from generate_video_improved import (
    build_one_minute_summary, generate_video, WIDTH, HEIGHT, VIDEOS_DIR, ROOT_DIR,
)

FFMPEG_EXE = imageio_ffmpeg.get_ffmpeg_exe()

# כל הקטגוריות באתר, כולל best-brokers - בלי סקריפט נפרד רק בשבילה יותר.
CATEGORIES = [
    'best-brokers', 'crypto', 'currency-banking', 'estate-planning',
    'index-funds', 'options-income', 'retirement-pension', 'strategies',
    'taxes', 'us-investing',
]


def needs_regeneration(dest_path):
    """True אם אין עדיין סרטון לדף הזה, או שהקיים לא בפורמט הנכון (9:16
    החדש) - כלומר עדיין בסגנון antigravity הישן (16:9, בלי לוגו)."""
    if not os.path.exists(dest_path):
        return True
    try:
        result = subprocess.run(
            [FFMPEG_EXE, "-i", dest_path], stderr=subprocess.PIPE, text=True, timeout=15
        )
        return f"{WIDTH}x{HEIGHT}" not in result.stderr
    except Exception:
        return True


async def process_one(category, file_path, md_file):
    parsed = build_one_minute_summary(file_path)
    article_name = os.path.splitext(md_file)[0]
    dest_filename = f"{article_name}[{category}][{parsed['slug']}].mp4"
    dest_dir = os.path.join(VIDEOS_DIR, category)
    dest_path = os.path.join(dest_dir, dest_filename)

    if not needs_regeneration(dest_path):
        print(f"Skipping (already 9:16): [{category}] {article_name}")
        return False

    print(f"Generating: [{category}] {article_name}")
    try:
        await generate_video(
            video_id=f"{category}_{article_name}_v2",
            category=category,
            slides=parsed["slides"],
            output_dir=dest_dir,
            output_filename=dest_filename,
        )
    except Exception as e:
        print(f"FAILED [{category}] {article_name}: {e}")
    return True


def prompt_for_categories():
    print("Categories available: " + ", ".join(CATEGORIES))
    raw = input("Which categories to process? (comma-separated, or blank for all): ").strip()
    if not raw:
        return CATEGORIES
    chosen = [c.strip() for c in raw.split(",") if c.strip()]
    invalid = [c for c in chosen if c not in CATEGORIES]
    if invalid:
        print(f"Unknown categories, ignoring: {', '.join(invalid)}")
    valid = [c for c in chosen if c in CATEGORIES]
    return valid or CATEGORIES


async def main():
    content_root = os.path.join(ROOT_DIR, "src", "content")
    selected_categories = prompt_for_categories()
    print(f"Processing: {', '.join(selected_categories)}\n")

    category_files = {}
    for cat in selected_categories:
        cat_path = os.path.join(content_root, cat)
        if not os.path.exists(cat_path):
            print(f"Warning: no content folder for category '{cat}', skipping it entirely.")
            continue
        category_files[cat] = sorted(f for f in os.listdir(cat_path) if f.endswith(".md"))

    max_files = max((len(files) for files in category_files.values()), default=0)
    print(f"{len(category_files)} categories loaded. Max pages in any one category: {max_files}.")

    processed = 0
    skipped = 0
    for round_num in range(max_files):
        print(f"\n--- Round {round_num + 1}/{max_files} ---")
        for cat, files in category_files.items():
            if round_num >= len(files):
                continue
            md_file = files[round_num]
            file_path = os.path.join(content_root, cat, md_file)
            did_work = await process_one(cat, file_path, md_file)
            if did_work:
                processed += 1
            else:
                skipped += 1

    print(f"\nDone. Generated/replaced {processed} videos, skipped {skipped} already correct.")


if __name__ == "__main__":
    asyncio.run(main())
