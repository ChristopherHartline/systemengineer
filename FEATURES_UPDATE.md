# System Engineering Workflow - New Features

## 🎉 What's New

Three major features have been added to the System Engineering Workflow:

### 1. 💬 Chat History Persistence (LanceDB + PostgreSQL)
### 2. 🎨 Seasonal Background Images
### 3. 🏛️ DoDAF OV-1 Diagram Generation

---

## 1. Chat History Persistence

### Overview
The Gradio interface now supports persistent chat history using a dual-storage approach:
- **PostgreSQL**: Structured data (sessions, messages, metadata)
- **LanceDB**: Vector embeddings for semantic search (future feature)

### Architecture

```
┌─────────────────────┐
│  Gradio Interface   │
└──────────┬──────────┘
           │
           ├─────────────────────┐
           │                     │
┌──────────▼──────────┐  ┌──────▼─────────┐
│    PostgreSQL       │  │    LanceDB     │
│  (Structured Data)  │  │  (Vectors)     │
└─────────────────────┘  └────────────────┘
```

### Database Schema

**chat_sessions table:**
- `id`: Primary key
- `session_id`: Unique UUID
- `user_id`: For future auth integration
- `created_at`, `updated_at`: Timestamps
- `title`: Auto-generated from first message
- `metadata`: JSON field for additional context

**chat_messages table:**
- `id`: Primary key
- `message_id`: Unique UUID
- `session_id`: Foreign key to sessions
- `role`: 'user' or 'assistant'
- `content`: Message text
- `timestamp`: Message time
- `file_path`, `file_type`, `file_name`: Attachment info
- `intent`: Detected intent (from router)
- `output_files`: Generated files (JSON array)
- `metadata`: JSON field for additional context

### Setup

#### Prerequisites
```bash
# Install PostgreSQL (if not already installed)
# macOS
brew install postgresql@14
brew services start postgresql@14

# Create database
createdb systemengineer

# Install Python dependencies
source .venv/bin/activate
pip install -r requirements.txt
```

#### Configuration
Update your `.env` file:
```bash
# Chat History Storage
POSTGRES_URL=postgresql+asyncpg://localhost/systemengineer
# LanceDB uses ./storage/lancedb automatically
```

#### Launch with History
```bash
# Launch Gradio with chat history persistence
python main.py gradio --with-history

# With public share link
python main.py gradio --with-history --share

# Custom port
python main.py gradio --with-history --port 8080
```

### Features

✅ **Session Management**
- Create new chat sessions
- Load previous sessions
- View session history
- Auto-generate session titles

✅ **Message Storage**
- Store all user and assistant messages
- Track file uploads
- Save generated outputs
- Record processing metadata

✅ **Database API**
```python
from utils.chat_history_manager import ChatHistoryManager

# Initialize
manager = ChatHistoryManager()
await manager.initialize()

# Create session
session = await manager.create_session(user_id="user123")

# Add message
message = await manager.add_message(
    session_id=session.session_id,
    role="user",
    content="Generate an OV-1 diagram",
    intent="dodaf_generation"
)

# Get session history
history = await manager.get_session_with_messages(session.session_id)

# List sessions
sessions = await manager.list_sessions(user_id="user123", limit=20)
```

### Files Created
- `models/chat_history.py` - Database models and schemas
- `utils/chat_history_manager.py` - Chat history manager class
- `gradio_interface_with_history.py` - Enhanced Gradio interface

---

## 2. Seasonal Background Images

### Overview
The Gradio interface now automatically displays seasonal backgrounds that rotate based on the current month (EST timezone).

### Monthly Themes

