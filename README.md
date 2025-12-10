# System Engineering Workflow

An AI-powered system engineering workflow that uses Claude AI and LangGraph to automate requirements elicitation, architecture design, SysML diagram generation, and validation.

## Features

- 🤖 **Multi-Agent Workflow**: Orchestrated agents for different aspects of system engineering
  - **Requirements Engineer**: Elicits and analyzes requirements
  - **System Architect**: Designs system architecture
  - **Diagram Generator**: Creates SysML/PlantUML diagrams
  - **VLM Interpreter**: Analyzes diagrams using vision AI
  - **Validator**: Validates requirements, architecture, and diagrams

- 📊 **SysML Diagram Generation**: Automatic generation of:
  - Block Definition Diagrams (BDD)
  - Requirements Diagrams
  - Activity Diagrams
  - State Machine Diagrams
  - And more...

- 🔄 **LangGraph Workflow**: Intelligent workflow orchestration with conditional routing
- 🌐 **REST API**: Full-featured API with FastAPI
- 🔌 **WebSocket Support**: Real-time workflow updates
- ✅ **Validation**: Comprehensive validation of requirements and architecture

## Architecture

```
systemengineer/
├── agents/                 # Agent implementations
│   ├── base.py            # Base agent class
│   ├── orchestrator.py    # Workflow orchestrator
│   ├── requirements_engineer.py
│   ├── system_architect.py
│   ├── diagram_generator.py
│   ├── vlm_interpreter.py
│   └── validator.py
├── models/                # Data models
│   ├── base.py           # Core models and enums
│   ├── sysml.py          # SysML element models
│   └── messages.py       # Message models
├── workflows/            # LangGraph workflows
│   └── system_engineering_workflow.py
├── api/                  # FastAPI application
│   └── main.py
├── utils/                # Utilities
│   ├── storage.py       # Storage management
│   └── validators.py    # Validation utilities
├── storage/              # File storage
│   ├── requirements/
│   ├── diagrams/
│   └── analysis/
└── main.py              # Main entry point
```

## Installation

1. **Clone the repository**:
   ```bash
   git clone <repository-url>
   cd systemengineer
   ```

2. **Create virtual environment**:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment**:
   ```bash
   cp .env.example .env
   # Edit .env and add your ANTHROPIC_API_KEY
   ```

## Configuration

Edit `.env` file:

```env
# Claude API Configuration
ANTHROPIC_API_KEY=your_api_key_here

# Application Settings
APP_ENV=development
APP_HOST=0.0.0.0
APP_PORT=8000

# Storage Configuration
STORAGE_PATH=./storage
DATABASE_URL=sqlite+aiosqlite:///./storage/system_engineering.db

# PlantUML Configuration (optional)
PLANTUML_JAR_PATH=/usr/local/bin/plantuml.jar
PLANTUML_SERVER_URL=http://www.plantuml.com/plantuml

# Logging
LOG_LEVEL=INFO
```

## Usage

### CLI Mode

Run a workflow directly from the command line:

```bash
# Basic usage
python main.py cli "Design a temperature monitoring system with sensors and alerts"

# Save results to a directory
python main.py cli "Design a temperature monitoring system" --output ./output
```

### Server Mode

Run as a web server with REST API:

```bash
# Production mode
python main.py server

# Development mode with auto-reload
python main.py server --reload

# Custom host and port
python main.py server --host 0.0.0.0 --port 8080
```

Access the API:
- **API Documentation**: http://localhost:8000/docs
- **Alternative Docs**: http://localhost:8000/redoc
- **Health Check**: http://localhost:8000/health

### API Endpoints

#### Start Workflow
```bash
POST /api/workflow/start
{
  "user_input": "Design a temperature monitoring system",
  "context": {},
  "session_id": "optional-session-id"
}
```

#### Get Workflow State
```bash
GET /api/workflow/{session_id}
```

