# Gradio Chat Interface - User Guide

## Overview

The Gradio chat interface is the **primary user interface** for the System Engineering Workflow. It provides an intuitive chat-based experience for both document conversion and diagram generation workflows.

## Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Launch Gradio interface
python main.py gradio

# Or with public share link
python main.py gradio --share
```

Then open your browser to: **http://localhost:7860**

## Features

### 🎨 Monthly Rotating Backgrounds
- Automatically changes background based on current month (EST)
- Place seasonal images in `background/` folder
- Naming: `01-jan.jpg`, `02-feb.jpg`, etc.
- Fallback image: `fallback.jpg`

### 📁 File Upload Support
Accepts multiple document types:
- `.svg` - For conversion to Draw.io/PlantUML
- `.pdf` - For text extraction and diagram generation
- `.docx` - For text extraction and diagram generation
- `.md` - For markdown content processing
- `.txt` - For plain text processing

### 💬 Chat Interface
- Type messages or upload files
- Intelligent routing based on content
- Download generated files directly
- Clear conversation history

### 📥 Instant Downloads
- All generated files are immediately downloadable
- Multiple file outputs supported
- Files saved with timestamps

## User Workflows

### Workflow 1: SVG Conversion (Engineers/Developers)

**Scenario:** You have an SVG diagram (e.g., from Claude.ai) and want editable formats.

**Steps:**
1. Upload your `.svg` file
2. Type: "convert this" or "convert to drawio and plantuml"
3. Download the generated `.drawio` and `.puml` files

**Examples:**
```
User: "Convert this to Draw.io" + uploads diagram.svg
→ Generates: diagram_TIMESTAMP.drawio

User: "Give me plantuml" + uploads system.svg
→ Generates: system_TIMESTAMP.puml

User: "convert this" + uploads architecture.svg
→ Generates: Both .drawio and .puml files
```

### Workflow 2: Document to Diagram (Proposal Folks)

**Scenario:** You have requirements in a document and need a UML/SysML illustration.

**Steps:**
1. Upload your `.pdf`, `.docx`, or `.md` file
2. Type: "Generate a UML diagram" or "Create SysML view"
3. System extracts text and generates diagram
4. Download the PlantUML output

**Examples:**
```
User: "Create a UML diagram from this" + uploads requirements.pdf
→ Extracts text → Generates UML diagram

User: "Generate SysML" + uploads specification.docx
→ Extracts text → Generates SysML diagram

User: "Show me a component diagram" + uploads design.md
→ Processes markdown → Generates diagram
```

### Workflow 3: Text Description (Quick Design)

**Scenario:** You want to quickly design a system from a description.

**Steps:**
1. Type your system description
2. Request a diagram type
3. Download the generated diagram

**Examples:**
```
User: "Design a temperature monitoring system with UML"
→ Generates: System diagram with sensors, alerts, dashboard

User: "Create SysML for an automotive braking system"
→ Generates: Component diagram with safety features

User: "Show me a diagram for a web authentication flow"
→ Generates: Activity or sequence diagram
```

## Smart Document Router

The system intelligently routes your request based on:

### File Type Detection
- Identifies document format from extension
- Validates supported formats

### Intent Analysis (Regex-based)
Detects keywords in your message:
- **"drawio" or "draw.io"** → Draw.io output
- **"plantuml" or "puml"** → PlantUML output
- **"both" or "convert"** → Both formats
- **"uml" or "sysml"** → Diagram generation
- **"diagram"** → General diagram request

### Automatic Routing Logic

| Input File | User Request | Action |
|------------|--------------|--------|
| `.svg` | "convert" or "both" | → Draw.io + PlantUML |
| `.svg` | "drawio" | → Draw.io only |
| `.svg` | "plantuml" | → PlantUML only |
| `.pdf/.docx/.md` | "uml" or "sysml" | → Extract text → Generate diagram |
| None (text only) | "diagram" or "uml" | → Generate from description |

## Interface Layout

```
┌─────────────────────────────────────────────────────────┐
│  🔧 System Engineering Workflow                         │
│  AI-Powered System Design & Diagram Conversion          │
│  October 20, 2024 - 05:30 PM EST                       │
├─────────────────────────────────────┬───────────────────┤
│  Chat Area                          │  💡 How to Use    │
│  ┌─────────────────────────────┐   │  Instructions     │
│  │ User: Convert this          │   │                   │
│  │ Bot: ✅ Successfully...     │   │  📥 Output Files  │
│  │                             │   │  ┌──────────────┐ │
│  │                             │   │  │ Download     │ │
│  │                             │   │  │ Files Here   │ │
│  └─────────────────────────────┘   │  └──────────────┘ │
│  ┌─────────────────────────────┐   │                   │
│  │ Type message...             │   │  📋 Examples      │
│  └─────────────────────────────┘   │  - "Convert..."   │
│  [📎 Upload] [Send] [Clear]        │  - "Generate..."  │
└─────────────────────────────────────┴───────────────────┘
```

## Configuration

### Date/Time Settings
- Timezone: **EST (US/Eastern)**
- Used for: Background rotation, file timestamps
- Configure in: `utils/datetime_utils.py`

### Background Images
- Directory: `background/`
- Format: `MM-mon.jpg` (e.g., `10-oct.jpg`)
- Fallback: `fallback.jpg`
- Auto-rotates based on current month

### Output Directory
- Default: `./storage/gradio_outputs/`
- Files include timestamp: `filename_YYYYMMDD_HHMMSS.ext`
- Automatic cleanup not implemented (manual maintenance)

### Server Settings
```bash
# Default (localhost)
python main.py gradio

