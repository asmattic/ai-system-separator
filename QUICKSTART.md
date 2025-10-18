# Quick Start Guide - Local Stem Separation

This guide will get you up and running with AI-powered stem separation on your M1 Max MacBook in just a few minutes.

## What This Does

Separates music tracks into individual instrument stems:
- **4-stem mode**: Vocals, Drums, Bass, Other (faster, default)
- **6-stem mode**: Vocals, Drums, Bass, Guitar, Piano, Other (slower, more detailed)

Uses **Demucs**, the state-of-the-art AI model optimized for Apple Silicon.

## Installation

### 1. Run the setup script

```bash
./setup.sh
```

This will:
- Check for Python 3.9+ and ffmpeg
- Create a virtual environment
- Install all dependencies (including PyTorch with M1 GPU support)

### 2. Activate the environment

```bash
source venv/bin/activate
```

## Usage

### Basic Usage

Separate a song using the default (fast) tier:

```bash
python separate_stems.py song.mp3
```

Output will be in `song_separated/` with 4 stems:
```
song_separated/
├── vocals.wav
├── drums.wav
├── bass.wav
└── other.wav
```

### Quality Tiers

Choose the right balance of speed and quality:

**Fast ⚡ (Default)**
```bash
python separate_stems.py song.mp3 --tier fast
```
- Processing: ~30-60s for 4min song
- Best for: Quick previews, batch processing

**Medium ⚖️**
```bash
python separate_stems.py song.mp3 --tier medium
```
- Processing: ~60-90s for 4min song
- Best for: Balanced quality, professional use

**Slow 🎯 (Highest Quality)**
```bash
python separate_stems.py song.mp3 --tier slow
```
- Processing: ~2-3min for 4min song
- Outputs **6 stems** (adds guitar and piano!)
- Best for: Maximum quality, guitar/piano separation

### Advanced Usage

**Custom output directory**:
```bash
python separate_stems.py song.mp3 --output ./my_stems
```

**Different output format**:
```bash
python separate_stems.py song.mp3 --format flac
```

**Process multiple files**:
```bash
python separate_stems.py song1.mp3 song2.wav song3.flac
```

**JSON output** (for scripting):
```bash
python separate_stems.py song.mp3 --json
```

### All Options

```bash
python separate_stems.py --help
```

## Performance on M1 Max

Expected processing times (3-4 minute song):

- **4-stem model (htdemucs)**: ~30-60 seconds
- **6-stem model (htdemucs_6s)**: ~60-120 seconds

The script automatically uses your M1's GPU (Metal Performance Shaders) for acceleration.

## Supported Formats

**Input**: MP3, WAV, FLAC, M4A, OGG, and most common audio formats
**Output**: WAV (default), MP3, FLAC

## Troubleshooting

### "ffmpeg not found"
Install ffmpeg via Homebrew:
```bash
brew install ffmpeg
```

### "Module not found" errors
Make sure you've activated the virtual environment:
```bash
source venv/bin/activate
```

### Slow processing
First run downloads the AI model (~300MB), which takes a few minutes. Subsequent runs are much faster.

### Memory issues with large files
The M1 Max has plenty of RAM, but very long files (>10 minutes) may take longer. Consider splitting them first.

## Quality Analysis ⭐ NEW

The separator now includes **automatic quality analysis** that checks your separated stems and recommends tier upgrades when issues are detected.

After separation completes, you'll see:

```
✓ Separation complete!

🔍 Analyzing quality...
Quality Score: 85/100

Issues Found: 1
⚠️ [VOCALS] Possible instrumental bleed detected

💡 RECOMMENDATION: Try 'MEDIUM' tier for better quality
```

**What it detects:**
- Vocal bleed (instrumental in vocals)
- Clipping/distortion
- Excessive silence
- Spectral noise

**Disable if needed:**
```bash
python separate_stems.py song.mp3 --no-analysis
```

See `QUALITY_ANALYSIS_GUIDE.md` for complete details.

## What's Next?

Once you've tested the Python script, you can:

1. **Use it as-is** via command line for all your separation needs
2. **Follow quality recommendations** to get the best results
3. **Add the web interface** (see WEB_UI_SETUP.md)
4. **Batch process** entire music libraries with shell scripts

## Example Workflow

```bash
# Activate environment
source venv/bin/activate

# Separate vocals for karaoke
python separate_stems.py "my_song.mp3"

# Extract just the vocals file
open my_song_separated/vocals.wav

# Or extract instrumental (everything but vocals)
# The "other" stem contains instruments not in drums/bass
```

## Need Help?

- Check `CLAUDE.md` for architecture details
- See `separate_stems.py` for implementation
- The script has extensive error messages and progress output
