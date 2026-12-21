import os
import re
import subprocess
import asyncio
import numpy as np
import imageio
from PIL import Image, ImageDraw, ImageFont
import edge_tts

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

# Get FFmpeg path
import imageio_ffmpeg
FFMPEG_EXE = imageio_ffmpeg.get_ffmpeg_exe()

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

    # Load fonts
    try:
        title_font = ImageFont.truetype(FONT_BOLD_PATH, 50)
        bold_font = ImageFont.truetype(FONT_BOLD_PATH, 32)
        reg_font = ImageFont.truetype(FONT_REG_PATH, 28)
        watermark_font = ImageFont.truetype(FONT_REG_PATH, 22)
    except IOError:
        # Fallback to default if load fails
        title_font = bold_font = reg_font = watermark_font = ImageFont.load_default()

    # Draw top accent bar
    draw.rectangle([0, 0, WIDTH, 10], fill=ACCENT_COLOR)

    # Draw Title
    draw.text((100, 80), title, font=title_font, fill=ACCENT_COLOR)
    
    # Draw accent line below title
    draw.rectangle([100, 150, 300, 154], fill=ACCENT_COLOR)

    # Draw Bullets
    y = 210
    bullet_margin_left = 100
    text_margin_left = 140
    for bullet in bullets:
        # Bullet point symbol
        draw.text((bullet_margin_left, y), "•", font=bold_font, fill=ACCENT_COLOR)
        # Bullet text with word wrapping
        lines = wrap_text(bullet, reg_font, 1000, draw)
        for line in lines:
            draw.text((text_margin_left, y + 3), line, font=reg_font, fill=TEXT_COLOR)
            y += 42
        y += 25 # Spacing between bullet points

    # Draw watermark / footer
    draw.text((100, 630), "getglobalyields.com", font=watermark_font, fill=MUTED_COLOR)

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

    # 1. Create slide image
    generate_slide_image(title, bullets, img_path)

    # 2. Create audio narration
    await create_audio(narration, audio_path)

    # 3. Get audio duration
    duration = get_audio_duration(audio_path)
    if duration <= 0:
        duration = 5.0 # fallback

    # Add extra padding (0.5s) to avoid cutoffs
    duration += 0.5

    # 4. Generate silent video with the slide image
    img = imageio.imread(img_path)
    num_frames = int(duration * FPS)
    
    writer = imageio.get_writer(silent_vid_path, format="FFMPEG", mode="I", fps=FPS)
    for _ in range(num_frames):
        writer.append_data(img)
    writer.close()

    # 5. Merge silent video and audio track using FFmpeg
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

async def generate_video(video_id, title_str, slides, output_filename):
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

    # Write concatenate list
    concat_list_path = f"{temp_prefix}_concat.txt"
    with open(concat_list_path, "w", encoding="utf-8") as f:
        for vid in slide_videos:
            # Escape single quotes and path syntax for ffmpeg concat
            normalized_path = os.path.abspath(vid).replace("\\", "/")
            f.write(f"file '{normalized_path}'\n")

    # Concatenate all slide videos
    final_output_path = os.path.join(VIDEOS_DIR, output_filename)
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

