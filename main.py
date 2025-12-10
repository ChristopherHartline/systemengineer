#!/usr/bin/env python3
"""
System Engineering Workflow - Main Entry Point

This is the main entry point for the system engineering workflow application.
It can be run as a CLI tool or as a web server.
"""

import argparse
import asyncio
import logging
import sys
from pathlib import Path
from typing import Optional

import uvicorn
from dotenv import load_dotenv

from workflows import create_workflow
from models.base import AgentState
from utils import StorageManager
from utils.svg_parser import parse_svg
from utils.drawio_generator import generate_drawio
from utils.plantuml_generator import generate_plantuml
import json

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler("system_engineering.log"),
    ],
)

logger = logging.getLogger(__name__)


async def run_cli_workflow(user_input: str, output_dir: Optional[str] = None):
    """Run workflow in CLI mode"""
    logger.info("Starting CLI workflow")

    try:
        # Create workflow
        workflow = create_workflow()

        # Run workflow
        print("\n🚀 Starting system engineering workflow...\n")
        final_state = await workflow.run(user_input)

        # Display results
        print("\n" + "=" * 80)
        print("WORKFLOW RESULTS")
        print("=" * 80 + "\n")

        # Requirements
        if final_state.current_requirements:
            print(f"📋 Requirements: {len(final_state.current_requirements)}")
            for req in final_state.current_requirements[:5]:  # Show first 5
                print(f"  • {req.get('id')}: {req.get('name')}")
            if len(final_state.current_requirements) > 5:
                print(f"  ... and {len(final_state.current_requirements) - 5} more")
            print()

        # Architecture
        if final_state.context.get("blocks"):
            blocks = final_state.context["blocks"]
            print(f"🏗️  Architecture: {len(blocks)} blocks")
            for block in blocks[:5]:  # Show first 5
                print(f"  • {block.get('name')}: {block.get('description', 'N/A')}")
            if len(blocks) > 5:
                print(f"  ... and {len(blocks) - 5} more")
            print()

        # Diagrams
        if final_state.diagrams:
            print(f"📊 Diagrams: {len(final_state.diagrams)}")
            for diagram in final_state.diagrams:
                print(f"  • {diagram.get('type')}: {diagram.get('path')}")
            print()

        # Validation
        if final_state.validation_results:
            latest_validation = final_state.validation_results[-1]
            summary = latest_validation.get("validation_summary", {})
            status = summary.get("overall_status", "unknown")
            score = summary.get("score", 0)

            status_emoji = "✅" if status == "pass" else "⚠️" if status == "warning" else "❌"
            print(f"{status_emoji} Validation: {status.upper()} (Score: {score}/100)")

            # Show issues
            req_validation = latest_validation.get("requirements_validation", {})
            issues = req_validation.get("issues", [])
            if issues:
                print(f"\n  Issues found ({len(issues)}):")
                for issue in issues[:3]:  # Show first 3
                    print(
                        f"    • [{issue.get('severity')}] {issue.get('description')}"
                    )
                if len(issues) > 3:
                    print(f"    ... and {len(issues) - 3} more")
            print()

        # Errors
        if final_state.errors:
            print(f"❌ Errors: {len(final_state.errors)}")
            for error in final_state.errors:
                print(f"  • {error}")
            print()

        # Save results if output directory specified
        if output_dir:
            storage = StorageManager(output_dir)
            print(f"\n💾 Saving results to {output_dir}...")

            if final_state.current_requirements:
                req_path = await storage.save_requirements(
                    final_state.current_requirements, final_state.workflow_id
                )
                print(f"  ✓ Requirements saved to {req_path}")

            if final_state.context.get("architecture"):
                arch_path = await storage.save_architecture(
                    final_state.context["architecture"], final_state.workflow_id
                )
                print(f"  ✓ Architecture saved to {arch_path}")

            print()

        print("=" * 80)
        print("✨ Workflow completed successfully!")
        print("=" * 80 + "\n")

    except Exception as e:
        logger.error(f"CLI workflow failed: {e}", exc_info=True)
        print(f"\n❌ Error: {e}\n")
        sys.exit(1)


async def convert_svg_cli(svg_file: str, output_dir: Optional[str] = None,
                          drawio_only: bool = False, plantuml_only: bool = False,
                          save_structure: bool = False):
    """Convert SVG to Draw.io and PlantUML formats"""
    logger.info(f"Converting SVG file: {svg_file}")

    # Validate input file
    svg_path = Path(svg_file)
    if not svg_path.exists():
        print(f"❌ Error: SVG file not found: {svg_file}")
        sys.exit(1)

    # Create output directory
    output_path = Path(output_dir) if output_dir else Path("./storage/diagrams")
    output_path.mkdir(parents=True, exist_ok=True)

    # Determine what to generate
    generate_drawio_flag = not plantuml_only
    generate_plantuml_flag = not drawio_only

    try:
        # Parse SVG
        print(f"\n🔍 Parsing SVG: {svg_path}")
        parsed_structure = parse_svg(str(svg_path))

        # Print statistics
        num_components = len(parsed_structure.get('components', []))
        num_layers = len(parsed_structure.get('layers', []))
        num_relationships = len(parsed_structure.get('relationships', []))

        print(f"\n📊 Parsed SVG diagram:")
        print(f"  • Title: {parsed_structure.get('title', 'N/A')}")
        print(f"  • Components: {num_components}")
        print(f"  • Layers: {num_layers}")
        print(f"  • Relationships: {num_relationships}\n")

        # Base name for output files
        base_name = svg_path.stem

        # Generate Draw.io
        if generate_drawio_flag:
            drawio_path = output_path / f"{base_name}.drawio"
            print(f"📐 Generating Draw.io XML: {drawio_path}")
            generate_drawio(parsed_structure, str(drawio_path))
            print(f"  ✓ Draw.io file created\n")

        # Generate PlantUML
        if generate_plantuml_flag:
            plantuml_path = output_path / f"{base_name}.puml"
            print(f"🌱 Generating PlantUML: {plantuml_path}")
            plantuml_code = generate_plantuml(parsed_structure, str(plantuml_path))
            print(f"  ✓ PlantUML file created\n")

        # Save structure JSON if requested
        if save_structure:
            structure_path = output_path / f"{base_name}_structure.json"
            with open(structure_path, 'w') as f:
                json.dump(parsed_structure, f, indent=2)
            print(f"💾 Structure JSON: {structure_path}\n")

        print("=" * 80)
        print("✨ Conversion completed successfully!")
        print("=" * 80 + "\n")

    except Exception as e:
        logger.error(f"SVG conversion failed: {e}", exc_info=True)
        print(f"\n❌ Error during conversion: {e}\n")
        sys.exit(1)