| Month | Theme | Emoji | Color Scheme |
|-------|-------|-------|--------------|
| January | Winter | ❄️ | Cool blues |
| February | Valentine's | 💝 | Soft pinks |
| March | Spring | 🌱 | Fresh greens |
| April | Spring Bloom | 🌸 | Cherry blossom |
| May | Late Spring | 🌼 | Sunny yellows |
| June | Early Summer | ☀️ | Bright yellows |
| July | Summer | 🏖️ | Warm oranges |
| August | High Summer | 🌞 | Deep oranges |
| September | Early Fall | 🍂 | Autumn tones |
| October | Halloween | 🎃 | Orange & reds |
| November | Thanksgiving | 🦃 | Earth tones |
| December | Winter Holidays | 🎄 | Cool blues |

### Directory Structure
```
background/
├── 01-jan.jpg    # January
├── 02-feb.jpg    # February
├── 03-mar.jpg    # March
├── ...
├── 12-dec.jpg    # December
└── fallback.jpg  # Default/error fallback
```

### Generated Backgrounds
The system includes auto-generated seasonal backgrounds with:
- Gradient color schemes matching each season
- Subtle geometric patterns
- Text overlays with season names
- Optimized file sizes (40-60KB each)

### Custom Backgrounds
Replace the generated backgrounds with your own:

1. Create/find a seasonal image (1920x1080 recommended)
2. Save as `background/[month]-[name].jpg`
3. Naming convention: `01-jan.jpg`, `02-feb.jpg`, etc.
4. Restart Gradio interface

### Implementation
The `BackgroundManager` class automatically:
- Detects current month in EST timezone
- Selects appropriate background
- Falls back to `fallback.jpg` if month file missing
- Updates background path in Gradio CSS

### Files Created
- `utils/background_manager.py` - Background rotation logic
- `utils/datetime_utils.py` - EST timezone utilities
- `create_seasonal_backgrounds.py` - Background generator script
- `background/*.jpg` - 12 seasonal images + fallback

---

## 3. DoDAF OV-1 Diagram Generation

### Overview
Generate DoDAF (Department of Defense Architecture Framework) operational views directly from the Gradio interface.

### Supported Views

| View | Name | Description |
|------|------|-------------|
| **OV-1** | High-Level Operational Concept | Graphical description of operational concept |
| **OV-2** | Operational Resource Flow | Resource flows between operational nodes |
| **SV-1** | Systems Interface Description | System-to-system interfaces |

### OV-1 Features

The OV-1 generator automatically extracts:
- **Actors**: System operators and users
- **Operational Nodes**: Core system components
- **External Systems**: Third-party integrations
- **Capabilities**: Key system functions
- **Stakeholders**: Key stakeholders (from input)

### Usage Examples

#### Example 1: Basic OV-1 Request
```
User: "Generate an OV-1 for a temperature monitoring system"

System:
✅ Successfully generated OV-1 diagram!

**Extracted Elements:**
- Actors: 1
- Operational Nodes: 1
- External Systems: 1
- Capabilities: 1

**Generated File:** OV-1_20231118_143522.puml
```

#### Example 2: Detailed OV-1 with Context
```
User: "Create an OV-1 operational concept diagram for a logistics management system.

The system includes:
- Warehouse operators who manage inventory
- Transport coordinators who schedule deliveries
- External GPS tracking systems
- Integration with supplier APIs
- Real-time monitoring capability
- Automated alert generation
- Mobile access for drivers"

System: [Extracts and generates comprehensive OV-1 with all elements]
```

#### Example 3: OV-1 from Document
```
User: [Uploads requirements.pdf]
"Generate an OV-1 diagram from this document"

System: [Extracts text, generates OV-1 based on requirements]
```

### Trigger Keywords
- `OV-1`, `ov1`, `ov-1`
- `operational concept`
- `dodaf`
- `OV-2`, `ov2` (for OV-2)
- `SV-1`, `sv1` (for SV-1)

### PlantUML Output
The generated `.puml` files include:
- Professional DoDAF styling
- Clear actor/system/cloud representations
- Labeled relationships
- Legend explaining diagram elements
- Context notes (if provided)