#### Get Requirements
```bash
GET /api/requirements/{session_id}
```

#### Get Architecture
```bash
GET /api/architecture/{session_id}
```

#### Generate Diagram
```bash
POST /api/diagrams/generate
{
  "diagram_type": "block_definition",
  "description": "Create a block diagram of the system",
  "session_id": "session-id"
}
```

#### Validate Design
```bash
POST /api/validation
{
  "session_id": "session-id",
  "validate_requirements": true,
  "validate_architecture": true,
  "validate_diagrams": true
}
```

### WebSocket

Connect to WebSocket for real-time updates:

```javascript
const ws = new WebSocket('ws://localhost:8000/ws/my-session-id');

ws.onopen = () => {
  ws.send(JSON.stringify({
    message: "Design a temperature monitoring system",
    context: {}
  }));
};

ws.onmessage = (event) => {
  const data = JSON.parse(event.data);
  console.log('Update:', data);
};
```

## Example Workflow

Here's a complete example:

```python
import asyncio
from workflows import create_workflow

async def example():
    # Create workflow
    workflow = create_workflow()

    # Run workflow
    user_input = """
    Design a temperature monitoring system with the following features:
    - Monitor temperature from multiple sensors
    - Alert when temperature exceeds thresholds
    - Store historical data
    - Display real-time dashboard
    - Generate reports
    """

    final_state = await workflow.run(user_input)

    # Access results
    print(f"Requirements: {len(final_state.current_requirements)}")
    print(f"Diagrams: {len(final_state.diagrams)}")
    print(f"Validation: {final_state.validation_results}")

asyncio.run(example())
```

## Agent Roles

### Orchestrator Agent
- Analyzes user requests
- Routes tasks to appropriate agents
- Manages workflow execution

### Requirements Engineer Agent
- Elicits requirements from descriptions
- Analyzes requirements for quality
- Creates requirement hierarchies
- Validates SMART criteria

### System Architect Agent
- Designs system architecture
- Decomposes systems into components
- Defines interfaces and relationships
- Allocates requirements to components

### Diagram Generator Agent
- Generates PlantUML/SysML diagrams
- Supports multiple diagram types
- Creates visual representations
- Renders diagrams to images

### VLM Interpreter Agent
- Analyzes diagram images using vision AI
- Extracts information from diagrams
- Validates diagram correctness
- Compares diagrams

### Validator Agent
- Validates requirements quality
- Checks architecture-requirements traceability
- Validates diagram syntax and semantics
- Provides actionable recommendations

## Development

### Running Tests
```bash
pytest
```

### Code Formatting
```bash
black .
```

### Type Checking
```bash
mypy .
```

## PlantUML Setup

To render diagrams locally, install PlantUML:

### macOS
```bash
brew install plantuml
```

### Linux
```bash
sudo apt-get install plantuml
```

### Windows
Download from: https://plantuml.com/download

Update `.env` with the path to `plantuml.jar`.

## Troubleshooting

### API Key Issues
Ensure your `ANTHROPIC_API_KEY` is set in `.env`:
```bash
export ANTHROPIC_API_KEY=your_key_here
```

### Module Import Errors
Make sure you're in the project root and virtual environment is activated:
```bash
cd systemengineer
source venv/bin/activate
```

### Storage Permissions
Ensure storage directories are writable:
```bash
chmod -R 755 storage/
```

## Contributing

Contributions are welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## License

MIT License

## Support

For issues and questions:
- Create an issue on GitHub
- Check the documentation at `/docs`
- Review API docs at `/docs` endpoint

## Roadmap

- [ ] Database integration (SQLAlchemy)
- [ ] Additional diagram types (Sequence, Use Case, Parametric)
- [ ] Export to various formats (PDF, SVG, PNG)
- [ ] Requirements traceability matrix
- [ ] Integration with requirements management tools
- [ ] Collaborative features
- [ ] Version control for artifacts
- [ ] Custom agent plugins
