#!/bin/bash

# Setup script for Google History Retrieval Tools

echo "=========================================="
echo "Google History Retrieval - Setup"
echo "=========================================="
echo ""

# Check Python version
echo "Checking Python version..."
python3 --version

if [ $? -ne 0 ]; then
    echo "❌ Error: Python 3 is not installed"
    echo "Please install Python 3.7 or higher"
    exit 1
fi

echo "✓ Python 3 detected"
echo ""

# Check if pip is installed
echo "Checking pip..."
python3 -m pip --version

if [ $? -ne 0 ]; then
    echo "❌ Error: pip is not installed"
    echo "Please install pip"
    exit 1
fi

echo "✓ pip detected"
echo ""

# Install dependencies
echo "Installing Python dependencies..."
python3 -m pip install -r requirements.txt

if [ $? -ne 0 ]; then
    echo "❌ Error: Failed to install dependencies"
    exit 1
fi

echo "✓ Dependencies installed successfully"
echo ""

# Make scripts executable
echo "Making scripts executable..."
chmod +x google_history_oauth.py
chmod +x chrome_history_reader.py
chmod +x analyze_history.py

echo "✓ Scripts are now executable"
echo ""

echo "=========================================="
echo "✓ Setup Complete!"
echo "=========================================="
echo ""
echo "Next steps:"
echo ""
echo "1. Quick start (recommended):"
echo "   python3 chrome_history_reader.py"
echo ""
echo "2. For OAuth approach:"
echo "   - Follow setup instructions in GOOGLE_HISTORY_README.md"
echo "   - Download client_secret.json from Google Cloud Console"
echo "   - Run: python3 google_history_oauth.py"
echo ""
echo "3. Analyze your history:"
echo "   python3 analyze_history.py report"
echo ""
echo "For detailed instructions, see GOOGLE_HISTORY_README.md"
echo ""
