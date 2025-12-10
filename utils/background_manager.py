"""Background image manager for Gradio interface"""

from pathlib import Path
from typing import Optional
import logging

try:
    from .datetime_utils import get_month_background_filename
except ImportError:
    from datetime_utils import get_month_background_filename


logger = logging.getLogger(__name__)


class BackgroundManager:
    """Manages monthly rotating background images for Gradio interface"""

    def __init__(self, background_dir: str = "./background"):
        """
        Initialize background manager

        Args:
            background_dir: Directory containing background images
        """
        self.background_dir = Path(background_dir)
        self.background_dir.mkdir(parents=True, exist_ok=True)
        self.fallback_name = "fallback.jpg"

    def get_current_background(self) -> Optional[Path]:
        """
        Get background image for current month

        Returns:
            Path to background image, or None if not found
        """
        # Try month-specific background
        month_filename = get_month_background_filename()
        month_path = self.background_dir / month_filename

        if month_path.exists():
            logger.info(f"Using month background: {month_path}")
            return month_path

        # Try fallback
        fallback_path = self.background_dir / self.fallback_name
        if fallback_path.exists():
            logger.info(f"Using fallback background: {fallback_path}")
            return fallback_path

        # No background found
        logger.warning(f"No background found. Searched for: {month_filename} and {self.fallback_name}")
        return None

    def get_background_url(self) -> Optional[str]:
        """
        Get background image URL/path for CSS

        Returns:
            Background image path as string, or None
        """
        bg_path = self.get_current_background()
        if bg_path:
            return str(bg_path)
        return None

    def list_available_backgrounds(self) -> list[Path]:
        """
        List all available background images

        Returns:
            List of background image paths
        """
        return sorted(self.background_dir.glob("*.jpg")) + \
               sorted(self.background_dir.glob("*.png"))

    def create_placeholder_backgrounds(self):
        """
        Create placeholder background files for testing
        (Creates empty marker files, user should replace with actual images)
        """
        # Create placeholder for each month
        months = [
            "01-jan.jpg", "02-feb.jpg", "03-mar.jpg", "04-apr.jpg",
            "05-may.jpg", "06-jun.jpg", "07-jul.jpg", "08-aug.jpg",
            "09-sep.jpg", "10-oct.jpg", "11-nov.jpg", "12-dec.jpg"
        ]

        for month_file in months:
            placeholder_path = self.background_dir / month_file
            if not placeholder_path.exists():
                placeholder_path.touch()
                logger.info(f"Created placeholder: {placeholder_path}")

        # Create fallback
        fallback_path = self.background_dir / self.fallback_name
        if not fallback_path.exists():
            fallback_path.touch()
            logger.info(f"Created fallback placeholder: {fallback_path}")


def get_background_for_gradio() -> Optional[str]:
    """
    Convenience function to get background for Gradio interface

    Returns:
        Background image path or None
    """
    manager = BackgroundManager()
    return manager.get_background_url()


if __name__ == '__main__':
    # Test background manager
    logging.basicConfig(level=logging.INFO)

    manager = BackgroundManager()
    print(f"Background directory: {manager.background_dir}")
    print(f"Current background: {manager.get_current_background()}")
    print(f"Available backgrounds: {manager.list_available_backgrounds()}")

    # Create placeholders for testing
    print("\nCreating placeholder backgrounds...")
    manager.create_placeholder_backgrounds()
    print(f"Available backgrounds: {manager.list_available_backgrounds()}")
