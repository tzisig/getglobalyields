"""
Improved single-page video generator - same narration/slide pipeline as
generate_all_videos.py, but nicer visuals (gradient background, soft accent
glow, site logo), a real dynamic caption synced to speech (timed from
edge-tts's own WordBoundary events, not estimated), and a 9:16 vertical
canvas sized for Reels/Shorts/TikTok instead of 16:9.

Usage: python generate_video_improved.py <category> <slug>
Looks up src/content/<category>/<slug>.md, writes to
videos/<category>/<article-name>[<category>][<slug>].mp4
"""
import os
import re
import sys
import asyncio
import subprocess
import imageio
import imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import edge_tts

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from generate_all_videos import (
    get_audio_duration, wrap_text, clean_markdown, clean_text_for_speech, split_into_bullets,
    ROOT_DIR, VIDEOS_DIR, TEMP_DIR, FONT_BOLD_PATH, FONT_REG_PATH,
    FPS, BG_COLOR, ACCENT_COLOR, TEXT_COLOR, MUTED_COLOR,
)

# 9:16 אנכי - Reels/Shorts/TikTok, לא 16:9 - זה מה שבאמת נצפה בטלפון.
# 1088 (לא 1080) כי imageio/ffmpeg דורשים רוחב שמתחלק ב-16 - אחרת הוא
# משנה גודל בעצמו והקואורדינטות של הכתוביות כבר לא תואמות לקנבס בפועל.
WIDTH, HEIGHT = 1088, 1920

MAX_NARRATION_WORDS = 140  # כ-55-60 שניות דיבור בקצב טבעי - סרטון של דקה, לא חמש

FFMPEG_EXE = imageio_ffmpeg.get_ffmpeg_exe()
LOGO_PATH = os.path.join(ROOT_DIR, "public", "logo.webp")
LOGO_WIDTH = 260
MARGIN_X = 70


def build_one_minute_summary(file_path):
    """שקופית תקציר אחת בלבד - כותרת + תיאור מה-frontmatter ופתיחת הכתבה,
    עד תקרת מילים - במקום חמש שקופיות שמסכמות את כל המאמר (כמה דקות)."""
    with open(file_path, "r", encoding="utf-8") as f:
        content = f.read()

    frontmatter_match = re.match(r"^---\s*\n(.*?)\n---\s*\n", content, re.DOTALL)
    metadata = {}
    if frontmatter_match:
        for line in frontmatter_match.group(1).split("\n"):
            line = line.strip()
            if not line or line.startswith("#") or ":" not in line:
                continue
            k, v = line.split(":", 1)
            metadata[k.strip()] = v.strip().strip('"').strip("'")

    title = metadata.get("title", "Untitled")
    description = clean_markdown(metadata.get("description", ""))
    slug = metadata.get("slug", os.path.splitext(os.path.basename(file_path))[0])

    body = content[frontmatter_match.end():] if frontmatter_match else content
    intro_block = re.split(r"\n##\s+", body)[0].strip()
    intro_block = re.sub(r"\n---\s*", "", intro_block)
    intro_paragraphs = [p.strip() for p in intro_block.split("\n\n") if p.strip()]
    intro_text = clean_markdown(" ".join(intro_paragraphs))

    narration_parts = [description] if description else []
    if intro_text:
        sentences = re.split(r"(?<=[.!?])\s+", intro_text)
        for s in sentences:
            candidate = " ".join(narration_parts + [s])
            if len(candidate.split()) > MAX_NARRATION_WORDS:
                break
            narration_parts.append(s)

    narration = clean_text_for_speech(" ".join(narration_parts))
    narration += " Full details at GetGlobalYields.com."

    bullets = split_into_bullets(description, max_bullets=2) or [title]

    return {
        "title": title,
        "slug": slug,
        "slides": [{"title": title, "bullets": bullets, "narration": narration}],
    }


def gradient_background():
    top = BG_COLOR[:3]
    bottom = (20, 47, 77)  # slightly lighter navy
    img = Image.new("RGB", (WIDTH, HEIGHT))
    for y in range(HEIGHT):
        t = y / HEIGHT
        row = tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3))
        ImageDraw.Draw(img).line([(0, y), (WIDTH, y)], fill=row)
    return img.convert("RGBA")


def add_accent_glow(img):
    glow = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    r = 420
    cx, cy = WIDTH - 100, HEIGHT - 320
    gd.ellipse([cx - r, cy - r, cx + r, cy + r], fill=ACCENT_COLOR[:3] + (40,))
    glow = glow.filter(ImageFilter.GaussianBlur(90))
    return Image.alpha_composite(img, glow)


