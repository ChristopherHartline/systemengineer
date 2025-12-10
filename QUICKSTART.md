# Quick Start Guide

Get up and running with the System Engineering Workflow in 5 minutes!

## Prerequisites

- Python 3.9 or higher
- Claude API key from Anthropic

## Setup

### 1. Install Dependencies

```bash
cd systemengineer
pip install -r requirements.txt
```

### 2. Configure API Key

Create a `.env` file:

```bash
cp .env.example .env
```

Edit `.env` and add your API key:

```env
ANTHROPIC_API_KEY=your_key_here
```

Or export it directly:

```bash
export ANTHROPIC_API_KEY=your_key_here
```

### 3. Test the Installation

```bash
# Quick test
python main.py cli "Design a simple web application with user authentication"
```

## Usage Examples

### Example 1: CLI Mode (Quick Design)

```bash
python main.py cli "Design a temperature monitoring system with sensors and alerts"
```

### Example 2: CLI with Output

```bash
python main.py cli "Design a REST API for a blog platform" --output ./my-design
```

### Example 3: Run the Web Server

```bash
python main.py server
```

Then visit: http://localhost:8000/docs

### Example 4: Run Examples Script

```bash
python example.py
```

## Using the API

### 1. Start the Server

```bash
python main.py server
```

### 2. Make a Request

```bash
curl -X POST "http://localhost:8000/api/workflow/start" \
  -H "Content-Type: application/json" \
  -d '{
    "user_input": "Design a user authentication system",
    "context": {}
  }'
```

### 3. Get Results

```bash
# Get workflow state (replace SESSION_ID with the one from step 2)
curl "http://localhost:8000/api/workflow/SESSION_ID"

# Get requirements
curl "http://localhost:8000/api/requirements/SESSION_ID"

# Get architecture
curl "http://localhost:8000/api/architecture/SESSION_ID"

# Get diagrams
curl "http://localhost:8000/api/diagrams/SESSION_ID"
```

## WebSocket Example

Create a file `test_websocket.html`:

```html
<!DOCTYPE html>
<html>
<head>
    <title>System Engineering Workflow - WebSocket Test</title>
</head>
<body>
    <h1>WebSocket Test</h1>
    <button onclick="connect()">Connect</button>
    <button onclick="send()">Send Message</button>
    <div id="output"></div>

    <script>
        let ws;

        function connect() {
            ws = new WebSocket('ws://localhost:8000/ws/test-session-123');

            ws.onopen = () => {
                log('Connected!');
            };

            ws.onmessage = (event) => {
                log('Received: ' + event.data);
            };

            ws.onerror = (error) => {
                log('Error: ' + error);
            };
        }

        function send() {
            ws.send(JSON.stringify({
                message: "Design a simple mobile app",
                context: {}
            }));
        }

        function log(message) {
            document.getElementById('output').innerHTML += '<p>' + message + '</p>';
        }
    </script>
</body>
</html>
```

## Python API Example

```python
import asyncio
from workflows import create_workflow

async def main():
    workflow = create_workflow()

    final_state = await workflow.run(
        "Design a microservices architecture for an e-commerce platform"
    )

    print(f"Requirements: {len(final_state.current_requirements)}")
    print(f"Diagrams: {len(final_state.diagrams)}")

asyncio.run(main())
```

## Common Tasks

### Generate a Specific Diagram

```bash
curl -X POST "http://localhost:8000/api/diagrams/generate" \
  -H "Content-Type: application/json" \
  -d '{
    "diagram_type": "block_definition",
    "description": "Create a block diagram showing system components",
    "session_id": "your-session-id"
  }'
```

### Validate a Design

```bash
curl -X POST "http://localhost:8000/api/validation" \
  -H "Content-Type: application/json" \
  -d '{
    "session_id": "your-session-id",
    "validate_requirements": true,
    "validate_architecture": true,
    "validate_diagrams": true
  }'
```

### List All Sessions

```bash
curl "http://localhost:8000/api/sessions"
```

## Troubleshooting

### "ANTHROPIC_API_KEY not found"

Make sure you've set the API key:

```bash
export ANTHROPIC_API_KEY=your_key_here
```

Or create a `.env` file with the key.

### Module Import Errors

Ensure you're in the project root:

```bash
cd systemengineer
python main.py --help
```

### Port Already in Use

Use a different port:

```bash
python main.py server --port 8080
```

### Storage Errors

Create storage directories:

```bash
mkdir -p storage/{requirements,diagrams,analysis}
```

## Next Steps

1. Read the full [README.md](README.md) for detailed documentation
2. Explore the [example.py](example.py) script for more examples
3. Check the API documentation at http://localhost:8000/docs
4. Customize agents in the `agents/` directory
5. Modify workflows in `workflows/system_engineering_workflow.py`

## Tips

- **Use Descriptive Input**: The more detailed your system description, the better the results
- **Iterate**: Run the workflow multiple times to refine the design
- **Save Results**: Use `--output` flag to save artifacts
- **Check Validation**: Always review validation results for improvements
- **Explore Diagrams**: Generated diagrams are saved in `storage/diagrams/`

## Support

For issues:
- Check the [README.md](README.md) troubleshooting section
- Review API docs at `/docs` endpoint
- Check logs in `system_engineering.log`

Happy engineering! 🚀
