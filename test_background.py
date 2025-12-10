#!/usr/bin/env python3
"""Quick test to verify background setup"""

from pathlib import Path

background_dir = Path("./background")
fallback = background_dir / "fallback.jpg"

print("🎨 Background Setup Test")
print("=" * 50)
print(f"Background directory: {background_dir}")
print(f"Directory exists: {background_dir.exists()}")
print()

if fallback.exists():
    size_kb = fallback.stat().st_size / 1024
    print(f"✓ Fallback image found: {fallback.name}")
    print(f"  Size: {size_kb:.1f} KB")
    print()
    print("✅ Background system ready!")
    print()
    print("To add monthly backgrounds, add files like:")
    print("  - 01-jan.jpg")
    print("  - 10-oct.jpg (Halloween)")
    print("  - 12-dec.jpg (Holidays)")
else:
    print("❌ Fallback image not found")
    print("   Please add: background/fallback.jpg")

print()
print("Current files in background/:")
for item in sorted(background_dir.iterdir()):
    if item.name != '.gitkeep':
        size_kb = item.stat().st_size / 1024 if item.is_file() else 0
        icon = "📁" if item.is_dir() else "🖼️" if item.suffix in ['.jpg', '.png'] else "📄"
        print(f"  {icon} {item.name} ({size_kb:.1f} KB)" if item.is_file() else f"  {icon} {item.name}")
