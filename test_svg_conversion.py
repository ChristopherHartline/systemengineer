#!/usr/bin/env python3
"""Simple test script for SVG conversion without dependencies"""

import sys
import json
from pathlib import Path

# Direct imports to avoid utils __init__.py
sys.path.insert(0, str(Path(__file__).parent))

# Import modules directly
import importlib.util

def load_module(module_name, file_path):
    """Load a module from a file path"""
    spec = importlib.util.spec_from_file_location(module_name, file_path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[module_name] = module  # Register in sys.modules
    spec.loader.exec_module(module)
    return module

# Load modules in order (svg_parser first, as it's used by others)
svg_parser = load_module("svg_parser", "utils/svg_parser.py")
drawio_generator = load_module("drawio_generator", "utils/drawio_generator.py")
plantuml_generator = load_module("plantuml_generator", "utils/plantuml_generator.py")

def main():
    svg_file = "uml_component_diagram.svg"
    output_dir = Path("./storage/diagrams")
    output_dir.mkdir(parents=True, exist_ok=True)

    print(f"\n🔍 Parsing SVG: {svg_file}")

    # Parse SVG
    parsed_structure = svg_parser.parse_svg(svg_file)

    # Print statistics
    num_components = len(parsed_structure.get('components', []))
    num_layers = len(parsed_structure.get('layers', []))
    num_relationships = len(parsed_structure.get('relationships', []))

    print(f"\n📊 Parsed SVG diagram:")
    print(f"  • Title: {parsed_structure.get('title', 'N/A')}")
    print(f"  • Components: {num_components}")
    print(f"  • Layers: {num_layers}")
    print(f"  • Relationships: {num_relationships}\n")

    # Save structure
    structure_path = output_dir / "uml_component_diagram_structure.json"
    with open(structure_path, 'w') as f:
        json.dump(parsed_structure, f, indent=2)
    print(f"💾 Structure JSON: {structure_path}")

    # Generate Draw.io
    drawio_path = output_dir / "uml_component_diagram.drawio"
    print(f"\n📐 Generating Draw.io XML: {drawio_path}")
    drawio_generator.generate_drawio(parsed_structure, str(drawio_path))
    print(f"  ✓ Draw.io file created")

    # Generate PlantUML
    plantuml_path = output_dir / "uml_component_diagram.puml"
    print(f"\n🌱 Generating PlantUML: {plantuml_path}")
    plantuml_generator.generate_plantuml(parsed_structure, str(plantuml_path))
    print(f"  ✓ PlantUML file created")

    print("\n" + "=" * 80)
    print("✨ Conversion completed successfully!")
    print("=" * 80)
    print(f"\nOutput files in: {output_dir}/")
    print(f"  - {drawio_path.name}")
    print(f"  - {plantuml_path.name}")
    print(f"  - {structure_path.name}\n")

if __name__ == '__main__':
    try:
        main()
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
