"""SVG Converter Agent for transforming SVG diagrams to Draw.io and PlantUML"""

import os
from pathlib import Path
from typing import Dict, Any, Optional
import json
from datetime import datetime

from .base import BaseAgent
from models.base import AgentState, AgentRole
from utils.svg_parser import parse_svg
from utils.drawio_generator import generate_drawio
from utils.plantuml_generator import generate_plantuml


class SVGConverterAgent(BaseAgent):
    """Agent responsible for converting SVG diagrams to Draw.io and PlantUML formats"""

    def __init__(self):
        super().__init__(AgentRole.DIAGRAM_GENERATOR)
        self.storage_path = Path(os.getenv("STORAGE_PATH", "./storage")) / "diagrams"
        self.svg_storage_path = self.storage_path / "svg"
        self.drawio_storage_path = self.storage_path / "drawio"
        self.plantuml_storage_path = self.storage_path / "plantuml"

        # Create storage directories
        self.svg_storage_path.mkdir(parents=True, exist_ok=True)
        self.drawio_storage_path.mkdir(parents=True, exist_ok=True)
        self.plantuml_storage_path.mkdir(parents=True, exist_ok=True)

    def get_system_prompt(self) -> str:
        return """You are an SVG diagram conversion specialist. Your role is to:
1. Parse SVG diagrams to extract component and relationship information
2. Convert SVG diagrams to Draw.io XML format
3. Convert SVG diagrams to PlantUML SysML format
4. Maintain diagram structure and relationships during conversion
5. Preserve styling and layout information where possible

When processing SVG diagrams:
- Extract all components with their stereotypes and properties
- Identify relationships between components
- Preserve layer/package structure
- Maintain color coding and visual hierarchy
- Generate clean, editable output formats

Return status updates and file paths for generated diagrams."""

    async def process(self, state: AgentState) -> AgentState:
        """Process SVG conversion request"""
        self.log_activity("Processing SVG conversion request")

        # Get SVG file path from state
        svg_path = state.context.get('svg_path')
        if not svg_path:
            # Check if there's an SVG file in the workflow
            svg_path = self._find_svg_in_storage(state.workflow_id)

        if not svg_path or not Path(svg_path).exists():
            error_msg = f"SVG file not found: {svg_path}"
            self.logger.error(error_msg)
            state.messages.append({
                "role": "assistant",
                "content": error_msg
            })
            return state

        try:
            # Parse SVG
            self.log_activity(f"Parsing SVG file: {svg_path}")
            parsed_structure = parse_svg(svg_path)

            # Save parsed structure for reference
            structure_path = self.svg_storage_path / f"{state.workflow_id}_structure.json"
            with open(structure_path, 'w') as f:
                json.dump(parsed_structure, f, indent=2)

            # Generate Draw.io format
            drawio_path = self.drawio_storage_path / f"{state.workflow_id}.drawio"
            self.log_activity(f"Generating Draw.io XML: {drawio_path}")
            generate_drawio(parsed_structure, str(drawio_path))

            # Generate PlantUML format
            plantuml_path = self.plantuml_storage_path / f"{state.workflow_id}.puml"
            self.log_activity(f"Generating PlantUML: {plantuml_path}")
            plantuml_code = generate_plantuml(parsed_structure, str(plantuml_path))

            # Update state with generated files
            conversion_info = {
                "svg_path": str(svg_path),
                "drawio_path": str(drawio_path),
                "plantuml_path": str(plantuml_path),
                "structure_path": str(structure_path),
                "timestamp": datetime.now().isoformat(),
                "statistics": {
                    "components": len(parsed_structure.get('components', [])),
                    "layers": len(parsed_structure.get('layers', [])),
                    "relationships": len(parsed_structure.get('relationships', [])),
                }
            }

            # Add to state
            if 'conversions' not in state.context:
                state.context['conversions'] = []
            state.context['conversions'].append(conversion_info)

            # Add diagram info to state
            state.diagrams.append({
                "type": "component_diagram",
                "path": str(plantuml_path),
                "plantuml_code": plantuml_code,
                "drawio_path": str(drawio_path),
                "timestamp": datetime.now().isoformat(),
            })

            success_msg = f"""Successfully converted SVG diagram:
- Title: {parsed_structure.get('title', 'N/A')}
- Components: {conversion_info['statistics']['components']}
- Layers: {conversion_info['statistics']['layers']}
- Relationships: {conversion_info['statistics']['relationships']}

Generated files:
- Draw.io: {drawio_path}
- PlantUML: {plantuml_path}
- Structure JSON: {structure_path}
"""

            state.messages.append({
                "role": "assistant",
                "content": success_msg
            })

            self.log_activity("SVG conversion completed successfully")

        except Exception as e:
            error_msg = f"Error converting SVG: {str(e)}"
            self.logger.error(error_msg, exc_info=True)
            state.messages.append({
                "role": "assistant",
                "content": error_msg
            })

        return state

    def _find_svg_in_storage(self, workflow_id: str) -> Optional[str]:
        """Find SVG file in storage for given workflow"""
        # Check if there's an SVG file with the workflow ID
        potential_paths = [
            self.svg_storage_path / f"{workflow_id}.svg",
            Path(f"./uml_component_diagram.svg"),  # Check root
            Path(f"./{workflow_id}.svg"),
        ]

        for path in potential_paths:
            if path.exists():
                return str(path)

        return None

    async def convert_svg_file(
        self,
        svg_path: str,
        output_dir: Optional[str] = None,
        generate_drawio: bool = True,
        generate_plantuml: bool = True
    ) -> Dict[str, Any]:
        """
        Standalone method to convert an SVG file

        Args:
            svg_path: Path to SVG file
            output_dir: Output directory (defaults to storage path)
            generate_drawio: Whether to generate Draw.io format
            generate_plantuml: Whether to generate PlantUML format

        Returns:
            Dictionary with conversion results and file paths
        """
        if not Path(svg_path).exists():
            raise FileNotFoundError(f"SVG file not found: {svg_path}")

        output_dir = Path(output_dir) if output_dir else self.storage_path
        output_dir.mkdir(parents=True, exist_ok=True)

        # Parse SVG
        parsed_structure = parse_svg(svg_path)

        results = {
            "svg_path": svg_path,
            "parsed_structure": parsed_structure,
            "files": {}
        }

        # Generate base name from SVG filename
        base_name = Path(svg_path).stem

        # Generate Draw.io
        if generate_drawio:
            drawio_path = output_dir / f"{base_name}.drawio"
            from utils.drawio_generator import generate_drawio as gen_drawio
            gen_drawio(parsed_structure, str(drawio_path))
            results["files"]["drawio"] = str(drawio_path)

        # Generate PlantUML
        if generate_plantuml:
            plantuml_path = output_dir / f"{base_name}.puml"
            from utils.plantuml_generator import generate_plantuml as gen_plantuml
            plantuml_code = gen_plantuml(parsed_structure, str(plantuml_path))
            results["files"]["plantuml"] = str(plantuml_path)
            results["plantuml_code"] = plantuml_code

        return results


def convert_svg(
    svg_path: str,
    output_dir: Optional[str] = None,
    generate_drawio: bool = True,
    generate_plantuml: bool = True
) -> Dict[str, Any]:
    """
    Convenience function to convert SVG file without creating an agent instance

    Args:
        svg_path: Path to SVG file
        output_dir: Output directory (defaults to ./storage/diagrams)
        generate_drawio: Whether to generate Draw.io format
        generate_plantuml: Whether to generate PlantUML format

    Returns:
        Dictionary with conversion results
    """
    import asyncio
    agent = SVGConverterAgent()
    return asyncio.run(agent.convert_svg_file(
        svg_path,
        output_dir,
        generate_drawio,
        generate_plantuml
    ))