### Rendering the Diagram

**Option 1: Online**
1. Download the `.puml` file
2. Go to http://www.plantuml.com/plantuml
3. Paste the content
4. View/export as PNG/SVG

**Option 2: Local (if PlantUML installed)**
```bash
plantuml OV-1_20231118_143522.puml
```

**Option 3: VS Code**
- Install "PlantUML" extension
- Open `.puml` file
- Press `Alt+D` to preview

### Architecture

```
User Input → DoDAFGenerator → Parse Description
                ↓
        Extract Elements:
        - Actors
        - Nodes
        - External Systems
        - Capabilities
                ↓
        Generate PlantUML Code
                ↓
        Save .puml File → Download
```

### Files Created
- `agents/dodaf_generator.py` - DoDAF diagram generator
- Updated `gradio_interface_with_history.py` - OV-1 integration

---

## Installation & Setup

### Quick Start
```bash
# 1. Update dependencies
source .venv/bin/activate
pip install -r requirements.txt

# 2. Setup PostgreSQL (if using chat history)
createdb systemengineer

# 3. Configure environment
cp .env.example .env
# Edit .env and add POSTGRES_URL

# 4. Generate seasonal backgrounds (already done)
python create_seasonal_backgrounds.py

# 5. Launch Gradio interface
# Without history
python main.py gradio

# With history
python main.py gradio --with-history
```

### Dependencies Added
```
lancedb>=0.3.0          # Vector database
psycopg2-binary==2.9.9  # PostgreSQL driver
asyncpg==0.29.0         # Async PostgreSQL driver
```

---

## Usage Guide

### Basic Gradio Interface
```bash
# Launch basic interface (no persistence)
python main.py gradio

# With public link
python main.py gradio --share
```

### Enhanced Interface with History
```bash
# Launch with chat history
python main.py gradio --with-history

# With share link
python main.py gradio --with-history --share

# Custom port
python main.py gradio --with-history --port 8080
```

### Creating OV-1 Diagrams
1. Launch Gradio interface
2. Type one of:
   - "Generate an OV-1 for [system description]"
   - "Create operational concept diagram for [system]"
   - "Make a DoDAF OV-1 showing [system]"
3. Download the `.puml` file
4. Render using PlantUML

### Loading Previous Chats
1. Click "🔄 Refresh Sessions" to see recent chats
2. Copy a Session ID from the list
3. Paste into "Load Session ID" field
4. Click "📂 Load Session"

### Starting New Chat
1. Click "🆕 New Chat" button
2. Session clears and new session ID is generated

---

## File Structure

```
systemengineer/
├── agents/
│   └── dodaf_generator.py          # NEW: DoDAF diagram generator
├── models/
│   └── chat_history.py             # NEW: Chat history models
├── utils/
│   ├── chat_history_manager.py     # NEW: History manager
│   ├── background_manager.py       # NEW: Background rotation
│   └── datetime_utils.py           # NEW: EST timezone utils
├── background/
│   ├── 01-jan.jpg through 12-dec.jpg  # NEW: Seasonal images
│   └── fallback.jpg
├── storage/
│   ├── gradio_outputs/             # Generated files
│   └── lancedb/                    # NEW: Vector storage
├── gradio_interface_with_history.py # NEW: Enhanced interface
├── create_seasonal_backgrounds.py   # NEW: Background generator
└── FEATURES_UPDATE.md              # NEW: This file
```

---

## API Reference

### ChatHistoryManager

```python
from utils.chat_history_manager import ChatHistoryManager

manager = ChatHistoryManager(
    postgres_url="postgresql+asyncpg://localhost/systemengineer",
    lancedb_path="./storage/lancedb"
)

# Initialize database
await manager.initialize()

# Session operations
session = await manager.create_session(user_id="user123", title="My Chat")
session = await manager.get_session(session_id="...")
sessions = await manager.list_sessions(limit=20)
await manager.delete_session(session_id="...")

# Message operations
message = await manager.add_message(
    session_id="...",
    role="user",
    content="Generate OV-1",
    file_path="/path/to/file",
    intent="dodaf_generation"
)
messages = await manager.get_messages(session_id="...")

# Cleanup
await manager.cleanup_old_sessions(days=90)
await manager.close()
```