def run_server(host: str = "0.0.0.0", port: int = 8000, reload: bool = False):
    """Run the FastAPI server"""
    logger.info(f"Starting server on {host}:{port}")

    print("\n" + "=" * 80)
    print("🚀 SYSTEM ENGINEERING WORKFLOW API SERVER")
    print("=" * 80)
    print(f"\n📍 Server: http://{host}:{port}")
    print(f"📚 API Docs: http://{host}:{port}/docs")
    print(f"🔌 WebSocket: ws://{host}:{port}/ws/{{session_id}}")
    print("\n" + "=" * 80 + "\n")

    uvicorn.run(
        "api.main:app",
        host=host,
        port=port,
        reload=reload,
        log_level="info",
    )


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description="System Engineering Workflow - AI-powered system engineering with SysML",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Run as CLI
  python main.py cli "Design a temperature monitoring system"

  # Run as CLI with output directory
  python main.py cli "Design a temperature monitoring system" --output ./output

  # Convert SVG to Draw.io and PlantUML
  python main.py convert diagram.svg

  # Convert SVG with custom output
  python main.py convert diagram.svg --output ./output

  # Run Gradio chat interface (recommended)
  python main.py gradio

  # Run Gradio with public share link
  python main.py gradio --share

  # Run as web server (API)
  python main.py server

  # Run server with auto-reload (development)
  python main.py server --reload

  # Run server on custom port
  python main.py server --port 8080
        """,
    )

    subparsers = parser.add_subparsers(dest="command", help="Command to run")

    # CLI command
    cli_parser = subparsers.add_parser("cli", help="Run in CLI mode")
    cli_parser.add_argument(
        "input", type=str, help="System description or requirements"
    )
    cli_parser.add_argument(
        "-o",
        "--output",
        type=str,
        default=None,
        help="Output directory for saving results",
    )

    # Convert command
    convert_parser = subparsers.add_parser("convert", help="Convert SVG to Draw.io/PlantUML")
    convert_parser.add_argument(
        "svg_file", type=str, help="Path to SVG file to convert"
    )
    convert_parser.add_argument(
        "-o",
        "--output",
        type=str,
        default="./storage/diagrams",
        help="Output directory (default: ./storage/diagrams)",
    )
    convert_parser.add_argument(
        "--drawio-only", action="store_true", help="Generate only Draw.io format"
    )
    convert_parser.add_argument(
        "--plantuml-only", action="store_true", help="Generate only PlantUML format"
    )
    convert_parser.add_argument(
        "--save-structure", action="store_true", help="Save parsed structure as JSON"
    )

    # Server command
    server_parser = subparsers.add_parser("server", help="Run as web server")
    server_parser.add_argument(
        "--host", type=str, default="0.0.0.0", help="Host address (default: 0.0.0.0)"
    )
    server_parser.add_argument(
        "--port", type=int, default=8000, help="Port number (default: 8000)"
    )
    server_parser.add_argument(
        "--reload", action="store_true", help="Enable auto-reload (development)"
    )

    # Gradio command
    gradio_parser = subparsers.add_parser("gradio", help="Run Gradio chat interface")
    gradio_parser.add_argument(
        "--host", type=str, default="0.0.0.0", help="Host address (default: 0.0.0.0)"
    )
    gradio_parser.add_argument(
        "--port", type=int, default=7860, help="Port number (default: 7860)"
    )
    gradio_parser.add_argument(
        "--share", action="store_true", help="Create public share link"
    )
    gradio_parser.add_argument(
        "--with-history", action="store_true", help="Enable persistent chat history with PostgreSQL + LanceDB"
    )

    # Parse arguments
    args = parser.parse_args()

    # Execute command
    if args.command == "cli":
        asyncio.run(run_cli_workflow(args.input, args.output))
    elif args.command == "convert":
        asyncio.run(convert_svg_cli(
            args.svg_file,
            args.output,
            args.drawio_only,
            args.plantuml_only,
            args.save_structure
        ))
    elif args.command == "server":
        run_server(args.host, args.port, args.reload)
    elif args.command == "gradio":
        if args.with_history:
            from gradio_interface_with_history import launch_gradio_with_history
            launch_gradio_with_history(args.share, args.host, args.port)
        else:
            from gradio_interface import launch_gradio
            launch_gradio(args.share, args.host, args.port)
    else:
        parser.print_help()
        sys.exit(1)


if __name__ == "__main__":
    main()
