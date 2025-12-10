"""Gradio chat interface for System Engineering Workflow"""

import gradio as gr
from pathlib import Path
from typing import Optional, Tuple, List
import logging
import asyncio
from datetime import datetime
import json

# Import utilities - use importlib to avoid utils/__init__.py issues
import importlib.util
import sys
from pathlib import Path

def load_module(module_name, file_path):
    """Load a module from file path"""
    spec = importlib.util.spec_from_file_location(module_name, file_path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[module_name] = module
    spec.loader.exec_module(module)
    return module

# Load utility modules directly
datetime_utils = load_module('datetime_utils', 'utils/datetime_utils.py')
background_manager = load_module('background_manager', 'utils/background_manager.py')
document_router = load_module('document_router', 'utils/document_router.py')
document_extractor = load_module('document_extractor', 'utils/document_extractor.py')
svg_parser = load_module('svg_parser', 'utils/svg_parser.py')
drawio_generator = load_module('drawio_generator', 'utils/drawio_generator.py')
plantuml_generator = load_module('plantuml_generator', 'utils/plantuml_generator.py')

# Import classes/functions
BackgroundManager = background_manager.BackgroundManager
get_current_datetime = datetime_utils.get_current_datetime
get_timestamp = datetime_utils.get_timestamp
DocumentRouter = document_router.DocumentRouter
ProcessingAction = document_router.ProcessingAction
DocumentExtractor = document_extractor.DocumentExtractor
parse_svg = svg_parser.parse_svg
generate_drawio = drawio_generator.generate_drawio
generate_plantuml = plantuml_generator.generate_plantuml

# Import workflow
from workflows import create_workflow

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


class SystemEngineeringChat:
    """Main chat interface for system engineering workflows"""

    def __init__(self):
        """Initialize the chat interface"""
        self.background_manager = BackgroundManager()
        self.document_router = DocumentRouter()
        self.document_extractor = DocumentExtractor()
        self.output_dir = Path("./storage/gradio_outputs")
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def process_message(
        self,
        message: str,
        file: Optional[gr.File],
        history: List[Tuple[str, str]]
    ) -> Tuple[List[Tuple[str, str]], List[str]]:
        """
        Process user message and file upload

        Args:
            message: User's text message
            file: Uploaded file (if any)
            history: Chat history

        Returns:
            Tuple of (updated history, list of output file paths)
        """
        logger.info(f"Processing message: {message[:50]}...")
        logger.info(f"File uploaded: {file.name if file else 'None'}")

        # Add user message to history
        history.append((message, None))

        try:
            # Route the request
            file_path = file.name if file else None
            action, metadata = self.document_router.route_document(file_path, message)

            logger.info(f"Routed to action: {action.value}")

            # Process based on action
            if action == ProcessingAction.CONVERT_SVG_TO_BOTH:
                response, output_files = self._convert_svg_both(file_path)

            elif action == ProcessingAction.CONVERT_SVG_TO_DRAWIO:
                response, output_files = self._convert_svg_drawio(file_path)

            elif action == ProcessingAction.CONVERT_SVG_TO_PLANTUML:
                response, output_files = self._convert_svg_plantuml(file_path)

            elif action == ProcessingAction.EXTRACT_TEXT_TO_PLANTUML:
                response, output_files = self._extract_and_generate(file_path, message)

            elif action == ProcessingAction.TEXT_TO_PLANTUML:
                response, output_files = self._text_to_diagram(message)

            else:
                response = "I'm not sure how to process that. Please provide:\n" \
                          "- An SVG file with 'convert' in your message, or\n" \
                          "- A PDF/DOCX/MD file asking for a UML/SysML diagram, or\n" \
                          "- A text description requesting a diagram"
                output_files = []

            # Update history with response
            history[-1] = (message, response)

            return history, output_files

        except Exception as e:
            logger.error(f"Error processing message: {e}", exc_info=True)
            error_response = f"Sorry, I encountered an error: {str(e)}"
            history[-1] = (message, error_response)
            return history, []

    def _convert_svg_both(self, svg_path: str) -> Tuple[str, List[str]]:
        """Convert SVG to both Draw.io and PlantUML"""
        logger.info("Converting SVG to both formats")

        # Parse SVG
        parsed_structure = parse_svg(svg_path)

        # Generate timestamp for filenames
        timestamp = get_timestamp(for_filename=True)
        base_name = Path(svg_path).stem

        # Generate Draw.io
        drawio_path = self.output_dir / f"{base_name}_{timestamp}.drawio"
        generate_drawio(parsed_structure, str(drawio_path))

        # Generate PlantUML
        plantuml_path = self.output_dir / f"{base_name}_{timestamp}.puml"
        generate_plantuml(parsed_structure, str(plantuml_path))

        response = f"""✅ Successfully converted your SVG diagram!

**Extracted Structure:**
- Title: {parsed_structure.get('title', 'N/A')}
- Components: {len(parsed_structure.get('components', []))}
- Layers: {len(parsed_structure.get('layers', []))}

**Generated Files:**
- Draw.io: `{drawio_path.name}` (open in diagrams.net for editing)
- PlantUML: `{plantuml_path.name}` (text-based diagram format)

You can download both files below!"""

        return response, [str(drawio_path), str(plantuml_path)]

    def _convert_svg_drawio(self, svg_path: str) -> Tuple[str, List[str]]:
        """Convert SVG to Draw.io only"""
        logger.info("Converting SVG to Draw.io")

        parsed_structure = parse_svg(svg_path)
        timestamp = get_timestamp(for_filename=True)
        base_name = Path(svg_path).stem

        drawio_path = self.output_dir / f"{base_name}_{timestamp}.drawio"
        generate_drawio(parsed_structure, str(drawio_path))

        response = f"""✅ Successfully converted to Draw.io format!

**Extracted:** {len(parsed_structure.get('components', []))} components from your diagram

**Generated File:** `{drawio_path.name}`

Open this file in https://app.diagrams.net to edit!"""

        return response, [str(drawio_path)]

    def _convert_svg_plantuml(self, svg_path: str) -> Tuple[str, List[str]]:
        """Convert SVG to PlantUML only"""
        logger.info("Converting SVG to PlantUML")

        parsed_structure = parse_svg(svg_path)
        timestamp = get_timestamp(for_filename=True)
        base_name = Path(svg_path).stem

        plantuml_path = self.output_dir / f"{base_name}_{timestamp}.puml"
        generate_plantuml(parsed_structure, str(plantuml_path))

        response = f"""✅ Successfully converted to PlantUML format!

**Extracted:** {len(parsed_structure.get('components', []))} components

**Generated File:** `{plantuml_path.name}`

This is a text-based SysML diagram that you can:
- Edit in any text editor
- Version control with git
- Render with PlantUML"""

        return response, [str(plantuml_path)]

    def _extract_and_generate(self, file_path: str, message: str) -> Tuple[str, List[str]]:
        """Extract text from document and generate diagram"""
        logger.info("Extracting text and generating diagram")

        # Extract text
        extracted_text = self.document_extractor.extract_text(file_path)

        # Generate diagram from text
        return self._text_to_diagram(f"{message}\n\nContent:\n{extracted_text}")

    def _text_to_diagram(self, text: str) -> Tuple[str, List[str]]:
        """Generate diagram from text description"""
        logger.info("Generating diagram from text")

        try:
            # Run the workflow asynchronously
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)

            workflow = create_workflow()
            result = loop.run_until_complete(workflow.run(text))

            loop.close()

            # Handle both dict and AgentState returns (LangGraph 1.0 compatibility)
            if isinstance(result, dict):
                final_state = result
                errors = final_state.get('errors', [])
                diagrams = final_state.get('diagrams', [])
                requirements = final_state.get('current_requirements', [])
                context = final_state.get('context', {})
                validation_results = final_state.get('validation_results', [])
            else:
                # Legacy AgentState object
                errors = result.errors
                diagrams = result.diagrams
                requirements = result.current_requirements
                context = result.context
                validation_results = result.validation_results

            # Check for errors
            if errors:
                error_msg = "\n".join(f"- {err}" for err in errors[:3])
                response = f"""⚠️ The workflow encountered some issues:

{error_msg}

However, I'll still try to provide what was generated..."""
            else:
                response = "✅ Successfully analyzed your requirements and generated diagrams!"

            # Collect output files
            output_files = []
            timestamp = get_timestamp(for_filename=True)

            # Save diagrams if generated
            if diagrams:
                response += f"\n\n**Generated Diagrams:** {len(diagrams)}"

                for idx, diagram in enumerate(diagrams):
                    diagram_type = diagram.get('type', 'diagram')
                    diagram_content = diagram.get('content', '')

                    # Save as PlantUML
                    diagram_path = self.output_dir / f"{diagram_type}_{timestamp}_{idx}.puml"
                    with open(diagram_path, 'w') as f:
                        f.write(diagram_content)

                    output_files.append(str(diagram_path))
                    response += f"\n- {diagram_type}: `{diagram_path.name}`"

            # Save requirements if generated
            if requirements:
                response += f"\n\n**Requirements:** {len(requirements)} identified"

                req_path = self.output_dir / f"requirements_{timestamp}.json"
                with open(req_path, 'w') as f:
                    json.dump(requirements, f, indent=2)

                output_files.append(str(req_path))
                response += f"\n- Requirements: `{req_path.name}`"

            # Save architecture if generated
            if context.get("architecture"):
                arch_path = self.output_dir / f"architecture_{timestamp}.json"
                with open(arch_path, 'w') as f:
                    json.dump(context["architecture"], f, indent=2)

                output_files.append(str(arch_path))
                response += "\n- Architecture: `architecture_{}.json`".format(timestamp)

            # Show validation results
            if validation_results:
                latest_validation = validation_results[-1]
                summary = latest_validation.get("validation_summary", {})
                status = summary.get("overall_status", "unknown")
                score = summary.get("score", 0)

                status_emoji = "✅" if status == "pass" else "⚠️" if status == "warning" else "❌"
                response += f"\n\n**Validation:** {status_emoji} {status.upper()} (Score: {score}/100)"

            if not output_files:
                response += "\n\n*Note: No diagram files were generated. This might mean the workflow needs more specific instructions or there was an issue with the diagram generation.*"

            return response, output_files

        except Exception as e:
            logger.error(f"Error in text-to-diagram workflow: {e}", exc_info=True)
            error_response = f"""❌ Sorry, I encountered an error while processing your request:

**Error:** {str(e)}

Please ensure:
1. You have valid API keys configured in your `.env` file
2. All required dependencies are installed
3. Your request includes enough detail for diagram generation

You can also try the CLI command:
```bash
python main.py cli "your description here"
```"""
            return error_response, []


