import os
import re
import subprocess
import asyncio
import numpy as np
import imageio
from PIL import Image, ImageDraw, ImageFont
import edge_tts
import imageio_ffmpeg

# Constants
WIDTH, HEIGHT = 1280, 720
FPS = 30  # TikTok's Content Posting API rejects anything under 23fps (frame_rate_check_failed)
BG_COLOR = (10, 25, 47, 255)       # #0a192f
ACCENT_COLOR = (212, 185, 90, 255) # #D4B95A
TEXT_COLOR = (248, 249, 250, 255)  # #f8f9fa
MUTED_COLOR = (100, 116, 139, 255) # #64748b

# Paths
ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VIDEOS_DIR = os.path.join(ROOT_DIR, "videos")
TEMP_DIR = os.path.join(VIDEOS_DIR, "temp")

FONT_BOLD_PATH = os.path.join(ROOT_DIR, "scripts", "fonts", "Outfit-Bold.ttf")
FONT_REG_PATH = os.path.join(ROOT_DIR, "scripts", "fonts", "Outfit-Regular.ttf")

FFMPEG_EXE = imageio_ffmpeg.get_ffmpeg_exe()

CATEGORIES = [
    'crypto',
    'currency-banking',
    'estate-planning',
    'index-funds',
    'options-income',
    'retirement-pension',
    'strategies',
    'taxes',
    'us-investing'
]

def clean_markdown(text):
    # Remove bold/italic markup
    text = re.sub(r"\*\*([^*]+)\*\*", r"\1", text)
    text = re.sub(r"\*([^*]+)\*", r"\1", text)
    # Remove link markup [text](url) -> text
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
    # Remove inline code blocks
    text = re.sub(r"`([^`]+)`", r"\1", text)
    return text.strip()

def clean_text_for_speech(text):
    text = clean_markdown(text)
    # Replace common symbols or abbreviations that sound bad
    text = re.sub(r"\bUS\b", "U S", text)
    text = re.sub(r"\bETF\b", "E T F", text)
    text = re.sub(r"\bETFs\b", "E T Fs", text)
    text = re.sub(r"\bIBKR\b", "I B K R", text)
    text = re.sub(r"\bW-8BEN\b", "W 8 B E N", text)
    # Remove special chars but keep punctuation
    text = re.sub(r"[^\w\s.,;:!?'-]", "", text)
    return text.strip()

def split_into_bullets(text, max_bullets=3):
    text = clean_markdown(text)
    sentences = re.split(r"\.\s+", text)
    bullets = []
    for s in sentences:
        s = s.strip()
        if s:
            if not s.endswith("."):
                s += "."
            bullets.append(s)
    return bullets[:max_bullets]

def parse_markdown_to_slides(file_path):
    with open(file_path, "r", encoding="utf-8") as f:
        content = f.read()

    # Parse frontmatter
    frontmatter_match = re.match(r"^---\s*\n(.*?)\n---\s*\n", content, re.DOTALL)
    if not frontmatter_match:
        return None
    
    frontmatter_text = frontmatter_match.group(1)
    metadata = {}
    for line in frontmatter_text.split("\n"):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if ":" in line:
            k, v = line.split(":", 1)
            metadata[k.strip()] = v.strip().strip('"').strip("'")
    
    title = metadata.get("title", "Untitled")
    description = metadata.get("description", "")
    slug = metadata.get("slug", os.path.splitext(os.path.basename(file_path))[0])
    
    # Rest of the content
    body = content[frontmatter_match.end():]
    
    # Split into sections by H2
    sections = re.split(r"\n##\s+", body)
    
    # The first section is the intro (before any H2)
    intro_block = sections[0].strip()
    intro_block = re.sub(r"\n---\s*", "", intro_block)
    intro_paragraphs = [p.strip() for p in intro_block.split("\n\n") if p.strip()]
    intro_narration = " ".join(intro_paragraphs)
    intro_narration = clean_text_for_speech(intro_narration)
    
    slides = []
    
    # Slide 1: Intro
    slides.append({
        "title": title,
        "bullets": split_into_bullets(description, max_bullets=3),
        "narration": intro_narration
    })
    
    # Find specific sections
    content_sections = []
    checklist_section = None
    conclusion_section = None
    
    for sec in sections[1:]:
        lines = sec.strip().split("\n")
        sec_title = lines[0].strip()
        sec_body = "\n".join(lines[1:]).strip()
        
        # Check type of section
        lower_title = sec_title.lower()
        if "faq" in lower_title or "frequently asked questions" in lower_title or "related guides" in lower_title:
            continue
        
        if "working list" in lower_title or "into practice" in lower_title or "action plan" in lower_title:
            checklist_section = (sec_title, sec_body)
            continue
            
        if "practical upshot" in lower_title or "leaves you" in lower_title or "conclusion" in lower_title:
            conclusion_section = (sec_title, sec_body)
            continue
            
        content_sections.append((sec_title, sec_body))
        
    # Build content slides (Slide 2, 3, 4)
    # Take up to 3 content sections
    for i in range(min(3, len(content_sections))):
        sec_title, sec_body = content_sections[i]
        paragraphs = [p.strip() for p in sec_body.split("\n\n") if p.strip()]
        
        bullets = []
        narration_parts = []
        
        for p in paragraphs:
            cleaned_p = clean_markdown(p)
            sentences = re.split(r"\.\s+", cleaned_p)
            for s in sentences:
                s = s.strip()
                if s:
                    if not s.endswith("."):
                        s += "."
                    if len(s) > 10 and not s.startswith("---"):
                        bullets.append(s)
            narration_parts.append(cleaned_p)
            
        sec_narration = " ".join(narration_parts)
        sec_narration = clean_text_for_speech(sec_narration)
        
        slides.append({
            "title": sec_title,
            "bullets": bullets[:3],
            "narration": sec_narration
        })
        
    # Slide 5: Action Plan / Key Takeaways
    action_title = "Action Plan"
    action_bullets = []
    action_narration = ""
    
    if checklist_section:
        title_checklist, body_checklist = checklist_section
        items = re.findall(r"^\s*-\s*(?:\[\s*\]|\[x\])?\s*(.*)", body_checklist, re.MULTILINE)
        for it in items:
            cleaned_it = clean_markdown(it)
            if cleaned_it:
                action_bullets.append(cleaned_it)
                
    if not action_bullets:
        action_bullets = [
            "Review the detailed guide on getglobalyields.com.",
            "Compare the key options and rules.",
            "Apply these steps to your personal strategy."
        ]
        
    if conclusion_section:
        title_conclusion, body_conclusion = conclusion_section
        paragraphs = [p.strip() for p in body_conclusion.split("\n\n") if p.strip()]
        action_narration = " ".join(paragraphs)
        action_narration = clean_text_for_speech(action_narration)
    else:
        action_narration = "Make sure to check getglobalyields.com for full analysis and comparison."
        
    slides.append({
        "title": action_title,
        "bullets": action_bullets[:3],
        "narration": action_narration
    })
    
    return {
        "title": title,
        "slug": slug,
        "slides": slides
    }

