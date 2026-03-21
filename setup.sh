#!/bin/bash

# RecipeCup Instagram Automation - Setup Script

echo "=================================="
echo "RecipeCup Instagram Automation"
echo "Setup Script"
echo "=================================="
echo ""

# Check Python version
echo "Checking Python version..."
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "Found Python $python_version"

# Check if Python 3.11+
required_version="3.11"
if [ "$(printf '%s\n' "$required_version" "$python_version" | sort -V | head -n1)" != "$required_version" ]; then
    echo "❌ Error: Python 3.11+ required. Found $python_version"
    exit 1
fi

echo "✅ Python version OK"
echo ""

# Check FFmpeg
echo "Checking FFmpeg..."
if command -v ffmpeg &> /dev/null; then
    ffmpeg_version=$(ffmpeg -version 2>&1 | head -n1)
    echo "✅ FFmpeg found: $ffmpeg_version"
else
    echo "❌ FFmpeg not found"
    echo ""
    echo "Install FFmpeg:"
    echo "  macOS:   brew install ffmpeg"
    echo "  Ubuntu:  sudo apt install ffmpeg"
    echo "  Windows: Download from https://ffmpeg.org/download.html"
    exit 1
fi

echo ""

# Create virtual environment
echo "Creating virtual environment..."
if [ ! -d "venv" ]; then
    python3 -m venv venv
    echo "✅ Virtual environment created"
else
    echo "✅ Virtual environment already exists"
fi

echo ""

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "Installing dependencies..."
pip install --upgrade pip > /dev/null 2>&1
pip install -r requirements.txt

if [ $? -eq 0 ]; then
    echo "✅ Dependencies installed"
else
    echo "❌ Failed to install dependencies"
    exit 1
fi

echo ""

# Create .env if not exists
if [ ! -f ".env" ]; then
    echo "Creating .env file..."
    cp .env.example .env
    echo "✅ .env file created"
    echo ""
    echo "⚠️  IMPORTANT: Edit .env with your API keys"
    echo "   Required:"
    echo "     - OPENAI_API_KEY"
    echo "     - BHASHINI_API_KEY (FREE from bhashini.gov.in)"
    echo "     - KLING_API_KEY or RUNWAY_API_KEY"
else
    echo "✅ .env file already exists"
fi

echo ""

# Create output directories
echo "Creating output directories..."
mkdir -p output/videos
mkdir -p output/audio
mkdir -p output/reels
mkdir -p output/results
mkdir -p logs
echo "✅ Output directories created"

echo ""

# Run demo
echo "Running demo (no API calls)..."
python demo.py

echo ""
echo "=================================="
echo "Setup Complete!"
echo "=================================="
echo ""
echo "Next steps:"
echo "  1. Edit .env with your API keys"
echo "  2. Run: python orchestrator.py --city delhi --language hindi"
echo "  3. Check output/reels/ for generated video"
echo ""
echo "Documentation:"
echo "  - QUICKSTART.md - 15-minute setup guide"
echo "  - PROJECT_SUMMARY.md - Complete overview"
echo "  - FINAL_ARCHITECTURE.md - Technical details"
echo ""
echo "Cost: $0.146 per reel, $1.75/month for 12 reels"
echo ""
