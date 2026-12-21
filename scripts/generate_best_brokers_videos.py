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
BEST_BROKERS_VIDEOS_DIR = os.path.join(VIDEOS_DIR, "best-brokers")
TEMP_DIR = os.path.join(BEST_BROKERS_VIDEOS_DIR, "temp")

FONT_BOLD_PATH = os.path.join(ROOT_DIR, "scripts", "fonts", "Outfit-Bold.ttf")
FONT_REG_PATH = os.path.join(ROOT_DIR, "scripts", "fonts", "Outfit-Regular.ttf")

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

    concat_list_path = f"{temp_prefix}_concat.txt"
    with open(concat_list_path, "w", encoding="utf-8") as f:
        for vid in slide_videos:
            normalized_path = os.path.abspath(vid).replace("\\", "/")
            f.write(f"file '{normalized_path}'\n")

    final_output_path = os.path.join(BEST_BROKERS_VIDEOS_DIR, output_filename)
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
    os.makedirs(BEST_BROKERS_VIDEOS_DIR, exist_ok=True)
    os.makedirs(TEMP_DIR, exist_ok=True)

    videos_data = [
        {
            "id": "best-brokers-european-investors",
            "filename": "best-brokers-european-investors.mp4",
            "slides": [
                {
                    "title": "Best Brokers for European Investors",
                    "bullets": [
                        "Top brokerages for European residents",
                        "Key regulatory issues (MiFID II and UCITS)",
                        "Optimizing trading costs and withholding taxes"
                    ],
                    "narration": "Are you a European resident investing in global markets? Choosing the right broker requires navigating local tax rules and European regulations. Let's look at the best platforms available."
                },
                {
                    "title": "Interactive Brokers (IBKR)",
                    "bullets": [
                        "Unbeatable access to global stock markets",
                        "Extremely low currency conversion markup",
                        "Excellent handling of international tax treaties"
                    ],
                    "narration": "Interactive Brokers is the top choice for European investors. They offer direct access to global stock exchanges, the lowest trading fees, and near-spot currency conversion rates."
                },
                {
                    "title": "XTB & Trade Republic",
                    "bullets": [
                        "XTB: 0% commission on stocks up to €100k/mo",
                        "Trade Republic: Easy mobile-first investing",
                        "Strong local European regulation and safety"
                    ],
                    "narration": "For simpler investing, XTB offers commission-free trading for monthly volumes under one hundred thousand euros. Trade Republic is another popular mobile alternative for long-term saving plans."
                },
                {
                    "title": "The UCITS Restriction",
                    "bullets": [
                        "EU laws prevent buying standard US ETFs",
                        "Must buy European UCITS equivalents instead",
                        "Top brokers support both US stocks and UCITS funds"
                    ],
                    "narration": "European residents generally cannot buy standard US-domiciled ETFs like VOO due to UCITS regulations. However, you can buy UCITS equivalents, and our top brokers fully support these funds."
                },
                {
                    "title": "Optimize Your Strategy",
                    "bullets": [
                        "Pick IBKR for lowest overall costs and active trading",
                        "Use XTB or local options for tax reporting ease",
                        "Read the full European guide on getglobalyields.com"
                    ],
                    "narration": "Optimize your investing by choosing a broker that fits your account size and tax reporting requirements. Visit getglobalyields.com for our complete, in-depth European guide."
                }
            ]
        },
        {
            "id": "best-brokers-fractional-shares-international-investors",
            "filename": "best-brokers-fractional-shares-international-investors.mp4",
            "slides": [
                {
                    "title": "Fractional Shares Guide",
                    "bullets": [
                        "Invest in high-priced stocks with small sums",
                        "How fractional shares help build diversified portfolios",
                        "Top platforms offering fractional investing"
                    ],
                    "narration": "You don't need hundreds of dollars to buy a single share of your favorite companies. Fractional shares let you invest with whatever budget you have. Let's see which brokers offer this feature."
                },
                {
                    "title": "Why Fractional Shares Matter",
                    "bullets": [
                        "Allows perfect dollar-cost averaging",
                        "Diversify across multiple stocks with under $100",
                        "Automatically reinvest dividends in fractions"
                    ],
                    "narration": "Fractional shares are essential for smaller portfolios. They allow you to dollar-cost average precisely into expensive stocks and diversify your capital across many assets."
                },
                {
                    "title": "Interactive Brokers & eToro",
                    "bullets": [
                        "IBKR: Best-in-class fractional shares system",
                        "eToro: Low barrier to entry for beginners",
                        "Supports popular NASDAQ and S&P 500 stocks"
                    ],
                    "narration": "Interactive Brokers supports fractional trading on most major US stocks and ETFs. eToro also makes fractional investing very accessible with zero commissions for beginners."
                },
                {
                    "title": "Dividends & Corporate Actions",
                    "bullets": [
                        "Receive fractional dividend payouts automatically",
                        "No voting rights on fractional portions of shares",
                        "Cannot transfer fractional shares to other brokers"
                    ],
                    "narration": "When you own a fraction of a share, you still receive your proportional share of dividends. Note that you generally cannot transfer fractional shares between brokers; they must be sold first."
                },
                {
                    "title": "Start Small, Build Big",
                    "bullets": [
                        "Use fractional shares to build your wealth slowly",
                        "Reinvest every dividend payout automatically",
                        "Compare the top platforms on getglobalyields.com"
                    ],
                    "narration": "Using fractional shares is a proven way to start investing early and compound your returns. Visit getglobalyields.com to find the best broker for your budget."
                }
            ]
        },
        {
            "id": "best-brokers-gulf-gcc-investors",
            "filename": "best-brokers-gulf-gcc-investors.mp4",
            "slides": [
                {
                    "title": "Gulf & GCC Broker Guide",
                    "bullets": [
                        "Top brokerages for GCC residents and expats",
                        "Navigating local funding and tax treaties",
                        "Avoiding expensive local bank broker fees"
                    ],
                    "narration": "Investing in global markets from the Gulf region is highly popular. However, using local banks can be extremely expensive. Let's look at the best international options for GCC residents."
                },
                {
                    "title": "Interactive Brokers & Saxo Bank",
                    "bullets": [
                        "IBKR: Best value for international stock access",
                        "Saxo Bank: Premium, trusted platform in UAE",
                        "Safe, highly regulated options for expat portfolios"
                    ],
                    "narration": "Interactive Brokers is the most cost-effective platform for GCC investors. Saxo Bank is also widely used and trusted in the UAE and Gulf region, offering premium service at a higher price point."
                },
                {
                    "title": "Funding Your Account",
                    "bullets": [
                        "Avoid high local wire fees by using Wise",
                        "Multi-currency accounts help bypass double conversion",
                        "Transfer AED, SAR, or USD efficiently"
                    ],
                    "narration": "To keep costs low, avoid direct international wire transfers from local banks. Instead, use services like Wise or multi-currency accounts to transfer and convert currencies efficiently."
                },
                {
                    "title": "Tax Considerations in GCC",
                    "bullets": [
                        "No local capital gains tax in most GCC countries",
                        "US dividends are subject to standard withholding tax",
                        "Ensure your broker supports filing W-8BEN"
                    ],
                    "narration": "While the GCC does not tax your capital gains, the US still withholds tax on US dividends. Always submit a W-8BEN form through your broker to ensure the correct treaty rate is applied."
                },
                {
                    "title": "Take Action Today",
                    "bullets": [
                        "Stop paying high commissions to local bank brokers",
                        "Open a global account with IBKR or Saxo Bank",
                        "Read the full GCC guide on getglobalyields.com"
                    ],
                    "narration": "Take control of your portfolio and stop losing returns to high fees. Visit getglobalyields.com for our complete guide on global investing from the Gulf."
                }
            ]
        },
        {
            "id": "best-brokers-international-investors-2026",
            "filename": "best-brokers-international-investors-2026.mp4",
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
        },
        {
            "id": "best-options-brokers-international-traders-2026",
            "filename": "best-options-brokers-international-traders-2026.mp4",
            "slides": [
                {
                    "title": "Best Options Brokers 2026",
                    "bullets": [
                        "Top platforms for international options trading",
                        "Comparing commissions, margin rules, and tools",
                        "Choosing between Interactive Brokers and Tastytrade"
                    ],
                    "narration": "Trading options internationally requires a broker with robust execution and low fees. Let's compare the best platforms for non-US options traders in twenty twenty-six."
                },
                {
                    "title": "Commissions & Fees Matter",
                    "bullets": [
                        "High per-contract fees eat options profits quickly",
                        "Exercise and assignment costs can be high",
                        "Always select a broker with transparent pricing"
                    ],
                    "narration": "Because options traders enter and exit positions frequently, contract commissions can add up fast. Finding a broker with low fees is essential for maintaining a profitable strategy."
                },
                {
                    "title": "Interactive Brokers vs Tastytrade",
                    "bullets": [
                        "IBKR: Best for multi-asset global traders",
                        "Tastytrade: Unbeatable interface for active options",
                        "Both offer excellent pricing and liquidity"
                    ],
                    "narration": "Interactive Brokers is the best choice if you trade global equities alongside options. Tastytrade is highly recommended for dedicated, active options traders, offering a specialized interface and capped commissions."
                },
                {
                    "title": "Margin & Assignment Rules",
                    "bullets": [
                        "Understand portfolio margin requirements",
                        "Check exercise and assignment fees",
                        "Top brokers offer zero assignment fee options"
                    ],
                    "narration": "Ensure you understand how your broker calculates margin requirements. Both Interactive Brokers and Tastytrade offer competitive margin rates and do not charge extra fees for options assignments."
                },
                {
                    "title": "Start Options Trading Safely",
                    "bullets": [
                        "Select the platform that fits your trading frequency",
                        "Verify and submit your tax status forms",
                        "Read detailed reviews on getglobalyields.com"
                    ],
                    "narration": "Choosing a reliable options broker is critical for your risk management. Visit getglobalyields.com to read our full comparison and choose your broker."
                }
            ]
        },
        {
            "id": "best-robo-advisors-international-investors",
            "filename": "best-robo-advisors-international-investors.mp4",
            "slides": [
                {
                    "title": "Best Robo Advisors Guide",
                    "bullets": [
                        "Automated investing for international residents",
                        "Comparing global robo advisors and DIY platforms",
                        "Pros and cons of automated portfolio management"
                    ],
                    "narration": "Robo advisors offer a simple, hands-off way to grow your wealth. But are they suitable for international investors? Let's look at the best platforms and alternatives."
                },
                {
                    "title": "What Do Robo Advisors Do?",
                    "bullets": [
                        "Build automated portfolios using low-cost ETFs",
                        "Rebalance your assets automatically over time",
                        "No stock-picking or active management required"
                    ],
                    "narration": "Robo advisors automatically allocate your funds into a diversified mix of ETFs based on your risk tolerance. They manage the rebalancing so you don't have to monitor the markets."
                },
                {
                    "title": "US vs International Platforms",
                    "bullets": [
                        "Many US robo advisors do not accept foreign clients",
                        "Top global platforms: Sarwa, StashAway, Endowus",
                        "Choose platforms regulated in your jurisdiction"
                    ],
                    "narration": "While popular US platforms are restricted, international investors have excellent regional alternatives. Platforms like Sarwa in the Middle East or StashAway in Asia are highly regulated and secure."
                },
                {
                    "title": "The Cost of Convenience",
                    "bullets": [
                        "Robo advisors charge an annual management fee",
                        "Fees typically range from 0.25% to 0.85%",
                        "Bigger accounts may save money by building a DIY portfolio"
                    ],
                    "narration": "Robo advisors charge management fees on top of the underlying ETF costs. As your portfolio grows, these fees can add up. For larger accounts, building a simple two-ETF portfolio yourself is often much cheaper."
                },
                {
                    "title": "Robo Advisor vs DIY?",
                    "bullets": [
                        "Pick a robo advisor for simple, automated saving",
                        "Choose DIY via IBKR to minimize fees",
                        "Compare all options on getglobalyields.com"
                    ],
                    "narration": "Robo advisors are excellent for beginners, but advanced investors can save thousands by managing their own portfolios. Visit getglobalyields.com to compare all investment paths."
                }
            ]
        },
        {
            "id": "best-zero-commission-brokers-international-investors",
            "filename": "best-zero-commission-brokers-international-investors.mp4",
            "slides": [
                {
                    "title": "Zero Commission Brokers",
                    "bullets": [
                        "The truth behind commission-free trading",
                        "How free brokers make money from your trades",
                        "Comparing zero-commission platforms in 2026"
                    ],
                    "narration": "Many brokerages advertise zero-commission trading to attract retail clients. But is trading there truly free? Let's look at the hidden costs you need to be aware of."
                },
                {
                    "title": "How Free Brokers Make Money",
                    "bullets": [
                        "Charging high markups on currency conversion",
                        "Making money on bid-ask spreads",
                        "Payment for order flow and lending stock"
                    ],
                    "narration": "Free brokers must make money somehow. They often charge high markups on currency exchange or make money on the bid-ask spread, meaning you pay more for the asset than you think."
                },
                {
                    "title": "eToro & XTB Comparison",
                    "bullets": [
                        "eToro: Free US stock trading, but 0.5% FX fee",
                        "XTB: 0% commission on shares for Europeans",
                        "Compare the final cost of trading in your currency"
                    ],
                    "narration": "Platforms like eToro and XTB offer zero-commission trading on US stocks. However, eToro charges a zero point five percent fee on currency conversion, which can eat into your returns over time."
                },
                {
                    "title": "Hidden Conversion Costs",
                    "bullets": [
                        "A 0.5% currency markup is equivalent to a high fee",
                        "Active trading increases double-conversion costs",
                        "Use multi-currency brokers to avoid these fees"
                    ],
                    "narration": "A half percent currency conversion markup might seem small, but it applies when you buy and when you sell. For active traders, this is often much more expensive than a flat transaction commission."
                },
                {
                    "title": "Trade Smart & Save",
                    "bullets": [
                        "Do not choose a broker based only on zero commissions",
                        "Compare the total cost of ownership including FX",
                        "Read our conflict-free reviews on getglobalyields.com"
                    ],
                    "narration": "Always calculate the total cost of trading before opening an account. Visit getglobalyields.com for our detailed, conflict-free analysis of zero-commission brokers."
                }
            ]
        },
        {
            "id": "etoro-review-2026",
            "filename": "etoro-review-2026.mp4",
            "slides": [
                {
                    "title": "eToro Review 2026",
                    "bullets": [
                        "Is eToro the right broker for your portfolio?",
                        "Pros and cons of zero-commission social trading",
                        "Understanding eToro's fee structure and safety"
                    ],
                    "narration": "eToro is one of the largest retail trading platforms in the world. But is it suitable for serious, long-term international investors? Let's analyze it in detail."
                },
                {
                    "title": "Zero Commission Stocks",
                    "bullets": [
                        "Buy US stocks with zero transaction commissions",
                        "Fractional shares supported with low minimums",
                        "User-friendly web and mobile trading apps"
                    ],
                    "narration": "eToro's primary appeal is its user-friendly interface and commission-free stock trading. They also offer fractional shares, making it easy to start with small amounts of money."
                },
                {
                    "title": "CopyTrading & Social Features",
                    "bullets": [
                        "Copy the trades of popular investors automatically",
                        "Discuss market trends with a global community",
                        "Good educational materials for beginners"
                    ],
                    "narration": "eToro is famous for its CopyTrading feature, which lets you mirror the portfolios of other users. While interesting, long-term investors should focus on building their own diversified index portfolios."
                },
                {
                    "title": "The Hidden Cost: FX Markup",
                    "bullets": [
                        "eToro accounts are denominated in USD only",
                        "Deposits in other currencies incur up to 0.5% markup",
                        "Withdrawal fees and inactivity charges apply"
                    ],
                    "narration": "The biggest drawback of eToro is the currency exchange fee. All accounts are USD-denominated, meaning depositing local currencies like Euros or Shekels will trigger conversion fees up to zero point five percent."
                },
                {
                    "title": "Final Verdict",
                    "bullets": [
                        "Excellent platform for beginners and social trading",
                        "Avoid for large portfolios due to FX markup fees",
                        "Read the full eToro review on getglobalyields.com"
                    ],
                    "narration": "eToro is a solid, regulated platform for beginners. However, serious investors will save money in the long run by using a broker with better currency rates. Read our full review at getglobalyields.com."
                }
            ]
        },
        {
            "id": "firstrade-review-2026",
            "filename": "firstrade-review-2026.mp4",
            "slides": [
                {
                    "title": "Firstrade Review 2026",
                    "bullets": [
                        "A US-based broker open to international clients",
                        "Zero commission stock and options trading",
                        "Understanding the key benefits and restrictions"
                    ],
                    "narration": "Firstrade is a long-standing US broker that allows non-US residents to open accounts. Let's look at the advantages and disadvantages of using them for global investing."
                },
                {
                    "title": "True Zero Commission Trading",
                    "bullets": [
                        "0% commissions on stocks, ETFs, and options",
                        "Access to the complete US stock market",
                        "No platform maintenance or inactivity fees"
                    ],
                    "narration": "Firstrade offers zero-commission trading on US equities and options. Unlike many platforms, they also charge zero commissions on options contracts, which is a significant saving for options traders."
                },
                {
                    "title": "Direct SIPC Protection",
                    "bullets": [
                        "US brokerage account subject to US regulations",
                        "SIPC coverage protects securities up to $500,000",
                        "High security and peace of mind for assets"
                    ],
                    "narration": "Because Firstrade is a registered US broker, your account is protected by the SIPC for up to five hundred thousand dollars in securities. This offers peace of mind for international investors."
                },
                {
                    "title": "Drawback: Outgoing Wire Fees",
                    "bullets": [
                        "No multi-currency account support (USD only)",
                        "Outgoing international wire fee is a steep $35",
                        "Funding can be slow and expensive from some countries"
                    ],
                    "narration": "The main downside is funding and withdrawals. Firstrade only accepts USD, and withdrawing money via international wire costs a flat thirty-five dollars, making it impractical for smaller, frequent transactions."
                },
                {
                    "title": "Verdict on Firstrade",
                    "bullets": [
                        "Best for buy-and-hold investors with larger capital",
                        "Great for commission-free options traders",
                        "Read the full Firstrade guide on getglobalyields.com"
                    ],
                    "narration": "Firstrade is excellent for long-term investors who do not withdraw frequently. Visit getglobalyields.com to read our complete review and step-by-step setup guide."
                }
            ]
        },
        {
            "id": "how-to-open-a-us-brokerage-account-as-a-non-resident-2026-guide",
            "filename": "how-to-open-a-us-brokerage-account-as-a-non-resident-2026-guide.mp4",
            "slides": [
                {
                    "title": "Open a US Brokerage Account",
                    "bullets": [
                        "Step-by-step guide for non-US residents",
                        "Access Nasdaq and NYSE stocks from anywhere",
                        "Simple guide to documents, tax, and funding"
                    ],
                    "narration": "You don't have to live in the US to invest in US stock markets. Many top US brokerages accept foreign clients. Let's see how you can set up your account today."
                },
                {
                    "title": "Required Documents",
                    "bullets": [
                        "A valid passport or national government ID",
                        "Proof of address (utility bill or bank statement)",
                        "Tax identification number from your home country"
                    ],
                    "narration": "Opening an account is entirely online. You will need to upload a copy of your passport, a recent utility bill or bank statement as proof of address, and your local tax identification number."
                },
                {
                    "title": "W-8BEN & US Taxes",
                    "bullets": [
                        "Must complete the W-8BEN form during setup",
                        "Declares you are a non-US resident for tax purposes",
                        "Protects you from excess US dividend tax withholding"
                    ],
                    "narration": "During the application, you must fill out the W-8BEN form. This critical form declares your foreign status, ensuring you pay the correct treaty rate on dividends and zero US capital gains tax."
                },
                {
                    "title": "Funding Your Account",
                    "bullets": [
                        "Use international bank wire transfers",
                        "Link a Wise account to bypass local bank fees",
                        "Deposit USD to avoid double conversion"
                    ],
                    "narration": "Once approved, you can fund your account. To save money, avoid expensive local bank transfers and use services like Wise to convert and deposit US dollars at low rates."
                },
                {
                    "title": "Start Investing Today",
                    "bullets": [
                        "Compare the top non-resident brokers",
                        "Follow our step-by-step opening walkthroughs",
                        "Read the full guide on getglobalyields.com"
                    ],
                    "narration": "Opening an account is easier than ever. Visit getglobalyields.com to find the best broker that accepts clients from your country and start investing."
                }
            ]
        },
        {
            "id": "ibkr-vs-schwab-vs-fidelity-international-investors",
            "filename": "ibkr-vs-schwab-vs-fidelity-international-investors.mp4",
            "slides": [
                {
                    "title": "IBKR vs Schwab vs Fidelity",
                    "bullets": [
                        "Comparing the three giants of US investing",
                        "Which broker is best for global clients?",
                        "Understanding account minimums and restrictions"
                    ],
                    "narration": "Interactive Brokers, Charles Schwab, and Fidelity are the three giants of the US brokerage industry. But which one is the best fit for an international investor? Let's compare them."
                },
                {
                    "title": "Interactive Brokers (IBKR)",
                    "bullets": [
                        "Unmatched access to over 150 global markets",
                        "Lowest minimum deposit (start with $0)",
                        "Best-in-class multi-currency accounts"
                    ],
                    "narration": "Interactive Brokers is the most accessible and versatile platform. They accept clients from almost every country, have no minimum deposits, and let you hold and convert multiple currencies at near-spot rates."
                },
                {
                    "title": "Charles Schwab",
                    "bullets": [
                        "Excellent customer service and reliability",
                        "Requires a $25,000 minimum deposit for non-residents",
                        "Great for holding large, long-term portfolios"
                    ],
                    "narration": "Charles Schwab is a premium broker with world-class support. However, they enforce a twenty-five thousand dollar minimum deposit for international accounts, making them better suited for larger portfolios."
                },
                {
                    "title": "Fidelity Investments",
                    "bullets": [
                        "Extremely limited availability for non-US residents",
                        "Typically requires a US address or tax status",
                        "Not recommended for international expat clients"
                    ],
                    "narration": "Fidelity is a fantastic broker for US residents but is generally closed to international clients. If you live outside the US, you will likely face immediate restrictions or be unable to open an account."
                },
                {
                    "title": "Choose the Right Broker",
                    "bullets": [
                        "Choose IBKR for global access and smaller accounts",
                        "Select Schwab for premium support and large USD assets",
                        "Read the detailed comparison on getglobalyields.com"
                    ],
                    "narration": "For most international investors, Interactive Brokers is the clear winner. If you have a larger portfolio, Schwab is a fantastic alternative. Read the full comparison at getglobalyields.com."
                }
            ]
        },
        {
            "id": "interactive-brokers-review-2026-the-best-broker-for-international-investors",
            "filename": "interactive-brokers-review-2026-the-best-broker-for-international-investors.mp4",
            "slides": [
                {
                    "title": "Interactive Brokers Review",
                    "bullets": [
                        "Deep-dive review of Interactive Brokers in 2026",
                        "Why it remains the top choice for global investors",
                        "Key pros and cons of the platform"
                    ],
                    "narration": "Interactive Brokers, or IBKR, is the gold standard for international investing. In this review, we'll explain why it is our top-rated platform and what you need to watch out for."
                },
                {
                    "title": "Global Market Access",
                    "bullets": [
                        "Trade stocks, ETFs, options, and bonds in 150+ markets",
                        "Buy assets in Europe, Asia, and the Americas",
                        "Access local stock exchanges from a single account"
                    ],
                    "narration": "IBKR's biggest strength is its global reach. You can trade assets in over one hundred and fifty markets across thirty-three countries, all from one unified account."
                },
                {
                    "title": "Industry-Leading FX Rates",
                    "bullets": [
                        "Convert currencies at real, spot market rates",
                        "FX markup is near zero (flat fee of only $2)",
                        "Hold and manage multiple currencies simultaneously"
                    ],
                    "narration": "Unlike other brokers that charge up to two percent on currency exchange, IBKR uses spot market rates with a tiny flat fee. This feature alone can save you thousands of dollars."
                },
                {
                    "title": "Complexity & Trading Apps",
                    "bullets": [
                        "The main Client Portal interface is clean and simple",
                        "Trader Workstation app is complex for beginners",
                        "Excellent mobile app (IBKR Mobile) for quick trades"
                    ],
                    "narration": "IBKR's interface has a reputation for being complex. While their advanced desktop software is designed for professionals, their web portal and mobile app are simple and easy for everyday investors."
                },
                {
                    "title": "Verdict: The Best Overall",
                    "bullets": [
                        "The lowest commissions and best FX rates",
                        "Highly regulated, safe, and publicly traded",
                        "Read our full setup guide on getglobalyields.com"
                    ],
                    "narration": "Interactive Brokers is the undisputed top choice for serious international investors. To learn how to set up your account and fund it, visit getglobalyields.com."
                }
            ]
        },
        {
            "id": "interactive-brokers-vs-ibkr-lite-for-non-us-investors",
            "filename": "interactive-brokers-vs-ibkr-lite-for-non-us-investors.mp4",
            "slides": [
                {
                    "title": "IBKR Pro vs IBKR Lite",
                    "bullets": [
                        "Comparing Interactive Brokers' two account plans",
                        "Which plan is best for non-US investors?",
                        "Uncovering the hidden differences in fees and rates"
                    ],
                    "narration": "Interactive Brokers offers two account structures: IBKR Pro and IBKR Lite. Let's analyze the differences to see which option is the best fit for your portfolio."
                },
                {
                    "title": "IBKR Pro Account",
                    "bullets": [
                        "Lowest trading commissions and interest rates",
                        "Access to advanced routing and platforms",
                        "Available to all international investors"
                    ],
                    "narration": "IBKR Pro is the standard plan. It charges a tiny commission per trade but gives you access to the best market execution speeds, lowest margin rates, and full global market access."
                },
                {
                    "title": "IBKR Lite Account",
                    "bullets": [
                        "0% commission on US-listed stocks and ETFs",
                        "No monthly maintenance or inactivity fees",
                        "Typically restricted to US residents"
                    ],
                    "narration": "IBKR Lite offers commission-free trading on US stocks. However, it is generally restricted to US residents. Most international clients are automatically placed on the Pro plan."
                },
                {
                    "title": "Hidden Costs in Lite Plan",
                    "bullets": [
                        "Lite uses slower order routing (market makers)",
                        "Slightly higher interest rates on margin loans",
                        "Pro usually saves money on large trades via better execution"
                    ],
                    "narration": "Even if you have access to Lite, it might not be the cheapest option. Lite uses payment for order flow, which can result in slightly worse execution prices compared to the Pro plan."
                },
                {
                    "title": "Verdict: Stick with Pro",
                    "bullets": [
                        "IBKR Pro is the best choice for international clients",
                        "Tiny commissions are easily offset by spot FX rates",
                        "Compare the fee structures on getglobalyields.com"
                    ],
                    "narration": "For almost all international investors, the Pro plan is the correct choice. The tiny commission is a small price to pay for superior execution. Read the full comparison at getglobalyields.com."
                }
            ]
        },
        {
            "id": "saxo-bank-review-2026",
            "filename": "saxo-bank-review-2026.mp4",
            "slides": [
                {
                    "title": "Saxo Bank Review 2026",
                    "bullets": [
                        "A premium Danish broker with global reach",
                        "Highly secure and trusted European regulation",
                        "Pros and cons of investing with Saxo Bank"
                    ],
                    "narration": "Saxo Bank is a prominent European investment bank offering premium brokerage services. In this video, we'll look at whether their safety justifies their higher fees."
                },
                {
                    "title": "Premium & Secure Platform",
                    "bullets": [
                        "Strong Danish bank regulation and security",
                        "Excellent, modern trading interfaces (SaxoTrader)",
                        "Access to a vast range of global assets"
                    ],
                    "narration": "Saxo Bank stands out for its security and professional-grade trading platforms. As a fully regulated Danish bank, it offers high levels of asset protection for international investors."
                },
                {
                    "title": "High Quality Research Tools",
                    "bullets": [
                        "Best-in-class market analysis and research",
                        "Superb tools for portfolio risk management",
                        "Excellent customer support in multiple languages"
                    ],
                    "narration": "Their platforms offer top-tier research, charting, and risk management tools. It is an excellent environment for investors who appreciate detailed data and premium support."
                },
                {
                    "title": "The Big Drawback: Fees",
                    "bullets": [
                        "Commissions are higher than discount brokers",
                        "Currency conversion fees are around 0.25%",
                        "Charges inactivity and custody fees on assets"
                    ],
                    "narration": "The main downside is the cost. Saxo Bank charges higher trading commissions, custody fees on your portfolio, and a zero point twenty-five percent markup on currency conversion."
                },
                {
                    "title": "Final Verdict",
                    "bullets": [
                        "Best for high-net-worth investors prioritizing safety",
                        "Too expensive for active or smaller accounts",
                        "Read the full Saxo Bank review on getglobalyields.com"
                    ],
                    "narration": "Saxo Bank is a fantastic, safe choice for large portfolios. However, smaller investors will find discount brokers much more cost-effective. Read our detailed review at getglobalyields.com."
                }
            ]
        },
        {
            "id": "tastytrade-review-2026",
            "filename": "tastytrade-review-2026.mp4",
            "slides": [
                {
                    "title": "Tastytrade Review 2026",
                    "bullets": [
                        "A US broker built specifically for options traders",
                        "Flat commissions capped per options leg",
                        "Pros and cons of Tastytrade for non-US clients"
                    ],
                    "narration": "Tastytrade is a popular choice for active derivatives traders. Let's see if their options-focused platform is the right fit for your investment strategy."
                },
                {
                    "title": "Built for Options Traders",
                    "bullets": [
                        "Interface optimized for analyzing options chains",
                        "Easy visualization of risk profiles and probability",
                        "Fast, reliable execution for complex strategies"
                    ],
                    "narration": "Tastytrade was designed from the ground up by options traders. The platform focuses on market volatility, probability of profit, and managing active options positions."
                },
                {
                    "title": "Capped Commissions",
                    "bullets": [
                        "Low contract opening fees (usually $1 per contract)",
                        "Zero commission to close options positions",
                        "Commissions are capped per leg (maximum savings)"
                    ],
                    "narration": "Tastytrade's commission model is highly competitive. They charge one dollar to open a contract and zero dollars to close it, with total commissions capped per leg to protect active traders."
                },
                {
                    "title": "Stock Trading Limitations",
                    "bullets": [
                        "Commissions on stocks are zero, but platform is USD-only",
                        "High wire withdrawal fees ($45 international)",
                        "Not ideal for holding simple global index funds"
                    ],
                    "narration": "While stock trading is commission-free, the platform is USD-only and charges forty-five dollars for international withdrawals. It is not designed for simple buy-and-hold index investing."
                },
                {
                    "title": "Final Verdict",
                    "bullets": [
                        "The absolute best platform for active options trading",
                        "Avoid if you only want to invest in simple stock ETFs",
                        "Read the full Tastytrade review on getglobalyields.com"
                    ],
                    "narration": "If options trading is your focus, Tastytrade is unbeatable. If you only want to buy stocks and hold, other brokers are more practical. Read our full review on getglobalyields.com."
                }
            ]
        },
        {
            "id": "xtb-review-2026",
            "filename": "xtb-review-2026.mp4",
            "slides": [
                {
                    "title": "XTB Review 2026",
                    "bullets": [
                        "A leading European broker with zero commissions",
                        "Strong local regulations and customer support",
                        "Understanding the fee structure and trading tools"
                    ],
                    "narration": "XTB has become highly popular among European investors. Let's look at their platform, features, and whether they are a good fit for your stock portfolio."
                },
                {
                    "title": "0% Commission on Real Stocks",
                    "bullets": [
                        "Buy real stocks and ETFs with zero commissions",
                        "Applies to monthly volumes up to €100,000",
                        "Simple and clean mobile trading app (xStation)"
                    ],
                    "narration": "XTB's main benefit is commission-free trading on real stocks and ETFs, up to a monthly volume of one hundred thousand euros. This makes it ideal for regular savers."
                },
                {
                    "title": "Strong European Regulation",
                    "bullets": [
                        "Regulated by top European authorities (FCA, KNF)",
                        "Local customer support in multiple languages",
                        "Safe custody of assets in Tier 1 European banks"
                    ],
                    "narration": "XTB is highly regulated across Europe, including by the Financial Conduct Authority in the UK. This provides high safety and local client protections for your investments."
                },
                {
                    "title": "The Catch: Currency exchange markup",
                    "bullets": [
                        "Charges 0.5% markup on currency conversion",
                        "Applies to every trade not in your base currency",
                        "CFD trading carries higher risks and fees"
                    ],
                    "narration": "The main catch is the currency exchange fee. XTB charges a zero point five percent markup on currency conversion, which applies whenever you trade stocks denominated in another currency, like US dollars."
                },
                {
                    "title": "Final Verdict",
                    "bullets": [
                        "Excellent, safe choice for European stock savers",
                        "Best for buying Euro-denominated assets",
                        "Read the full XTB review on getglobalyields.com"
                    ],
                    "narration": "XTB is a fantastic broker if you invest in Euro-denominated assets. For USD stocks, be mindful of the currency conversion fee. Read our full review at getglobalyields.com."
                }
            ]
        }
    ]

    for video_data in videos_data:
        await generate_video(
            video_data["id"],
            video_data["id"].replace("-", " ").title(),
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
    print("Done! All 16 best-brokers videos generated successfully.")

if __name__ == "__main__":
    asyncio.run(main())
