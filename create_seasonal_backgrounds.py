"""
Create seasonal background images with themed colors and text
"""

from PIL import Image, ImageDraw, ImageFont
from pathlib import Path

# Define seasonal themes
SEASONAL_THEMES = {
    "01-jan": {"color": (240, 248, 255), "gradient": (176, 224, 230), "season": "Winter", "emoji": "❄️"},
    "02-feb": {"color": (255, 192, 203), "gradient": (255, 182, 193), "season": "Valentine's", "emoji": "💝"},
    "03-mar": {"color": (144, 238, 144), "gradient": (152, 251, 152), "season": "Spring", "emoji": "🌱"},
    "04-apr": {"color": (255, 239, 213), "gradient": (255, 228, 181), "season": "Spring Bloom", "emoji": "🌸"},
    "05-may": {"color": (255, 250, 205), "gradient": (255, 255, 224), "season": "Late Spring", "emoji": "🌼"},
    "06-jun": {"color": (255, 255, 224), "gradient": (255, 250, 205), "season": "Early Summer", "emoji": "☀️"},
    "07-jul": {"color": (255, 228, 181), "gradient": (255, 218, 185), "season": "Summer", "emoji": "🏖️"},
    "08-aug": {"color": (255, 165, 0), "gradient": (255, 140, 0), "season": "High Summer", "emoji": "🌞"},
    "09-sep": {"color": (255, 218, 185), "gradient": (255, 228, 196), "season": "Early Fall", "emoji": "🍂"},
    "10-oct": {"color": (255, 140, 0), "gradient": (255, 99, 71), "season": "Halloween", "emoji": "🎃"},
    "11-nov": {"color": (210, 180, 140), "gradient": (222, 184, 135), "season": "Thanksgiving", "emoji": "🦃"},
    "12-dec": {"color": (176, 224, 230), "gradient": (173, 216, 230), "season": "Winter Holidays", "emoji": "🎄"},
}

def create_gradient_background(width, height, color1, color2):
    """Create a vertical gradient background"""
    base = Image.new('RGB', (width, height), color1)
    top = Image.new('RGB', (width, height), color2)
    mask = Image.new('L', (width, height))
    mask_data = []
    for y in range(height):
        mask_data.extend([int(255 * (y / height))] * width)
    mask.putdata(mask_data)
    base.paste(top, (0, 0), mask)
    return base

def add_subtle_pattern(img):
    """Add a subtle geometric pattern overlay"""
    draw = ImageDraw.Draw(img, 'RGBA')
    width, height = img.size

    # Draw subtle diagonal lines
    for x in range(0, width, 100):
        for y in range(0, height, 100):
            # Draw subtle circles
            draw.ellipse(
                [x, y, x + 50, y + 50],
                outline=(255, 255, 255, 30),
                width=2
            )

    return img

def create_seasonal_background(month_key, theme, output_path, width=1920, height=1080):
    """Create a seasonal background image"""
    # Create gradient background
    img = create_gradient_background(
        width,
        height,
        theme["color"],
        theme["gradient"]
    )

    # Add subtle pattern
    img = add_subtle_pattern(img)

    # Add overlay for text readability
    overlay = Image.new('RGBA', img.size, (255, 255, 255, 200))
    img = Image.alpha_composite(img.convert('RGBA'), overlay)
    img = img.convert('RGB')

    # Add text
    draw = ImageDraw.Draw(img)

    # Try to use a nice font, fallback to default
    try:
        title_font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 120)
        subtitle_font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 60)
    except:
        try:
            title_font = ImageFont.truetype("/Library/Fonts/Arial.ttf", 120)
            subtitle_font = ImageFont.truetype("/Library/Fonts/Arial.ttf", 60)
        except:
            title_font = ImageFont.load_default()
            subtitle_font = ImageFont.load_default()

    # Add seasonal text
    season_text = f"{theme['emoji']} {theme['season']}"
    month_text = month_key.split('-')[1].upper()

    # Calculate text positions (centered)
    try:
        bbox1 = draw.textbbox((0, 0), season_text, font=title_font)
        text_width1 = bbox1[2] - bbox1[0]
        text_height1 = bbox1[3] - bbox1[1]

        bbox2 = draw.textbbox((0, 0), "System Engineering Workflow", font=subtitle_font)
        text_width2 = bbox2[2] - bbox2[0]
        text_height2 = bbox2[3] - bbox2[1]
    except:
        text_width1, text_height1 = 400, 120
        text_width2, text_height2 = 600, 60

    x1 = (width - text_width1) // 2
    y1 = (height - text_height1) // 2 - 50

    x2 = (width - text_width2) // 2
    y2 = y1 + text_height1 + 40

    # Draw text with shadow
    shadow_offset = 3
    draw.text((x1 + shadow_offset, y1 + shadow_offset), season_text, fill=(0, 0, 0, 50), font=title_font)
    draw.text((x1, y1), season_text, fill=(50, 50, 50), font=title_font)

    draw.text((x2 + shadow_offset, y2 + shadow_offset), "System Engineering Workflow", fill=(0, 0, 0, 50), font=subtitle_font)
    draw.text((x2, y2), "System Engineering Workflow", fill=(80, 80, 80), font=subtitle_font)

    # Save the image
    img.save(output_path, quality=85, optimize=True)
    print(f"✓ Created: {output_path}")

def main():
    """Generate all seasonal backgrounds"""
    output_dir = Path("./background")
    output_dir.mkdir(parents=True, exist_ok=True)

    print("Creating seasonal background images...")
    print("=" * 60)

    for month_key, theme in SEASONAL_THEMES.items():
        output_path = output_dir / f"{month_key}.jpg"
        create_seasonal_background(month_key, theme, output_path)

    print("=" * 60)
    print(f"✅ Created {len(SEASONAL_THEMES)} seasonal backgrounds!")
    print(f"📁 Location: {output_dir.resolve()}")
    print("\nBackgrounds will automatically rotate based on the current month (EST).")

if __name__ == "__main__":
    main()
