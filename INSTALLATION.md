# Installation Guide

Complete step-by-step installation instructions for the System Engineering Workflow.

## Prerequisites

Before you begin, ensure you have:

- ✅ **Python 3.9 or higher** installed
- ✅ **Claude API key** from Anthropic (get one at https://console.anthropic.com/)
- ✅ **Git** (optional, for cloning)
- ✅ **pip** (Python package manager)

Check your Python version:
```bash
python3 --version
```

## Installation Methods

### Method 1: Automated Setup (Recommended)

The easiest way to set up:

```bash
cd systemengineer
./setup.sh
```

This will:
1. Create a virtual environment
2. Install all dependencies
3. Create storage directories
4. Copy .env template
5. Test the installation

Then just:
```bash
# Edit .env to add your API key
nano .env  # or use your favorite editor

# Activate virtual environment
source venv/bin/activate

# Test it!
python main.py cli "Design a simple web application"
```

### Method 2: Manual Setup

If you prefer manual control:

#### Step 1: Create Virtual Environment

```bash
cd systemengineer
python3 -m venv venv
```

#### Step 2: Activate Virtual Environment

**On macOS/Linux:**
```bash
source venv/bin/activate
```

**On Windows:**
```cmd
venv\Scripts\activate
```

#### Step 3: Install Dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

#### Step 4: Configure Environment

```bash
# Copy template
cp .env.example .env

# Edit and add your API key
nano .env  # or code .env, vim .env, etc.
```

In `.env`, set:
```env
ANTHROPIC_API_KEY=your_actual_api_key_here
```

#### Step 5: Create Storage Directories

```bash
mkdir -p storage/requirements storage/diagrams storage/analysis
```

#### Step 6: Test Installation

```bash
python test_import.py
```

You should see all green checkmarks.

## Verification

### Test 1: Import Test

```bash
python test_import.py
```

Expected output:
```
✓ models.base
✓ models.sysml
✓ models.messages
✓ agents.base
✓ agents (all)
✓ workflows
✓ utils
✓ api.main

Results: 8/8 imports successful
✅ All imports working!
```

### Test 2: Help Command

```bash
python main.py --help
```

Should show usage information.

### Test 3: Quick CLI Test

```bash
python main.py cli "Design a simple temperature sensor"
```

This should execute a complete workflow (takes 30-60 seconds).

### Test 4: Server Test

```bash
# Start server
python main.py server

# In another terminal, test the API
curl http://localhost:8000/health
```

Expected response:
```json
{"status":"healthy","timestamp":"..."}
```

## Dependency Installation Details

If you encounter issues with specific packages:

### Core Dependencies

```bash
# Claude API
pip install anthropic==0.39.0

# LangGraph/LangChain
pip install langgraph==0.2.45 langchain==0.3.12 langchain-anthropic==0.2.9

# API
pip install fastapi==0.115.5 uvicorn[standard]==0.32.1

# Utilities
pip install pydantic==2.10.4 python-dotenv==1.0.1 aiofiles==24.1.0
```

### Optional: PlantUML

For local diagram rendering:

**macOS:**
```bash
brew install plantuml
```

**Linux (Ubuntu/Debian):**
```bash
sudo apt-get update
sudo apt-get install plantuml default-jre
```

**Windows:**
1. Download PlantUML JAR from https://plantuml.com/download
2. Install Java Runtime Environment (JRE)
3. Update `.env` with path to `plantuml.jar`

## Troubleshooting

### Issue: "ANTHROPIC_API_KEY not found"

**Solution:**
```bash
# Option 1: Set in .env file
echo "ANTHROPIC_API_KEY=your_key_here" >> .env

# Option 2: Export directly
export ANTHROPIC_API_KEY=your_key_here
```

### Issue: "Module not found" errors

**Solution:**
```bash
# Make sure virtual environment is activated
source venv/bin/activate  # or venv\Scripts\activate on Windows

# Reinstall dependencies
pip install -r requirements.txt
```

### Issue: "Permission denied" on setup.sh

**Solution:**
```bash
chmod +x setup.sh
./setup.sh
```

### Issue: Python version too old

**Solution:**
```bash
# Check version
python3 --version

# If < 3.9, install newer Python
# macOS:
brew install python@3.11

# Linux:
sudo apt-get install python3.11

# Windows: Download from python.org
```

### Issue: Port 8000 already in use

**Solution:**
```bash
# Use a different port
python main.py server --port 8080
```

### Issue: Import errors even after installation

**Solution:**
```bash
# Make sure you're in the project root
cd /path/to/systemengineer

# Verify virtual environment
which python  # should show path to venv/bin/python

# Reinstall from scratch
deactivate
rm -rf venv
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## Platform-Specific Notes

### macOS

- Use `python3` instead of `python`
- May need to install Command Line Tools: `xcode-select --install`
- PlantUML via Homebrew is easiest

### Linux

- Usually works out of the box
- May need to install `python3-venv`: `sudo apt-get install python3-venv`
- Check firewall for port 8000

### Windows

- Use `venv\Scripts\activate` instead of `source venv/bin/activate`
- May need to enable script execution: `Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser`
- Use PowerShell or Command Prompt
- Path separators are `\` instead of `/`

## Post-Installation

After successful installation:

1. **Read the Quick Start**:
   ```bash
   cat QUICKSTART.md
   ```

2. **Try the examples**:
   ```bash
   python example.py
   ```

3. **Start the server**:
   ```bash
   python main.py server
   ```
   Visit: http://localhost:8000/docs

4. **Explore the code**:
   - Check `agents/` for agent implementations
   - Look at `workflows/` for LangGraph setup
   - Review `api/main.py` for API endpoints

## Environment Variables

All available environment variables in `.env`:

```env
# Required
ANTHROPIC_API_KEY=your_key_here

# Optional - Application
APP_ENV=development
APP_HOST=0.0.0.0
APP_PORT=8000

# Optional - Storage
STORAGE_PATH=./storage
DATABASE_URL=sqlite+aiosqlite:///./storage/system_engineering.db

# Optional - PlantUML
PLANTUML_JAR_PATH=/usr/local/bin/plantuml.jar
PLANTUML_SERVER_URL=http://www.plantuml.com/plantuml

# Optional - Logging
LOG_LEVEL=INFO
```

## Development Setup

For development with auto-reload:

```bash
# Install development dependencies
pip install pytest pytest-asyncio black mypy

# Run server with auto-reload
python main.py server --reload

# Format code
black .

# Run tests (when added)
pytest
```

## Docker Installation (Optional)

If you prefer Docker:

```dockerfile
# Create Dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

CMD ["python", "main.py", "server"]
```

Then:
```bash
docker build -t system-engineering-workflow .
docker run -p 8000:8000 -e ANTHROPIC_API_KEY=your_key system-engineering-workflow
```

## Next Steps

Once installed:

1. ✅ Read [QUICKSTART.md](QUICKSTART.md) for usage examples
2. ✅ Read [README.md](README.md) for full documentation
3. ✅ Check [PROJECT_SUMMARY.md](PROJECT_SUMMARY.md) for architecture overview
4. ✅ Run `python example.py` to see it in action
5. ✅ Visit http://localhost:8000/docs for API documentation

## Getting Help

If you're still stuck:

1. Check the logs: `cat system_engineering.log`
2. Run import test: `python test_import.py`
3. Verify Python version: `python3 --version`
4. Check virtual environment: `which python`
5. Review error messages carefully

## Success Checklist

- [ ] Python 3.9+ installed
- [ ] Virtual environment created and activated
- [ ] Dependencies installed (`pip list` shows all packages)
- [ ] `.env` file exists with API key
- [ ] Storage directories created
- [ ] Import test passes (`python test_import.py`)
- [ ] Help command works (`python main.py --help`)
- [ ] CLI test runs (`python main.py cli "test"`)
- [ ] Server starts (`python main.py server`)

When all boxes are checked, you're ready to go! 🚀
