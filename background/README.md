# Background Images

This folder contains monthly rotating background images for the Gradio interface.

## Naming Convention

Background images should follow this naming pattern:
- `01-jan.jpg` - January
- `02-feb.jpg` - February
- `03-mar.jpg` - March
- `04-apr.jpg` - April
- `05-may.jpg` - May
- `06-jun.jpg` - June
- `07-jul.jpg` - July
- `08-aug.jpg` - August
- `09-sep.jpg` - September
- `10-oct.jpg` - October (e.g., Halloween theme)
- `11-nov.jpg` - November (e.g., Thanksgiving/Fall)
- `12-dec.jpg` - December (e.g., Holiday theme)

## Fallback

- `fallback.jpg` - Default background when month-specific image is not found

## File Formats

Supported formats:
- `.jpg` (recommended)
- `.png`

## Image Specifications

For best results:
- Resolution: 1920x1080 or higher
- Aspect ratio: 16:9
- File size: Under 2MB for faster loading
- Opacity: The Gradio interface adds a semi-transparent overlay, so images can be vibrant

## Automatic Rotation

The system automatically selects the appropriate background based on the current month (EST timezone). No manual switching required!

## Testing

To test the background system:

```bash
python3 -c "from utils.background_manager import BackgroundManager; m = BackgroundManager(); print(f'Current: {m.get_current_background()}')"
```

## Adding Images

1. Create or obtain your background image
2. Rename it according to the month (e.g., `10-oct.jpg` for October)
3. Place it in this folder
4. Restart the Gradio interface

The system will automatically pick it up on the next launch!