def generate_slide_image(title, category, output_path):
    img = gradient_background()
    img = add_accent_glow(img)
    draw = ImageDraw.Draw(img)

    try:
        title_font = ImageFont.truetype(FONT_BOLD_PATH, 54)
        watermark_font = ImageFont.truetype(FONT_REG_PATH, 26)
    except IOError:
        title_font = watermark_font = ImageFont.load_default()

    draw.rectangle([0, 0, WIDTH, 12], fill=ACCENT_COLOR)

    # פריסה מלמעלה למטה: לוגו ממורכז למעלה, אחריו הכותרת על כל הרוחב -
    # נערמים זה מתחת לזה, לא זה לצד זה כמו שהיה בפריסה האופקית הקודמת.
    logo_bottom = 60
    if os.path.exists(LOGO_PATH):
        logo = Image.open(LOGO_PATH).convert("RGBA")
        ratio = LOGO_WIDTH / logo.width
        logo_h = int(logo.height * ratio)
        logo = logo.resize((LOGO_WIDTH, logo_h))
        img.paste(logo, ((WIDTH - LOGO_WIDTH) // 2, 70), logo)
        draw = ImageDraw.Draw(img)
        logo_bottom = 70 + logo_h

    title_lines = wrap_text(title, title_font, WIDTH - 2 * MARGIN_X, draw)
    y_title = logo_bottom + 80
    for t_line in title_lines:
        bbox = draw.textbbox((0, 0), t_line, font=title_font)
        x = (WIDTH - (bbox[2] - bbox[0])) // 2
        draw.text((x, y_title), t_line, font=title_font, fill=ACCENT_COLOR)
        y_title += 68

    bar_w = 220
    draw.rounded_rectangle(
        [(WIDTH - bar_w) // 2, y_title + 16, (WIDTH + bar_w) // 2, y_title + 22],
        radius=3, fill=ACCENT_COLOR,
    )

    # אזור האמצע נשאר ריק בכוונה - שם build_caption_filter מצייר את
    # הכתובית המתחלפת, מסונכרנת בדיוק למה שהקריין אומר באותו רגע.

    wm_bbox = draw.textbbox((0, 0), "getglobalyields.com", font=watermark_font)
    wm_x = (WIDTH - (wm_bbox[2] - wm_bbox[0])) // 2
    draw.text((wm_x, HEIGHT - 100), "getglobalyields.com", font=watermark_font, fill=MUTED_COLOR)

    img.convert("RGB").save(output_path, "PNG")


async def create_audio_with_captions(text, audio_path):
    """Generates speech and returns word-level cues [(word, start_s, end_s), ...]."""
    communicate = edge_tts.Communicate(text, "en-US-AndrewNeural", boundary="WordBoundary")
    cues = []
    with open(audio_path, "wb") as f:
        async for chunk in communicate.stream():
            if chunk["type"] == "audio":
                f.write(chunk["data"])
            elif chunk["type"] == "WordBoundary":
                start = chunk["offset"] / 10_000_000
                end = (chunk["offset"] + chunk["duration"]) / 10_000_000
                cues.append((chunk["text"], start, end))
    return cues


# clean_text_for_speech מפרק ראשי תיבות לאותיות בודדות (US -> U S) כדי
# שה-TTS יבטא אותן נכון - טוב לדיבור, מכוער בכתוביות. הופכים בחזרה לתצוגה.
ACRONYM_REJOIN = {
    "U S": "US", "E T F": "ETF", "E T Fs": "ETFs",
    "I B K R": "IBKR", "W 8 B E N": "W-8BEN",
}


def fix_caption_display_text(text):
    for spaced, joined in ACRONYM_REJOIN.items():
        text = text.replace(spaced, joined)
    return text


def group_caption_lines(cues, max_words=5, min_words=3):
    """מקבץ מילים לפי גבולות משפט/פסוקית טבעיים (פסיק/נקודה), לא לפי חלון
    קבוע - כך הטקסט על המסך מתחלף לפי נושא, לא נגזר שרירותית כל N מילים."""
    lines = []
    current = []
    for word, start, end in cues:
        current.append((word, start, end))
        ends_clause = bool(re.search(r"[,.!?;:]$", word))
        if len(current) >= max_words or (ends_clause and len(current) >= min_words):
            text = fix_caption_display_text(" ".join(w for w, _, _ in current))
            lines.append((text, current[0][1], current[-1][2]))
            current = []
    if current:
        text = fix_caption_display_text(" ".join(w for w, _, _ in current))
        lines.append((text, current[0][1], current[-1][2]))
    return lines


def escape_drawtext(text):
    return text.replace("\\", "\\\\").replace(":", "\\:").replace("'", "’")


# כל שורה עולה מלמטה למעלה ונעלמת כשהיא מגיעה לתחתית הכותרת - תנועה
# רציפה על המסך, במקום עמוד סטטי שמתחלף. בלי קופסת רקע - הגרדיאנט הכהה
# מספיק לקריאות של טקסט לבן, קופסה שחורה מוצקה נראית מוזר עליו.
SCROLL_Y_BOTTOM = 1650
SCROLL_Y_TOP = 560
SCROLL_DURATION = 5.0


def build_caption_filter(caption_lines):
    font_path = FONT_BOLD_PATH.replace(chr(92), '/').replace(':', '\\:')
    rise = SCROLL_Y_BOTTOM - SCROLL_Y_TOP
    parts = []
    for text, start, _end in caption_lines:
        safe = escape_drawtext(fix_caption_display_text(text))
        finish = start + SCROLL_DURATION
        y_expr = f"{SCROLL_Y_BOTTOM}-(t-{start:.2f})/{SCROLL_DURATION}*{rise}"
        parts.append(
            f"drawtext=fontfile='{font_path}':text='{safe}':"
            f"fontsize=44:fontcolor=white:bordercolor=black@0.8:borderw=4:"
            f"x=(w-text_w)/2:y='{y_expr}':"
            f"enable='between(t,{start:.2f},{finish:.2f})'"
        )
    return ",".join(parts) if parts else None


async def process_slide(slide_idx, title, narration, category, temp_prefix):
    img_path = f"{temp_prefix}_slide_{slide_idx}.png"
    audio_path = f"{temp_prefix}_audio_{slide_idx}.mp3"
    silent_vid_path = f"{temp_prefix}_silent_{slide_idx}.mp4"
    output_vid_path = f"{temp_prefix}_final_{slide_idx}.mp4"

    generate_slide_image(title, category, img_path)
    cues = await create_audio_with_captions(narration, audio_path)
    caption_lines = group_caption_lines(cues)

    duration = get_audio_duration(audio_path)
    if duration <= 0:
        duration = 5.0
    duration += 0.5

    img = imageio.imread(img_path)
    num_frames = int(duration * FPS)
    writer = imageio.get_writer(silent_vid_path, format="FFMPEG", mode="I", fps=FPS)
    for _ in range(num_frames):
        writer.append_data(img)
    writer.close()

    caption_filter = build_caption_filter(caption_lines)
    cmd = [FFMPEG_EXE, "-y", "-i", silent_vid_path, "-i", audio_path]
    if caption_filter:
        cmd += ["-vf", caption_filter]
    cmd += ["-c:v", "libx264", "-c:a", "aac", "-shortest", output_vid_path]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        print(f"FFMPEG FAILED for slide {slide_idx}:\n{result.stderr[-3000:]}")

    return output_vid_path


async def generate_video(video_id, category, slides, output_dir, output_filename):
    os.makedirs(TEMP_DIR, exist_ok=True)
    os.makedirs(output_dir, exist_ok=True)
    temp_prefix = os.path.join(TEMP_DIR, video_id)

    slide_videos = []
    for idx, slide in enumerate(slides):
        print(f"  Slide {idx + 1}/{len(slides)}: {slide['title']}")
        slide_vid = await process_slide(
            idx, slide["title"], slide["narration"], category, temp_prefix
        )
        slide_videos.append(slide_vid)

    concat_list_path = f"{temp_prefix}_concat.txt"
    with open(concat_list_path, "w", encoding="utf-8") as f:
        for vid in slide_videos:
            f.write(f"file '{os.path.abspath(vid).replace(chr(92), '/')}'\n")

    final_output_path = os.path.join(output_dir, output_filename)
    cmd = [FFMPEG_EXE, "-y", "-f", "concat", "-safe", "0", "-i", concat_list_path,
           "-c", "copy", final_output_path]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        print(f"CONCAT FAILED:\n{result.stderr[-3000:]}")
    print(f"Done: {final_output_path}")

    for file in os.listdir(TEMP_DIR):
        if file.startswith(video_id):
            try:
                os.unlink(os.path.join(TEMP_DIR, file))
            except Exception:
                pass


async def main():
    category, slug = sys.argv[1], sys.argv[2]
    content_dir = os.path.join(ROOT_DIR, "src", "content", category)
    md_file = next((f for f in os.listdir(content_dir)
                     if f.endswith(".md") and slug in f), None)
    if not md_file:
        print(f"No source file found for slug '{slug}' in {content_dir}")
        return

    file_path = os.path.join(content_dir, md_file)
    parsed = build_one_minute_summary(file_path)
    article_name = os.path.splitext(md_file)[0]
    dest_filename = f"{article_name}[{category}][{parsed['slug']}].mp4"
    dest_dir = os.path.join(VIDEOS_DIR, category)

    print(f"Generating improved video for [{category}] {article_name}")
    await generate_video(
        video_id=f"{category}_{article_name}_v2",
        category=category,
        slides=parsed["slides"],
        output_dir=dest_dir,
        output_filename=dest_filename,
    )


if __name__ == "__main__":
    asyncio.run(main())