async def main():
    # Make sure directories exist
    os.makedirs(VIDEOS_DIR, exist_ok=True)
    os.makedirs(TEMP_DIR, exist_ok=True)

    videos_data = [
        {
            "id": "w8ben_guide",
            "filename": "w8ben_guide.mp4",
            "slides": [
                {
                    "title": "Reduce US Dividend Tax",
                    "bullets": [
                        "How the W-8BEN form saves you money",
                        "Crucial for non-US resident investors",
                        "Avoid overpaying tax on US stock dividends"
                    ],
                    "narration": "If you invest in US stocks or ETFs as a non-US resident, one form directly determines how much of your returns you keep: the W-8BEN. Let's look at how it works."
                },
                {
                    "title": "What is W-8BEN?",
                    "bullets": [
                        "Confirms you are not a US resident or citizen",
                        "Claims tax treaty benefits automatically",
                        "Avoids the standard 30% withholding tax"
                    ],
                    "narration": "The W-8BEN is an official IRS form used to confirm that you are a foreign investor. Without it, the IRS applies a flat thirty percent withholding tax on all dividends. Filing this form protects your returns."
                },
                {
                    "title": "Withholding Tax Rates",
                    "bullets": [
                        "Most tax treaty countries: reduced to 15%",
                        "Israeli resident investors: reduced to 25%",
                        "Savings compound significantly over the long term"
                    ],
                    "narration": "Once filed correctly, your broker will automatically apply the correct tax rate. For most treaty countries, the withholding rate drops from thirty percent to fifteen percent. For Israeli investors, it is reduced to twenty-five percent."
                },
                {
                    "title": "Filing & Validity",
                    "bullets": [
                        "Do NOT send the form to the IRS",
                        "Submit it directly to your brokerage platform",
                        "Valid for 3 full calendar years after signing"
                    ],
                    "narration": "Do not mail the W-8BEN to the IRS. You submit it directly to your brokerage platform. Note that it is valid for three calendar years. You must renew it before it expires to maintain your lower tax rate."
                },
                {
                    "title": "Action Plan",
                    "bullets": [
                        "Check your broker tax status settings today",
                        "Update details if your home address changes",
                        "Read the step-by-step guide on getglobalyields.com"
                    ],
                    "narration": "Check your brokerage account settings today to make sure your W-8BEN is active and up to date. To read our step-by-step walkthrough, visit getglobalyields.com."
                }
            ]
        },
        {
            "id": "bitcoin_etf_vs_direct",
            "filename": "bitcoin_etf_vs_direct.mp4",
            "slides": [
                {
                    "title": "Bitcoin ETF vs Direct Crypto",
                    "bullets": [
                        "Two main paths to Bitcoin price exposure",
                        "Key differences in custody, access, and tax rules",
                        "Helping you decide the best fit for your portfolio"
                    ],
                    "narration": "An investor wanting price exposure to Bitcoin has two main paths: buying a spot ETF like IBIT, or owning cryptocurrency directly through an exchange. Let's compare their key differences."
                },
                {
                    "title": "The Custody Difference",
                    "bullets": [
                        "Direct: You hold the keys (or trust an exchange)",
                        "ETF: Custody is handled by professional managers",
                        "Self-reliance vs zero technical complexity"
                    ],
                    "narration": "Direct ownership gives you direct control of your private keys but adds technical complexity. A spot Bitcoin ETF shifts custody entirely to professional custodians, removing the individual security burden."
                },
                {
                    "title": "Account Access",
                    "bullets": [
                        "Direct: Requires a separate crypto exchange account",
                        "ETF: Held in your standard US brokerage account",
                        "Hold Bitcoin next to your standard stock portfolio"
                    ],
                    "narration": "With an ETF, you can hold Bitcoin next to your stocks and ETFs in a single brokerage account. Direct ownership requires opening and managing a separate account with a cryptocurrency exchange."
                },
                {
                    "title": "Tax Treatment",
                    "bullets": [
                        "Direct: Unsettled tax rules for foreign residents",
                        "ETF: Follows clear US security tax framework",
                        "Capital gains are generally 0% tax for non-US residents"
                    ],
                    "narration": "For international investors, the tax treatment of direct crypto capital gains can be complex and unsettled. A Bitcoin ETF is treated as a standard US security, meaning capital gains are generally tax-free."
                },
                {
                    "title": "Which Option is Best?",
                    "bullets": [
                        "Choose Direct for pure ownership and independence",
                        "Choose ETF for simplicity, safety, and tax ease",
                        "Compare detailed guides on getglobalyields.com"
                    ],
                    "narration": "If you prioritize self-reliance and direct asset ownership, choose direct crypto. If you prefer simplicity, tax ease, and integration, choose the ETF. Learn more at getglobalyields.com."
                }
            ]
        },
        {
            "id": "best_brokers_2026",
            "filename": "best_brokers_2026.mp4",
            "slides": [
                {
                    "title": "Best Global Brokers 2026",
                    "bullets": [
                        "Top platforms for international stock investors",
                        "Comparing trading costs, currency fees, and safety",
                        "How to avoid hidden markups on global trades"
                    ],
                    "narration": "Choosing the right brokerage is one of the most important decisions an international investor can make. Let's look at the best options available in twenty twenty-six."
                },
                {
                    "title": "Interactive Brokers (IBKR)",
                    "bullets": [
                        "Our top pick overall for international investors",
                        "Lowest trading commissions and margin rates",
                        "Industry-leading currency conversion (FX) rates"
                    ],
                    "narration": "Interactive Brokers remains the top overall choice for global investors. They offer access to over one hundred and fifty markets, the lowest trading fees, and near-spot currency conversion rates."
                },
                {
                    "title": "Saxo Bank & XTB",
                    "bullets": [
                        "Saxo Bank: Premium service but higher fees",
                        "XTB: Excellent choice for European residents",
                        "0% commission on stocks up to €100,000 per month"
                    ],
                    "narration": "Saxo Bank offers a premium, secure service but comes with higher fees. XTB is a strong alternative for European residents, offering zero commission on stocks up to one hundred thousand euros per month."
                },
                {
                    "title": "Hidden Fees to Avoid",
                    "bullets": [
                        "Watch out for 1% to 2% FX markups on conversion",
                        "Inactivity or custody fees on small accounts",
                        "Poor W-8BEN handling resulting in 30% tax rate"
                    ],
                    "narration": "Watch out for hidden costs. Many brokers offer zero-commission trading but charge a high markup on currency conversion. Ensure your broker supports W-8BEN filing to avoid excess withholding tax."
                },
                {
                    "title": "Find Your Perfect Fit",
                    "bullets": [
                        "No single broker fits every type of investor",
                        "Use our free interactive Broker Finder tool",
                        "Compare conflict-free reviews on getglobalyields.com"
                    ],
                    "narration": "The best broker depends on your country, currency, and strategy. Use our free Broker Finder tool to compare plans. Visit getglobalyields.com for our detailed, conflict-free reviews."
                }
            ]
        }
    ]

    for video_data in videos_data:
        await generate_video(
            video_data["id"],
            video_data["id"].replace("_", " ").title(),
            video_data["slides"],
            video_data["filename"]
        )

    # Clean up temp folder files
    print("Cleaning up temp files...")
    for file in os.listdir(TEMP_DIR):
        file_path = os.path.join(TEMP_DIR, file)
        try:
            if os.path.isfile(file_path):
                os.unlink(file_path)
        except Exception as e:
            print(f"Error deleting temp file {file_path}: {e}")
    try:
        os.rmdir(TEMP_DIR)
    except Exception as e:
        print(f"Error removing temp dir: {e}")
    print("Done! All videos generated successfully.")

if __name__ == "__main__":
    asyncio.run(main())
