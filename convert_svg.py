#!/usr/bin/env python3
"""
Standalone CLI tool for converting SVG diagrams to Draw.io and PlantUML formats

Usage:
    python convert_svg.py <svg_file> [options]

Examples:
    # Convert to both formats
    python convert_svg.py diagram.svg

    # Convert to specific output directory
    python convert_svg.py diagram.svg --output ./output

    # Convert to only Draw.io
    python convert_svg.py diagram.svg --drawio-only

    # Convert to only PlantUML
    python convert_svg.py diagram.svg --plantuml-only
"""

import argparse
import sys
from pathlib import Path
import json

from utils.svg_parser import parse_svg
from utils.drawio_generator import generate_drawio
from utils.plantuml_generator import generate_plantuml


def main():
    parser = argparse.ArgumentParser(
        description="Convert SVG diagrams to Draw.io and PlantUML formats",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s diagram.svg
  %(prog)s diagram.svg --output ./output
  %(prog)s diagram.svg --drawio-only
  %(prog)s diagram.svg --plantuml-only
        """
    )

    parser.add_argument(
        'svg_file',
        type=str,
        help='Path to SVG file to convert'
    )

    parser.add_argument(
        '-o', '--output',
        type=str,
        default='./storage/diagrams',
        help='Output directory (default: ./storage/diagrams)'
    )

    parser.add_argument(
        '--drawio-only',
        action='store_true',
        help='Generate only Draw.io format'
    )

    parser.add_argument(
        '--plantuml-only',
        action='store_true',
        help='Generate only PlantUML format'
    )

    parser.add_argument(
        '--save-structure',
        action='store_true',
        help='Save parsed structure as JSON'
    )

    parser.add_argument(
        '-v', '--verbose',
        action='store_true',
        help='Verbose output'
    )

    args = parser.parse_args()

    # Validate input file
    svg_path = Path(args.svg_file)
    if not svg_path.exists():
        print(f"Error: SVG file not found: {args.svg_file}", file=sys.stderr)
        return 1

    # Create output directory
    output_dir = Path(args.output)
    output_dir.mkdir(parents=True, exist_ok=True)

    # Determine what to generate
    generate_drawio_flag = not args.plantuml_only
    generate_plantuml_flag = not args.drawio_only

    try:
        # Parse SVG
        if args.verbose:
            print(f"Parsing SVG: {svg_path}")

        parsed_structure = parse_svg(str(svg_path))

        # Print statistics
        num_components = len(parsed_structure.get('components', []))
        num_layers = len(parsed_structure.get('layers', []))
        num_relationships = len(parsed_structure.get('relationships', []))

        print(f"\nParsed SVG diagram:")
        print(f"  Title: {parsed_structure.get('title', 'N/A')}")
        print(f"  Components: {num_components}")
        print(f"  Layers: {num_layers}")
        print(f"  Relationships: {num_relationships}")
        print()

        # Base name for output files
        base_name = svg_path.stem

        # Generate Draw.io
        if generate_drawio_flag:
            drawio_path = output_dir / f"{base_name}.drawio"
            if args.verbose:
                print(f"Generating Draw.io XML: {drawio_path}")

            generate_drawio(parsed_structure, str(drawio_path))
            print(f"✓ Draw.io file: {drawio_path}")

        # Generate PlantUML
        if generate_plantuml_flag:
            plantuml_path = output_dir / f"{base_name}.puml"
            if args.verbose:
                print(f"Generating PlantUML: {plantuml_path}")

            plantuml_code = generate_plantuml(parsed_structure, str(plantuml_path))
            print(f"✓ PlantUML file: {plantuml_path}")

        # Save structure JSON if requested
        if args.save_structure:
            structure_path = output_dir / f"{base_name}_structure.json"
            with open(structure_path, 'w') as f:
                json.dump(parsed_structure, f, indent=2)
            print(f"✓ Structure JSON: {structure_path}")

        print("\nConversion completed successfully!")
        return 0

    except Exception as e:
        print(f"\nError during conversion: {str(e)}", file=sys.stderr)
        if args.verbose:
            import traceback
            traceback.print_exc()
        return 1


if __name__ == '__main__':
    sys.exit(main())