### DoDAFGenerator

```python
from agents.dodaf_generator import DoDAFGenerator

generator = DoDAFGenerator()

# Generate OV-1
result = generator.generate_ov1(
    system_description="Temperature monitoring system with sensors and alerts",
    stakeholders=["System Admin", "Field Technician"],
    context="Industrial IoT monitoring"
)

# Access results
print(result['view_name'])  # "High-Level Operational Concept Graphic"
print(result['plantuml'])   # PlantUML code
print(result['elements'])   # Extracted elements

# Save to file
with open('OV-1.puml', 'w') as f:
    f.write(result['plantuml'])

# Other views
result = generator.generate_ov2(system_description)
result = generator.generate_sv1(system_description)
```

### BackgroundManager

```python
from utils.background_manager import BackgroundManager

manager = BackgroundManager(background_dir="./background")

# Get current background (based on EST month)
bg_path = manager.get_current_background()

# Get specific month background
bg_path = manager.get_background_for_month(10)  # October

# List all backgrounds
backgrounds = manager.list_available_backgrounds()
```

---

## Troubleshooting

### PostgreSQL Connection Issues
```bash
# Check if PostgreSQL is running
pg_isready

# Start PostgreSQL
brew services start postgresql@14

# Check database exists
psql -l | grep systemengineer

# Create database if missing
createdb systemengineer

# Test connection
psql systemengineer
```

### LanceDB Issues
- LanceDB data is stored in `./storage/lancedb`
- Delete this directory to reset vector store
- No external service required (embedded database)

### Background Not Showing
1. Check `background/` directory exists
2. Verify month files: `ls background/*.jpg`
3. Regenerate: `python create_seasonal_backgrounds.py`
4. Check permissions: `chmod 644 background/*.jpg`

### OV-1 Generation Errors
- Ensure `agents/dodaf_generator.py` exists
- Check import path in `gradio_interface_with_history.py`
- Verify PlantUML syntax if rendering fails

---

## Future Enhancements

### Planned Features
- [ ] **Authentication System**: User login/registration
- [ ] **Vector Search**: Semantic search across chat history
- [ ] **Additional DoDAF Views**: OV-3, OV-4, OV-5, SV-2, SV-4
- [ ] **Diagram Rendering**: In-browser PlantUML rendering
- [ ] **Export Options**: PDF, SVG, PNG exports
- [ ] **Collaboration**: Share sessions with team members
- [ ] **AI Improvements**: Better element extraction for OV-1

### Contributing
To add features:
1. Follow existing code structure
2. Add tests for new functionality
3. Update documentation
4. Submit pull request

---

## Support

### Getting Help
- Check this documentation first
- Review `README.md` for general usage
- Check `GRADIO_README.md` for Gradio-specific info
- Open GitHub issue for bugs

### Known Limitations
- Chat history requires PostgreSQL setup
- OV-1 extraction is keyword-based (not AI-powered yet)
- Backgrounds are auto-generated (can be replaced)
- Vector search not yet implemented (LanceDB ready)

---

## Version History

**v2.0** - November 2024
- ✅ Chat history persistence (PostgreSQL + LanceDB)
- ✅ Seasonal background images (12 months)
- ✅ DoDAF OV-1, OV-2, SV-1 generation
- ✅ Enhanced Gradio interface

**v1.0** - October 2024
- Initial release
- SVG conversion
- Basic Gradio interface
- Document processing

---

**Generated:** November 18, 2024
**System Engineering Workflow** - AI-Powered Architecture Design
