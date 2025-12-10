#!/bin/bash

# System Engineering Workflow Setup Script

set -e  # Exit on error

echo "=========================================="
echo "System Engineering Workflow Setup"
echo "=========================================="
echo ""

# Check Python version
echo "Checking Python version..."
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "Found Python $python_version"

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo ""
    echo "Creating virtual environment..."
    python3 -m venv venv
    echo "✓ Virtual environment created"
else
    echo "✓ Virtual environment already exists"
fi

# Activate virtual environment
echo ""
echo "Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo ""
echo "Upgrading pip..."
pip install --upgrade pip

# Install dependencies
echo ""
echo "Installing dependencies..."
pip install -r requirements.txt

# Create .env file if it doesn't exist
if [ ! -f ".env" ]; then
    echo ""
    echo "Creating .env file from template..."
    cp .env.example .env
    echo "✓ .env file created"
    echo ""
    echo "⚠️  IMPORTANT: Edit .env and add your ANTHROPIC_API_KEY"
else
    echo "✓ .env file already exists"
fi

# Create storage directories
echo ""
echo "Creating storage directories..."
mkdir -p storage/requirements storage/diagrams storage/analysis
echo "✓ Storage directories created"

# Test imports
echo ""
echo "Testing installation..."
python3 test_import.py

echo ""
echo "=========================================="
echo "Setup Complete!"
echo "=========================================="
echo ""
echo "Next steps:"
echo "  1. Edit .env and add your ANTHROPIC_API_KEY"
echo "  2. Activate virtual environment: source venv/bin/activate"
echo "  3. Run a test: python main.py cli 'Design a simple system'"
echo "  4. Start server: python main.py server"
echo ""
echo "For more info, see:"
echo "  - QUICKSTART.md"
echo "  - README.md"
echo ""
