from pathlib import Path
from typing import Dict, Any, Optional, List
import json
import aiofiles
import logging
from datetime import datetime

logger = logging.getLogger(__name__)


class StorageManager:
    """Manages storage of requirements, diagrams, and analysis results"""

    def __init__(self, base_path: str = "./storage"):
        self.base_path = Path(base_path)
        self.requirements_path = self.base_path / "requirements"
        self.diagrams_path = self.base_path / "diagrams"
        self.analysis_path = self.base_path / "analysis"

        # Ensure directories exist
        for path in [self.requirements_path, self.diagrams_path, self.analysis_path]:
            path.mkdir(parents=True, exist_ok=True)

    async def save_requirements(
        self, requirements: List[Dict[str, Any]], workflow_id: str
    ) -> str:
        """Save requirements to file"""
        try:
            filename = f"requirements_{workflow_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            filepath = self.requirements_path / filename

            async with aiofiles.open(filepath, "w") as f:
                await f.write(json.dumps(requirements, indent=2))

            logger.info(f"Requirements saved to {filepath}")
            return str(filepath)

        except Exception as e:
            logger.error(f"Failed to save requirements: {e}")
            raise

    async def load_requirements(self, filepath: str) -> List[Dict[str, Any]]:
        """Load requirements from file"""
        try:
            async with aiofiles.open(filepath, "r") as f:
                content = await f.read()
                return json.loads(content)
        except Exception as e:
            logger.error(f"Failed to load requirements: {e}")
            raise

    async def save_architecture(
        self, architecture: Dict[str, Any], workflow_id: str
    ) -> str:
        """Save architecture design to file"""
        try:
            filename = f"architecture_{workflow_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            filepath = self.analysis_path / filename

            async with aiofiles.open(filepath, "w") as f:
                await f.write(json.dumps(architecture, indent=2))

            logger.info(f"Architecture saved to {filepath}")
            return str(filepath)

        except Exception as e:
            logger.error(f"Failed to save architecture: {e}")
            raise

    async def save_analysis(
        self, analysis: Dict[str, Any], workflow_id: str, analysis_type: str = "general"
    ) -> str:
        """Save analysis results to file"""
        try:
            filename = f"{analysis_type}_analysis_{workflow_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            filepath = self.analysis_path / filename

            async with aiofiles.open(filepath, "w") as f:
                await f.write(json.dumps(analysis, indent=2))

            logger.info(f"Analysis saved to {filepath}")
            return str(filepath)

        except Exception as e:
            logger.error(f"Failed to save analysis: {e}")
            raise

    async def save_plantuml(
        self, plantuml_code: str, workflow_id: str, diagram_type: str
    ) -> str:
        """Save PlantUML code to file"""
        try:
            filename = f"{diagram_type}_{workflow_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.puml"
            filepath = self.diagrams_path / filename

            async with aiofiles.open(filepath, "w") as f:
                await f.write(plantuml_code)

            logger.info(f"PlantUML saved to {filepath}")
            return str(filepath)

        except Exception as e:
            logger.error(f"Failed to save PlantUML: {e}")
            raise

    def list_requirements(self) -> List[Path]:
        """List all saved requirements files"""
        return sorted(self.requirements_path.glob("requirements_*.json"), reverse=True)

    def list_diagrams(self) -> List[Path]:
        """List all saved diagram files"""
        return sorted(self.diagrams_path.glob("*.puml"), reverse=True)

    def list_analysis(self) -> List[Path]:
        """List all saved analysis files"""
        return sorted(self.analysis_path.glob("*_analysis_*.json"), reverse=True)

    async def get_latest_requirements(self) -> Optional[List[Dict[str, Any]]]:
        """Get the most recent requirements"""
        files = self.list_requirements()
        if not files:
            return None

        return await self.load_requirements(str(files[0]))

    def cleanup_old_files(self, days: int = 30):
        """Clean up files older than specified days"""
        from datetime import timedelta

        cutoff_date = datetime.now() - timedelta(days=days)

        for directory in [
            self.requirements_path,
            self.diagrams_path,
            self.analysis_path,
        ]:
            for file_path in directory.iterdir():
                if file_path.is_file():
                    file_time = datetime.fromtimestamp(file_path.stat().st_mtime)
                    if file_time < cutoff_date:
                        file_path.unlink()
                        logger.info(f"Deleted old file: {file_path}")
