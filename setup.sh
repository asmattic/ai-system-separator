#!/bin/bash
# Setup script for AI Stem Separation on Apple Silicon (M1/M2/M3)

set -e  # Exit on error

echo "🎵 AI Stem Separation - Setup Script"
echo "===================================="
echo ""

# Check if running on macOS
if [[ "$OSTYPE" != "darwin"* ]]; then
    echo "⚠ Warning: This script is optimized for macOS (Apple Silicon)"
    echo "  It will still work on other platforms, but performance may vary."
    echo ""
fi

# Check Python version
echo "📋 Checking Python version..."
if command -v python3 &> /dev/null; then
    PYTHON_VERSION=$(python3 --version | cut -d ' ' -f 2)
    echo "  ✓ Python $PYTHON_VERSION found"
else
    echo "  ✗ Python 3 not found. Please install Python 3.9 or later."
    exit 1
fi

# Check if ffmpeg is installed
echo ""
echo "📋 Checking for ffmpeg..."
if command -v ffmpeg &> /dev/null; then
    FFMPEG_VERSION=$(ffmpeg -version | head -n 1 | cut -d ' ' -f 3)
    echo "  ✓ ffmpeg $FFMPEG_VERSION found"
else
    echo "  ✗ ffmpeg not found. Installing via Homebrew..."
    if command -v brew &> /dev/null; then
        brew install ffmpeg
        echo "  ✓ ffmpeg installed"
    else
        echo "  ✗ Homebrew not found. Please install ffmpeg manually:"
        echo "    https://ffmpeg.org/download.html"
        echo "  Or install Homebrew and run this script again:"
        echo "    /bin/bash -c \"\$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)\""
        exit 1
    fi
fi

# Create virtual environment
echo ""
echo "🐍 Setting up Python virtual environment..."
if [ ! -d "venv" ]; then
    python3 -m venv venv
    echo "  ✓ Virtual environment created"
else
    echo "  ✓ Virtual environment already exists"
fi

# Activate virtual environment
echo ""
echo "📦 Installing Python dependencies..."
source venv/bin/activate

# Upgrade pip
pip install --upgrade pip

# Install dependencies
pip install -r requirements.txt

echo ""
echo "✅ Setup complete!"
echo ""
echo "To use the stem separator:"
echo "  1. Activate the virtual environment:"
echo "     source venv/bin/activate"
echo ""
echo "  2. Run the separator:"
echo "     python separate_stems.py your_song.mp3"
echo ""
echo "Examples:"
echo "  # 4-stem separation (vocals, drums, bass, other)"
echo "  python separate_stems.py song.mp3"
echo ""
echo "  # 6-stem separation (includes guitar, piano)"
echo "  python separate_stems.py song.mp3 --model htdemucs_6s"
echo ""
echo "  # Custom output directory"
echo "  python separate_stems.py song.mp3 --output ./my_stems"
echo ""
echo "Run 'python separate_stems.py --help' for all options."
