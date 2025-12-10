"""Gradio chat interface with persistent chat history"""

import gradio as gr
from pathlib import Path
from typing import Optional, Tuple, List
import logging
import asyncio
import uuid
from datetime import datetime

# Import utilities
import importlib.util
import sys

def load_module(module_name, file_path):
    """Load a module from file path"""
    spec = importlib.util.spec_from_file_location(module_name, file_path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[module_name] = module
    spec.loader.exec_module(module)
    return module

# Load utility modules
datetime_utils = load_module('datetime_utils', 'utils/datetime_utils.py')
background_manager = load_module('background_manager', 'utils/background_manager.py')
document_router = load_module('document_router', 'utils/document_router.py')
document_extractor = load_module('document_extractor', 'utils/document_extractor.py')
svg_parser = load_module('svg_parser', 'utils/svg_parser.py')
drawio_generator = load_module('drawio_generator', 'utils/drawio_generator.py')
plantuml_generator = load_module('plantuml_generator', 'utils/plantuml_generator.py')

# Import chat history manager
from utils.chat_history_manager import ChatHistoryManager

# Import DoDAF generator
from agents.dodaf_generator import DoDAFGenerator

# Import classes
BackgroundManager = background_manager.BackgroundManager
get_current_datetime = datetime_utils.get_current_datetime
get_timestamp = datetime_utils.get_timestamp
DocumentRouter = document_router.DocumentRouter
ProcessingAction = document_router.ProcessingAction
DocumentExtractor = document_extractor.DocumentExtractor
parse_svg = svg_parser.parse_svg
generate_drawio = drawio_generator.generate_drawio
generate_plantuml = plantuml_generator.generate_plantuml

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


class SystemEngineeringChatWithHistory:
    """Chat interface with persistent history"""

    def __init__(self):
        """Initialize the chat interface"""
        self.background_manager = BackgroundManager()
        self.document_router = DocumentRouter()
        self.document_extractor = DocumentExtractor()
        self.dodaf_generator = DoDAFGenerator()
        self.output_dir = Path("./storage/gradio_outputs")
        self.output_dir.mkdir(parents=True, exist_ok=True)

        # Initialize chat history manager
        self.history_manager = ChatHistoryManager()
        self.loop = asyncio.new_event_loop()
        asyncio.set_event_loop(self.loop)
        self.loop.run_until_complete(self.history_manager.initialize())

        # Track current session
        self.current_session_id = None

    async def create_or_get_session(self, session_id: Optional[str] = None):
        """Create a new session or get existing one"""
        if session_id:
            session = await self.history_manager.get_session(session_id)
            if session:
                self.current_session_id = session_id
                return session

        # Create new session
        session = await self.history_manager.create_session()
        self.current_session_id = session.session_id
        logger.info(f"Created new session: {self.current_session_id}")
        return session

    async def load_session_history(self, session_id: str) -> List[Tuple[str, str]]:
        """Load chat history for a session"""
        session_with_messages = await self.history_manager.get_session_with_messages(session_id)

        if not session_with_messages:
            return []

        history = []
        for msg in session_with_messages.messages:
            if msg.role == "user":
                history.append((msg.content, None))
            elif msg.role == "assistant" and history:
                # Update last message with assistant response
                history[-1] = (history[-1][0], msg.content)

        return history

    async def save_message(self, role: str, content: str, **kwargs):
        """Save a message to the database"""
        if not self.current_session_id:
            await self.create_or_get_session()

        await self.history_manager.add_message(
            session_id=self.current_session_id,
            role=role,
            content=content,
            **kwargs
        )

    def process_message(
        self,
        message: str,
        file: Optional[gr.File],
        history: List[Tuple[str, str]]
    ) -> Tuple[List[Tuple[str, str]], List[str], str]:
        """
        Process user message and file upload

        Args:
            message: User's text message
            file: Uploaded file (if any)
            history: Chat history

        Returns:
            Tuple of (updated history, list of output files, session_id)
        """
        logger.info(f"Processing message: {message[:50]}...")

        # Run async operations in the event loop
        if not self.current_session_id:
            self.loop.run_until_complete(self.create_or_get_session())

        # Add user message to history
        history.append((message, None))

        try:
            # Save user message
            file_name = file.name if file else None
            self.loop.run_until_complete(
                self.save_message(
                    role="user",
                    content=message,
                    file_path=file_name,
                    file_type=Path(file_name).suffix if file_name else None,
                    file_name=Path(file_name).name if file_name else None
                )
            )

            # Check for OV-1 request first (DoDAF diagrams)
            if any(keyword in message.lower() for keyword in ['ov-1', 'ov1', 'operational concept', 'dodaf']):
                response, output_files = self._generate_ov1(message, file_path)

            elif any(keyword in message.lower() for keyword in ['ov-2', 'ov2', 'resource flow']):
                response, output_files = self._generate_ov2(message)

            elif any(keyword in message.lower() for keyword in ['sv-1', 'sv1', 'system interface']):
                response, output_files = self._generate_sv1(message)

            else:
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
                              "- A text description requesting a diagram, or\n" \
                              "- Request an OV-1, OV-2, or SV-1 DoDAF diagram"
                    output_files = []

            # Save assistant response
            self.loop.run_until_complete(
                self.save_message(
                    role="assistant",
                    content=response,
                    intent=metadata.get("intent"),
                    output_files=output_files
                )
            )

            # Update history with response
            history[-1] = (message, response)

            return history, output_files, self.current_session_id

        except Exception as e:
            logger.error(f"Error processing message: {e}", exc_info=True)
            error_response = f"Sorry, I encountered an error: {str(e)}"
            history[-1] = (message, error_response)

            # Save error message
            self.loop.run_until_complete(
                self.save_message(
                    role="assistant",
                    content=error_response,
                    metadata={"error": str(e)}
                )
            )

            return history, [], self.current_session_id

    def load_previous_session(self, session_id: str) -> Tuple[List[Tuple[str, str]], str]:
        """Load a previous session"""
        try:
            history = self.loop.run_until_complete(self.load_session_history(session_id))
            self.current_session_id = session_id
            return history, f"✅ Loaded session: {session_id[:8]}..."
        except Exception as e:
            logger.error(f"Failed to load session: {e}")
            return [], f"❌ Failed to load session: {str(e)}"

    def list_sessions(self) -> List[Tuple[str, str, str]]:
        """List all sessions"""
        sessions = self.loop.run_until_complete(
            self.history_manager.list_sessions(limit=20)
        )

        return [
            (
                session.session_id,
                session.title or "Untitled",
                session.updated_at.strftime("%Y-%m-%d %H:%M")
            )
            for session in sessions
        ]

    def start_new_session(self) -> str:
        """Start a new chat session"""
        self.current_session_id = None
        self.loop.run_until_complete(self.create_or_get_session())
        return f"✅ Started new session: {self.current_session_id[:8]}..."

    # Conversion methods (same as original)
    def _convert_svg_both(self, svg_path: str) -> Tuple[str, List[str]]:
        """Convert SVG to both Draw.io and PlantUML"""
        logger.info("Converting SVG to both formats")

        parsed_structure = parse_svg(svg_path)
        timestamp = get_timestamp(for_filename=True)
        base_name = Path(svg_path).stem

        drawio_path = self.output_dir / f"{base_name}_{timestamp}.drawio"
        generate_drawio(parsed_structure, str(drawio_path))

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

        extracted_text = self.document_extractor.extract_text(file_path)
        return self._text_to_diagram(f"{message}\n\nContent:\n{extracted_text}")

    def _text_to_diagram(self, text: str) -> Tuple[str, List[str]]:
        """Generate diagram from text description"""
        logger.info("Generating diagram from text")

        response = f"""📝 I received your request to generate a diagram.

**Integration Note:** This will use the existing workflow system to:
1. Analyze your requirements
2. Generate a SysML/UML diagram using PlantUML
3. Provide downloadable outputs

*This feature requires the full workflow integration, which needs the API keys and dependencies from the main system.*

For now, please use the CLI command:
```bash
python main.py cli "your description here"
```"""

        return response, []

    def _generate_ov1(self, description: str, file_path: Optional[str] = None) -> Tuple[str, List[str]]:
        """Generate OV-1 High-Level Operational Concept diagram"""
        logger.info("Generating OV-1 diagram")

        # Extract text from file if provided
        if file_path:
            try:
                extracted_text = self.document_extractor.extract_text(file_path)
                description = f"{description}\n\nExtracted Content:\n{extracted_text}"
            except Exception as e:
                logger.warning(f"Could not extract text from file: {e}")

        # Parse stakeholders from description (simple extraction)
        stakeholders = []
        for line in description.split('\n'):
            if 'stakeholder' in line.lower() or 'user' in line.lower():
                stakeholders.append(line.strip())

        # Generate OV-1
        result = self.dodaf_generator.generate_ov1(
            system_description=description,
            stakeholders=stakeholders[:5] if stakeholders else None,
            context="DoDAF OV-1 Operational Concept"
        )

        # Save PlantUML file
        timestamp = get_timestamp(for_filename=True)
        plantuml_path = self.output_dir / f"OV-1_{timestamp}.puml"

        with open(plantuml_path, 'w') as f:
            f.write(result['plantuml'])

        # Create response
        response = f"""✅ Successfully generated OV-1 diagram!

**DoDAF View:** {result['view_name']}

**Extracted Elements:**
- Actors: {len(result['elements']['actors'])}
- Operational Nodes: {len(result['elements']['operational_nodes'])}
- External Systems: {len(result['elements']['external_systems'])}
- Capabilities: {len(result['elements']['capabilities'])}

**Generated File:** `{plantuml_path.name}`

**What's Next:**
1. Download the `.puml` file
2. Render it using PlantUML or online at http://www.plantuml.com/plantuml
3. Refine the diagram based on your specific requirements

**OV-1 Purpose:**
The OV-1 provides a high-level graphical description of the operational concept,
showing the interactions between your system, external entities, and key operational nodes.
"""

        return response, [str(plantuml_path)]

    def _generate_ov2(self, description: str) -> Tuple[str, List[str]]:
        """Generate OV-2 Operational Resource Flow Description"""
        logger.info("Generating OV-2 diagram")

        result = self.dodaf_generator.generate_ov2(description)

        timestamp = get_timestamp(for_filename=True)
        plantuml_path = self.output_dir / f"OV-2_{timestamp}.puml"

        with open(plantuml_path, 'w') as f:
            f.write(result['plantuml'])

        response = f"""✅ Successfully generated OV-2 diagram!

**DoDAF View:** {result['view_name']}

**Description:** Shows operational resource flows between operational nodes.

**Generated File:** `{plantuml_path.name}`
"""

        return response, [str(plantuml_path)]

    def _generate_sv1(self, description: str) -> Tuple[str, List[str]]:
        """Generate SV-1 Systems Interface Description"""
        logger.info("Generating SV-1 diagram")

        result = self.dodaf_generator.generate_sv1(description)

        timestamp = get_timestamp(for_filename=True)
        plantuml_path = self.output_dir / f"SV-1_{timestamp}.puml"

        with open(plantuml_path, 'w') as f:
            f.write(result['plantuml'])

        response = f"""✅ Successfully generated SV-1 diagram!

**DoDAF View:** {result['view_name']}

**Description:** Shows systems interfaces and their interconnections.

**Generated File:** `{plantuml_path.name}`
"""

        return response, [str(plantuml_path)]


def create_interface_with_history() -> gr.Blocks:
    """Create the Gradio interface with chat history"""

    chat = SystemEngineeringChatWithHistory()
    bg_manager = BackgroundManager()
    background_path = bg_manager.get_current_background()

    custom_css = """
    .gradio-container {
        max-width: 1400px !important;
    }
    .chat-container {
        height: 600px !important;
    }
    """

    if background_path:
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
        **AI-Powered System Design & Diagram Conversion with Persistent Chat History**

        Upload a document or describe your system to get started!
        """)

        # Current date/time display
        current_time = get_current_datetime()
        gr.Markdown(f"*{current_time.strftime('%B %d, %Y - %I:%M %p %Z')}*")

        # Session info
        session_info = gr.Textbox(
            label="Current Session",
            value="No session loaded",
            interactive=False
        )

        with gr.Row():
            # Left column - Session management
            with gr.Column(scale=1):
                gr.Markdown("### 📚 Chat Sessions")

                new_session_btn = gr.Button("🆕 New Chat", variant="primary")

                gr.Markdown("*Recent sessions will appear here*")
                sessions_list = gr.Dataframe(
                    headers=["Session ID", "Title", "Last Updated"],
                    datatype=["str", "str", "str"],
                    interactive=False,
                    wrap=True
                )

                refresh_sessions_btn = gr.Button("🔄 Refresh Sessions")

                load_session_id = gr.Textbox(
                    label="Load Session ID",
                    placeholder="Paste session ID to load..."
                )
                load_session_btn = gr.Button("📂 Load Session")

            # Middle column - Chat interface
            with gr.Column(scale=2):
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
                    clear_btn = gr.Button("Clear Chat", scale=1)

            # Right column - Output files and instructions
            with gr.Column(scale=1):
                gr.Markdown("### 📥 Output Files")
                output_files = gr.File(
                    label="Download Generated Files",
                    file_count="multiple",
                    interactive=False
                )

                gr.Markdown("""
                ### 💡 How to Use

                **For Conversion:**
                - Upload an `.svg` file
                - Say "convert this" or specify format

                **For Generation:**
                - Upload `.pdf`, `.docx`, or `.md`
                - Request a UML or SysML diagram

                **For Design:**
                - Type a system description
                - Request a diagram

                ### 📋 Examples
                - "Convert this to Draw.io"
                - "Generate a UML diagram"
                - "Design a temperature monitoring system"
                - "Create an OV-1 operational diagram"
                """)

        # Event handlers
        def submit(msg, file, history):
            if not msg and not file:
                return history, [], session_info.value
            hist, files, sess_id = chat.process_message(msg, file, history)
            return hist, files, f"Session: {sess_id[:8]}..."

        def start_new():
            info = chat.start_new_session()
            return [], [], info

        def load_session(session_id):
            if not session_id:
                return [], "Please enter a session ID"
            history, msg = chat.load_previous_session(session_id)
            return history, msg

        def refresh_sessions():
            sessions = chat.list_sessions()
            return sessions

        # Connect event handlers
        submit_btn.click(
            submit,
            inputs=[message, file_upload, chatbot],
            outputs=[chatbot, output_files, session_info]
        ).then(
            lambda: ("", None),
            outputs=[message, file_upload]
        )

        message.submit(
            submit,
            inputs=[message, file_upload, chatbot],
            outputs=[chatbot, output_files, session_info]
        ).then(
            lambda: ("", None),
            outputs=[message, file_upload]
        )

        clear_btn.click(
            lambda: ([], []),
            outputs=[chatbot, output_files]
        )

        new_session_btn.click(
            start_new,
            outputs=[chatbot, output_files, session_info]
        )

        load_session_btn.click(
            load_session,
            inputs=[load_session_id],
            outputs=[chatbot, session_info]
        )

        refresh_sessions_btn.click(
            refresh_sessions,
            outputs=[sessions_list]
        )

        # Load sessions on startup
        interface.load(
            refresh_sessions,
            outputs=[sessions_list]
        )

    return interface


def launch_gradio_with_history(
    share: bool = False,
    server_name: str = "127.0.0.1",
    server_port: int = 7860
):
    """Launch the Gradio interface with chat history"""
    logger.info("Launching Gradio interface with chat history...")

    interface = create_interface_with_history()

    print("\n" + "=" * 60)
    print(f"🚀 Gradio Interface with Chat History Starting...")
    print(f"📍 Open your browser to: http://{server_name}:{server_port}")
    print(f"📚 Chat history is stored in PostgreSQL + LanceDB")
    print("=" * 60 + "\n")

    interface.launch(
        share=share,
        server_name=server_name,
        server_port=server_port,
        show_api=False
    )


if __name__ == '__main__':
    launch_gradio_with_history()
