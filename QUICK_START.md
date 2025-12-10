# Quick Start Guide - New Features

## 🚀 30-Second Start

```bash
# 1. Activate virtual environment
source .venv/bin/activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Launch Gradio interface
python main.py gradio
```

That's it! Open http://localhost:7860 in your browser.

---

## 📋 What You Can Do Now

### 1. Generate OV-1 Diagrams
Type in the chat:
```
"Generate an OV-1 for a temperature monitoring system"
```

Download the `.puml` file and render at http://www.plantuml.com/plantuml

### 2. Convert SVG Files
Upload an `.svg` file and type:
```
"Convert this to Draw.io and PlantUML"
```

### 3. See Seasonal Backgrounds
The background automatically changes based on the current month!

### 4. Use Chat History (Optional)
```bash
# Setup PostgreSQL first
brew install postgresql@14
brew services start postgresql@14
createdb systemengineer

# Launch with history
python main.py gradio --with-history
```

---

## 🎯 Common Commands

```bash
# Basic interface
python main.py gradio

# With chat history
python main.py gradio --with-history

# With public link
python main.py gradio --share

# Custom port
python main.py gradio --port 8080

# Test OV-1 generation
python test_ov1_generation.py

# Generate new backgrounds
python create_seasonal_backgrounds.py
```

---

## 💡 Try These Examples

### Example 1: Simple OV-1
```
"Create an OV-1 for a warehouse management system"
```

### Example 2: Detailed OV-1
```
"Generate an OV-1 operational concept for a logistics system with:
- Warehouse operators
- Transport coordinators
- Integration with GPS tracking
- Real-time monitoring capability"
```

### Example 3: OV-2
```
"Create an OV-2 resource flow diagram for a supply chain system"
```

### Example 4: SV-1
```
"Generate an SV-1 system interface diagram"
```

---

## 📁 Key Files

- `gradio_interface.py` - Basic interface (no history)
- `gradio_interface_with_history.py` - Enhanced with history
- `agents/dodaf_generator.py` - OV-1/OV-2/SV-1 generation
- `background/` - Seasonal images (12 months)
- `storage/gradio_outputs/` - Your generated files

---

## 🐛 Troubleshooting

### "Module not found" error
```bash
source .venv/bin/activate
pip install -r requirements.txt
```

### PostgreSQL connection error
```bash
# Start PostgreSQL
brew services start postgresql@14

# Create database
createdb systemengineer

# Update .env
echo "POSTGRES_URL=postgresql+asyncpg://localhost/systemengineer" >> .env
```

### Background not showing
```bash
# Regenerate backgrounds
python create_seasonal_backgrounds.py
```

---

## 📚 Full Documentation

- **FEATURES_UPDATE.md** - Complete feature guide (17KB)
- **IMPLEMENTATION_SUMMARY.md** - Technical details
- **README.md** - Project overview
- **GRADIO_README.md** - Gradio-specific guide

---

## ✅ What's Working

- ✅ OV-1, OV-2, SV-1 generation
- ✅ SVG conversion
- ✅ Seasonal backgrounds (auto-rotating)
- ✅ Chat history (with PostgreSQL)
- ✅ File upload/download
- ✅ Document processing (PDF/DOCX)

---

**Questions?** Check `FEATURES_UPDATE.md` for detailed documentation!
