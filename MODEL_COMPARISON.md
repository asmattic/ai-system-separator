# Model Comparison Guide

This guide compares the different AI models available for stem separation to help you choose the best one for your needs.

## Available Models in This Project

### 1. Demucs (Standalone Script - **RECOMMENDED**)

**Implementation**: `separate_stems.py`

**Variants**:
- `htdemucs` - Hybrid Transformer Demucs (4 stems)
- `htdemucs_6s` - 6-stem version

**Pros**:
- 🏆 **Best quality** - State-of-the-art results
- ⚡ **M1-optimized** - Excellent performance on Apple Silicon
- 🎯 **Latest architecture** - Uses transformer models
- 🔧 **Well-maintained** - Active development by Meta/Facebook Research

**Cons**:
- 💾 Larger model size (~300MB download on first run)
- ⏱️ Slightly slower than Spleeter on CPU

**Use Cases**:
- High-quality vocal extraction for production
- Professional audio work
- When you want the best possible separation quality
- **Recommended for M1 Mac users**

---

### 2. Spleeter (Microservice Blueprint)

**Implementation**: `python-worker-script.py` (distributed architecture)

**Pros**:
- ⚡ Fast processing
- 🪶 Smaller model size
- 📦 Well-established (by Deezer)

**Cons**:
- 📉 Lower quality than Demucs
- 🔧 Less maintained (slower updates)
- ⚠️ More artifacts (vocal bleed, etc.)

**Use Cases**:
- Quick previews
- Batch processing where speed > quality
- Legacy systems

---

### 3. Open-Unmix (Microservice Blueprint)

**Implementation**: `python-worker-script.py` (distributed architecture)

**Pros**:
- 🎓 Academic-quality baseline
- 📖 Well-documented research

**Cons**:
- 📉 Lower quality than both Demucs and Spleeter
- ⏱️ Slower than Spleeter
- 🔍 Fewer stems (4 only)

**Use Cases**:
- Research purposes
- Educational projects
- When you need reproducible results

---

## Performance Comparison (M1 Max - 3 min song)

| Model | Processing Time | Quality | GPU Support | Stems |
|-------|----------------|---------|-------------|-------|
| **htdemucs** | ~30-60s | ⭐⭐⭐⭐⭐ | ✅ MPS | 4 |
| **htdemucs_6s** | ~60-120s | ⭐⭐⭐⭐⭐ | ✅ MPS | 6 |
| Spleeter | ~20-40s | ⭐⭐⭐ | ❌ CPU only | 2/4/5 |
| Open-Unmix | ~40-80s | ⭐⭐ | ⚠️ Limited | 4 |

## Quality Comparison

### Vocal Separation Quality
1. **htdemucs** - Cleanest vocals, minimal instrumental bleed
2. **Spleeter** - Good but noticeable artifacts on complex mixes
3. **Open-Unmix** - Basic separation, more bleed through

### Drum Separation Quality
1. **htdemucs** - Excellent transient preservation
2. **Spleeter** - Good for simple beats, struggles with complex fills
3. **Open-Unmix** - Basic drum extraction

### Bass Separation Quality
1. **htdemucs** - Clean low-end separation
2. **Spleeter** - Acceptable but can miss sub-bass
3. **Open-Unmix** - Struggles with bass-heavy tracks

## Recommended Model Selection

### For M1 Mac Local Use (This Project)
✅ **Use htdemucs** via `separate_stems.py`
- Best quality
- GPU accelerated (MPS)
- Active development
- Easy to use

### If You Need More Stems
✅ **Use htdemucs_6s** via `python separate_stems.py --model htdemucs_6s`
- Separates guitar and piano in addition to standard 4 stems
- Only ~2x slower than 4-stem model

### For Web Service Deployment
⚠️ **Consider the microservice architecture** with Spleeter or Demucs workers
- Horizontal scaling
- Better for handling multiple users
- Can switch between models per user preference

## Model Details

### Demucs Models

**htdemucs** (Hybrid Transformer Demucs v4):
- Architecture: Hybrid time-frequency CNN + Transformer
- Training: 150+ hours of music from MusDB-HQ
- Sample rate: 44.1kHz
- Output: 4 stems (vocals, drums, bass, other)

**htdemucs_6s**:
- Same architecture as htdemucs
- Extended training for 6-stem separation
- Output: 6 stems (vocals, drums, bass, other, guitar, piano)

### Why Demucs is Better

1. **Transformer Architecture**: Captures long-range dependencies in music better than pure CNNs
2. **Hybrid Approach**: Processes both time and frequency domains
3. **Better Training Data**: Trained on higher quality datasets
4. **Active Development**: Regular improvements and updates from Meta AI

## Audio Artifact Comparison

Common artifacts to watch for:

| Artifact Type | htdemucs | Spleeter | Open-Unmix |
|---------------|----------|----------|------------|
| Vocal bleed into instrumental | Rare | Common | Very Common |
| Metallic/robotic vocals | Very Rare | Occasional | Common |
| Phase cancellation | Minimal | Moderate | Noticeable |
| Reverb smearing | Minimal | Moderate | Significant |

## Recommendations by Use Case

### Karaoke / Vocal Removal
→ **htdemucs** - Cleanest instrumental tracks

### Remix / Production
→ **htdemucs_6s** - Access to individual instrument stems

### Learning an Instrument
→ **htdemucs** - Isolate the instrument you want to learn

### DJ Mixing / Acapellas
→ **htdemucs** - Highest quality vocal isolation

### Quick Previews
→ **Spleeter** - Fast enough for quick tests (if you set up the microservice)

### Batch Processing Large Libraries
→ **htdemucs** with GPU - Best quality/speed ratio on M1

## Getting Started

For this project (M1 Mac), start with:

```bash
# Setup (one time)
./setup.sh
source venv/bin/activate

# Try 4-stem separation
python separate_stems.py your_song.mp3

# Try 6-stem separation
python separate_stems.py your_song.mp3 --model htdemucs_6s

# Compare the results!
```

## Further Reading

- [Demucs GitHub](https://github.com/facebookresearch/demucs)
- [Spleeter GitHub](https://github.com/deezer/spleeter)
- [Open-Unmix Paper](https://sigsep.github.io/open-unmix/)
- [MusDB Dataset](https://sigsep.github.io/datasets/musdb.html)