# Custom host and port
python main.py gradio --host 0.0.0.0 --port 8080

# Public share link (Gradio temporary URL)
python main.py gradio --share
```

## Output Formats

### Draw.io (.drawio)
- **Purpose**: Visual editing in diagrams.net
- **Opens in**: https://app.diagrams.net
- **Features**: Drag-and-drop editing, export to PNG/PDF/SVG
- **Use case**: Presentations, documentation, refinement

### PlantUML (.puml)
- **Purpose**: Text-based diagram source
- **Edits in**: Any text editor
- **Features**: Version control, automated rendering
- **Use case**: Development, CI/CD, documentation-as-code

### Structure JSON (.json)
- **Purpose**: Raw extracted data
- **Use case**: Custom processing, analysis, debugging

## Technical Details

### Dependencies
```bash
# Required
gradio==4.44.0        # Chat interface
pytz==2024.1          # Timezone support
PyPDF2==3.0.1         # PDF extraction
python-docx==1.1.2    # DOCX extraction
```

### Components

1. **`gradio_interface.py`** - Main Gradio app
2. **`utils/document_router.py`** - Intelligent routing
3. **`utils/document_extractor.py`** - Text extraction
4. **`utils/background_manager.py`** - Background rotation
5. **`utils/datetime_utils.py`** - Date/time utilities

### Processing Flow

```
User Input (Message + File)
    ↓
Document Router (regex analysis)
    ↓
┌─────────────┬──────────────┬─────────────┐
│   SVG       │   PDF/DOCX   │   Text      │
│ Conversion  │  Extraction  │ Generation  │
└─────────────┴──────────────┴─────────────┘
    ↓
Output Generation
    ↓
File Download
```

## Troubleshooting

### Issue: Gradio won't start
```
Error: ModuleNotFoundError: No module named 'gradio'
```
**Solution:**
```bash
pip install -r requirements.txt
```

### Issue: PDF extraction fails
```
Warning: [EXTRACTION FAILED] Document: file.pdf
```
**Solution:**
```bash
pip install PyPDF2
```

### Issue: No background image
```
Warning: No background found
```
**Solution:**
Add `fallback.jpg` to `background/` folder or add month-specific images.

### Issue: Can't download files
**Solution:**
Check that `storage/gradio_outputs/` directory exists and is writable:
```bash
mkdir -p storage/gradio_outputs
chmod 755 storage/gradio_outputs
```

### Issue: Diagram generation not working (text-only)
**Note:** Full text → diagram generation requires the Claude API integration. For now, use:
```bash
python main.py cli "your description"
```

## Future Enhancements (Saved for Later)

### Requested Features:
- ✅ Chat history persistence
- ✅ User authentication
  - Recommendation: Will suggest auth library when ready
- ⏳ Full text-to-diagram workflow integration
- ⏳ Real-time diagram preview
- ⏳ Multi-file batch processing
- ⏳ Export to additional formats (XMI, etc.)

## API Reference

### SystemEngineeringChat Class

```python
class SystemEngineeringChat:
    def process_message(
        message: str,
        file: Optional[gr.File],
        history: List[Tuple[str, str]]
    ) -> Tuple[List[Tuple[str, str]], List[str]]:
        """Process user message and return updated history + output files"""
```

### Launch Function

```python
def launch_gradio(
    share: bool = False,
    server_name: str = "0.0.0.0",
    server_port: int = 7860
):
    """Launch the Gradio interface"""
```

## Examples Gallery

### Example 1: FALCON TOSA Diagram Conversion
```
Input: uml_component_diagram.svg + "convert this"
Output:
  - uml_component_diagram_20241020_173045.drawio (11KB)
  - uml_component_diagram_20241020_173045.puml (3.5KB)
Result: 23 components, 7 layers successfully converted
```

### Example 2: Requirements PDF to UML
```
Input: system_requirements.pdf + "generate UML diagram"
Process: Extract 15 pages of text → Analyze → Generate diagram
Output: system_requirements_20241020_173100.puml
```

### Example 3: Quick System Design
```
Input: "Design a smart home system with sensors, hub, and mobile app using SysML"
Output: Component diagram with:
  - Sensor components (temperature, motion, door)
  - Central hub with processing
  - Mobile app interface
  - Communication protocols
```

## Best Practices

### For Conversion (SVG → Formats)
1. Use Claude.ai to generate detailed SVG diagrams first
2. Be specific: "convert to drawio" vs just "convert"
3. Review the extracted component count - validates parsing
4. Download both formats for maximum flexibility

### For Generation (Text/Doc → Diagram)
1. Provide clear, structured descriptions
2. Specify diagram type (UML, SysML, component, etc.)
3. Include key elements you want represented
4. For documents, ensure text is extractable (not scanned images)

### For Background Images
1. Use high-resolution images (1920x1080+)
2. Keep file sizes under 2MB
3. Use thematic images appropriate for professional use
4. Test with semi-transparent overlay (interface adds 95% white overlay)

## Support

For issues or questions:
- Check this README first
- Review `SVG_CONVERSION_README.md` for conversion details
- Test with provided examples
- Check logs in console output

## Command Reference

```bash
# Start Gradio interface
python main.py gradio

# Start with public link
python main.py gradio --share

# Custom port
python main.py gradio --port 8080

# Test background manager
python -m utils.background_manager

# Test document router
python -m utils.document_router

# Test datetime utilities
python -m utils.datetime_utils
```

---

**Ready to use!** Launch with `python main.py gradio` and start converting or generating diagrams! 🚀