def get_audio_duration(audio_path):
    """Run ffmpeg -i and extract audio duration from stderr."""
    result = subprocess.run(
        [FFMPEG_EXE, "-i", audio_path],
        stderr=subprocess.PIPE,
        stdout=subprocess.PIPE,
        text=True,
        encoding="utf-8"
    )
    match = re.search(r"Duration:\s*(\d+):(\d+):(\d+\.\d+)", result.stderr)
    if match:
        hours = int(match.group(1))
        minutes = int(match.group(2))
        seconds = float(match.group(3))
        return hours * 3600 + minutes * 60 + seconds
    return 0.0

def wrap_text(text, font, max_width, draw):
    """Wrap words to fit within max_width."""
    words = text.split(" ")
    lines = []
    current_line = []
    for word in words:
        current_line.append(word)
        line_text = " ".join(current_line)
        bbox = draw.textbbox((0, 0), line_text, font=font)
        w = bbox[2] - bbox[0]
        if w > max_width:
            current_line.pop()
            if current_line:
                lines.append(" ".join(current_line))
            current_line = [word]
    if current_line:
        lines.append(" ".join(current_line))
    return lines

def generate_slide_image(title, bullets, output_path):
    """Create a slide image using Pillow."""
    img = Image.new("RGBA", (WIDTH, HEIGHT), BG_COLOR)
    draw = ImageDraw.Draw(img)

    try:
        title_font = ImageFont.truetype(FONT_BOLD_PATH, 44)
        bold_font = ImageFont.truetype(FONT_BOLD_PATH, 30)
        reg_font = ImageFont.truetype(FONT_REG_PATH, 26)
        watermark_font = ImageFont.truetype(FONT_REG_PATH, 20)
    except IOError:
        title_font = bold_font = reg_font = watermark_font = ImageFont.load_default()

    # Draw top accent bar
    draw.rectangle([0, 0, WIDTH, 10], fill=ACCENT_COLOR)

    # Draw Title (handle potential wrapping for long titles)
    title_lines = wrap_text(title, title_font, 1080, draw)
    y_title = 60
    for t_line in title_lines:
        draw.text((100, y_title), t_line, font=title_font, fill=ACCENT_COLOR)
        y_title += 55
    
    # Draw accent line below title
    draw.rectangle([100, y_title + 10, 300, y_title + 14], fill=ACCENT_COLOR)

    # Draw Bullets
    y = y_title + 50
    bullet_margin_left = 100
    text_margin_left = 140
    for bullet in bullets:
        draw.text((bullet_margin_left, y), "•", font=bold_font, fill=ACCENT_COLOR)
        lines = wrap_text(bullet, reg_font, 1000, draw)
        for line in lines:
            draw.text((text_margin_left, y + 3), line, font=reg_font, fill=TEXT_COLOR)
            y += 38
        y += 20

    # Draw watermark
    draw.text((100, 640), "getglobalyields.com", font=watermark_font, fill=MUTED_COLOR)

    img.save(output_path, "PNG")