def create_interface() -> gr.Blocks:
    """Create the Gradio interface"""

    print("=" * 60)
    print("DEBUG: Starting interface creation...")
    print("=" * 60)

    try:
        chat = SystemEngineeringChat()
        print("✓ SystemEngineeringChat initialized")
    except Exception as e:
        print(f"✗ SystemEngineeringChat error: {e}")
        raise

    try:
        bg_manager = BackgroundManager()
        print("✓ BackgroundManager initialized")
    except Exception as e:
        print(f"✗ BackgroundManager error: {e}")
        raise

    # Get current background
    background_path = bg_manager.get_current_background()

    # Custom CSS for styling
    custom_css = """
    .gradio-container {
        max-width: 1200px !important;
    }
    .chat-container {
        height: 600px !important;
    }
    """

    # Add background image CSS if available
    if background_path:
        # Convert to absolute path and ensure it's accessible
        abs_bg_path = Path(background_path).resolve()
        custom_css += f"""
        body {{
            background-image: url('file={abs_bg_path}');
            background-size: cover;
            background-position: center;
            background-attachment: fixed;
        }}
        .gradio-container {{
            background-color: rgba(255, 255, 255, 0.95) !important;
            border-radius: 10px;
            padding: 20px;
            box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
        }}
        """

    with gr.Blocks(css=custom_css, title="System Engineering Workflow") as interface:

        # Header
        gr.Markdown("""
        # 🔧 System Engineering Workflow
        **AI-Powered System Design & Diagram Conversion**

        Upload a document or describe your system to get started!
        """)

        # Current date/time display
        current_time = get_current_datetime()
        gr.Markdown(f"*{current_time.strftime('%B %d, %Y - %I:%M %p %Z')}*")

        with gr.Row():
            with gr.Column(scale=2):
                # Chat interface
                chatbot = gr.Chatbot(
                    label="Chat",
                    height=500,
                    show_label=False
                )

                with gr.Row():
                    message = gr.Textbox(
                        placeholder="Type your message or upload a file...",
                        label="Message",
                        lines=2,
                        scale=4
                    )
                    file_upload = gr.File(
                        label="📎 Upload",
                        file_types=[".svg", ".pdf", ".docx", ".md", ".txt"],
                        scale=1
                    )

                with gr.Row():
                    submit_btn = gr.Button("Send", variant="primary", scale=2)
                    clear_btn = gr.Button("Clear", scale=1)

            with gr.Column(scale=1):
                # Output files section
                gr.Markdown("### 📥 Output Files")
                output_files = gr.File(
                    label="Download Generated Files",
                    file_count="multiple",
                    interactive=False
                )

                # Instructions
                gr.Markdown("""
                ### 💡 How to Use

                **For Conversion:**
                - Upload an `.svg` file
                - Say "convert this" or specify format

                **For Generation:**
                - Upload `.pdf`, `.docx`, or `.md`
                - Request a UML or SysML diagram

                **For Design (Text-to-Diagram):**
                - Type a system description
                - Specify the view type (e.g., OV-1, SV-1, BDD)
                - The AI will generate SysML diagrams

                ### 📋 Examples
                - "Convert this to Draw.io"
                - "Create an OV-1 for a satellite ground control system"
                - "Generate a block definition diagram for a temperature monitoring system"
                - "Design a UAV system with command and control capabilities"
                """)

        # Event handlers
        def submit(msg, file, history):
            if not msg and not file:
                return history, []
            return chat.process_message(msg, file, history)

        submit_btn.click(
            submit,
            inputs=[message, file_upload, chatbot],
            outputs=[chatbot, output_files]
        ).then(
            lambda: ("", None),  # Clear inputs after submit
            outputs=[message, file_upload]
        )

        message.submit(
            submit,
            inputs=[message, file_upload, chatbot],
            outputs=[chatbot, output_files]
        ).then(
            lambda: ("", None),
            outputs=[message, file_upload]
        )

        clear_btn.click(
            lambda: ([], []),
            outputs=[chatbot, output_files]
        )

    return interface


def launch_gradio(share: bool = False, server_name: str = "127.0.0.1", server_port: int = 7860):
    """
    Launch the Gradio interface

    Args:
        share: Create a public share link
        server_name: Server hostname
        server_port: Server port
    """
    logger.info("Launching Gradio interface...")

    interface = create_interface()

    print("\n" + "=" * 60)
    print(f"🚀 Gradio Interface Starting...")
    print(f"📍 Open your browser to: http://{server_name}:{server_port}")
    print("=" * 60 + "\n")

    interface.launch(
        share=share,
        server_name=server_name,
        server_port=server_port
    )


if __name__ == '__main__':
    launch_gradio()