async def create_audio(text, output_path):
    """Generate speech file using edge-tts."""
    communicate = edge_tts.Communicate(text, "en-US-AndrewNeural")
    await communicate.save(output_path)

async def process_slide(slide_idx, title, bullets, narration, temp_prefix):
    """Generate image, audio, and combine them into a single slide video."""
    img_path = f"{temp_prefix}_slide_{slide_idx}.png"
    audio_path = f"{temp_prefix}_audio_{slide_idx}.mp3"
    silent_vid_path = f"{temp_prefix}_silent_{slide_idx}.mp4"
    output_vid_path = f"{temp_prefix}_final_{slide_idx}.mp4"

    generate_slide_image(title, bullets, img_path)
    await create_audio(narration, audio_path)

    duration = get_audio_duration(audio_path)
    if duration <= 0:
        duration = 5.0
    duration += 0.5 # Add padding to prevent early cutoff

    img = imageio.imread(img_path)
    num_frames = int(duration * FPS)
    
    writer = imageio.get_writer(silent_vid_path, format="FFMPEG", mode="I", fps=FPS)
    for _ in range(num_frames):
        writer.append_data(img)
    writer.close()

    cmd = [
        FFMPEG_EXE,
        "-y",
        "-i", silent_vid_path,
        "-i", audio_path,
        "-c:v", "copy",
        "-c:a", "aac",
        "-shortest",
        output_vid_path
    ]
    subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    return output_vid_path

async def generate_video(video_id, title_str, slides, output_dir, output_filename):
    print(f"Generating video: {output_filename}...")
    temp_prefix = os.path.join(TEMP_DIR, f"{video_id}")
    
    slide_videos = []
    for idx, slide in enumerate(slides):
        print(f"  Processing slide {idx+1}/{len(slides)}...")
        slide_vid = await process_slide(
            idx,
            slide["title"],
            slide["bullets"],
            slide["narration"],
            temp_prefix
        )
        slide_videos.append(slide_vid)

    concat_list_path = f"{temp_prefix}_concat.txt"
    with open(concat_list_path, "w", encoding="utf-8") as f:
        for vid in slide_videos:
            normalized_path = os.path.abspath(vid).replace("\\", "/")
            f.write(f"file '{normalized_path}'\n")

    final_output_path = os.path.join(output_dir, output_filename)
    cmd = [
        FFMPEG_EXE,
        "-y",
        "-f", "concat",
        "-safe", "0",
        "-i", concat_list_path,
        "-c", "copy",
        final_output_path
    ]
    subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print(f"Finished generating: {final_output_path}\n")

    # Clean up files for this video in temp
    for file in os.listdir(TEMP_DIR):
        if file.startswith(video_id):
            try:
                os.unlink(os.path.join(TEMP_DIR, file))
            except Exception:
                pass

async def main():
    os.makedirs(TEMP_DIR, exist_ok=True)

    # 1. Scan files per category
    content_root = os.path.join(ROOT_DIR, "src", "content")
    category_files = {}

    for cat in CATEGORIES:
        cat_path = os.path.join(content_root, cat)
        if not os.path.exists(cat_path):
            continue
        files = sorted([f for f in os.listdir(cat_path) if f.endswith(".md")])
        category_files[cat] = files

    # Find the maximum number of files in any category to bound our rounds
    max_files = max(len(files) for files in category_files.values()) if category_files else 0
    print(f"Loaded categories. Maximum files in any category: {max_files}")

    # 2. Process in alternating rounds
    for r in range(max_files):
        print(f"\n--- Starting Round {r+1} ---")
        for cat in CATEGORIES:
            files = category_files.get(cat, [])
            if r >= len(files):
                # No more files in this category
                continue

            filename = files[r]
            file_path = os.path.join(content_root, cat, filename)
            article_name = os.path.splitext(filename)[0]

            print(f"\nProcessing [{cat}] -> {filename}")

            # Parse article into slides
            try:
                parsed = parse_markdown_to_slides(file_path)
            except Exception as e:
                print(f"Error parsing {file_path}: {e}")
                continue

            if not parsed:
                print(f"Skipping {file_path} - failed to parse.")
                continue

            slug = parsed["slug"]
            
            # Destination filename: <article-name>[<category>][<slug>].mp4
            dest_filename = f"{article_name}[{cat}][{slug}].mp4"
            dest_dir = os.path.join(VIDEOS_DIR, cat)
            dest_path = os.path.join(dest_dir, dest_filename)

            if os.path.exists(dest_path):
                print(f"Video already exists, skipping: {dest_path}")
                continue

            # Generate video
            try:
                await generate_video(
                    video_id=f"{cat}_{article_name}",
                    title_str=parsed["title"],
                    slides=parsed["slides"],
                    output_dir=dest_dir,
                    output_filename=dest_filename
                )
            except Exception as e:
                print(f"Error generating video for {filename}: {e}")
                continue

    # Clean up temp folder directory itself
    try:
        os.rmdir(TEMP_DIR)
    except Exception:
        pass
    print("Done! All available rounds processed successfully.")

if __name__ == "__main__":
    asyncio.run(main())
