# Benchmarking Guide

Test all quality tiers across different music genres to find the best tier for each style.

## Overview

The benchmarking system helps you:
- ✅ Test all 3 tiers on the same songs
- ✅ Compare quality across genres
- ✅ Get data-driven tier recommendations
- ✅ Generate comprehensive reports

## Quick Start

### 1. Setup Benchmark

```bash
# Interactive setup
python benchmark.py --setup
```

You'll be prompted to add songs:

```
Song details:
  File path: music/rock/metal_song.mp3
  Title [metal_song]: Heavy Metal Track
  Artist: Band Name
  Genre (e.g., rock, pop, jazz): rock
  Notes (optional): Distorted guitars, good test for bleed
  ✓ Added: Heavy Metal Track (rock)
```

Press Ctrl+C when done. Creates `benchmark_config.json`.

### 2. Run Benchmark

```bash
# Test all tiers on all songs
python benchmark.py --run
```

This will:
- Process each song with fast, medium, and slow tiers
- Analyze quality for each
- Track processing times
- Detect issues (bleed, clipping, etc.)

### 3. Generate Report

```bash
# Create Markdown report
python benchmark.py --run --report benchmark_report.md
```

## Manual Configuration

Instead of interactive setup, create `benchmark_config.json` manually:

```json
{
  "version": "1.0",
  "songs": [
    {
      "path": "music/rock/song1.mp3",
      "title": "Rock Song",
      "artist": "Artist",
      "genre": "rock",
      "notes": "Guitar-heavy"
    },
    {
      "path": "music/pop/song2.mp3",
      "title": "Pop Song",
      "artist": "Artist",
      "genre": "pop",
      "notes": "Clean production"
    }
  ]
}
```

See `benchmark_config.example.json` for a complete example.

## What Gets Tested

For each song, the benchmark:

1. **Separates with each tier**
   - Fast (htdemucs)
   - Medium (htdemucs_ft)
   - Slow (htdemucs_6s)

2. **Measures quality**
   - Overall quality score (0-100)
   - Number of issues found
   - Specific artifacts (bleed, clipping)

3. **Records performance**
   - Processing time per tier
   - Recommended tier upgrades

4. **Compares results**
   - Best tier for each genre
   - Quality improvement: fast → medium → slow

## Report Format

The generated Markdown report includes:

### Overall Results

```markdown
**Average Quality:** 85.3/100
**Average Processing Time:** 72.4s
```

### Tier Comparison

| Tier | Avg Quality | Avg Time (s) | Vocal Bleed | Clipping |
|------|-------------|--------------|-------------|----------|
| Fast | 82.5/100 | 45.2 | 8 | 3 |
| Medium | 87.1/100 | 68.4 | 3 | 1 |
| Slow | 91.8/100 | 112.7 | 1 | 0 |

### Genre Analysis

| Genre | Songs | Avg Quality | Best Tier | Best Quality |
|-------|-------|-------------|-----------|--------------|
| Rock | 4 | 84.2/100 | slow | 90.5/100 |
| Pop | 3 | 88.7/100 | medium | 90.1/100 |
| Jazz | 2 | 86.3/100 | slow | 92.0/100 |
| Electronic | 3 | 83.9/100 | fast | 85.2/100 |

### Recommendations

- **Rock**: Use `slow` tier for best results
- **Pop**: Use `medium` tier for best results
- **Jazz**: Use `slow` tier for best results
- **Electronic**: Use `fast` tier for best results

## Usage Examples

### Example 1: Quick Genre Test

```bash
# Setup with 2-3 songs per genre
python benchmark.py --setup

# Run benchmark
python benchmark.py --run --report quick_test.md
```

**Songs needed:** 10-15 total (2-3 per genre)
**Time:** ~30-60 minutes
**Result:** Know which tier works best for each genre

---

### Example 2: Comprehensive Analysis

```bash
# Setup with 5+ songs per genre
python benchmark.py --setup

# Run all tiers
python benchmark.py --run --report comprehensive.md
```

**Songs needed:** 20-30 total
**Time:** 1-2 hours
**Result:** Detailed quality metrics per genre

---

### Example 3: Test Specific Tiers

```bash
# Only test fast and medium (skip slow)
python benchmark.py --run --tiers fast medium
```

**Use case:** Quick comparison to decide if medium is worth the extra time.

---

### Example 4: Genre-Specific Test

Edit `benchmark_config.json` to include only rock songs:

```json
{
  "songs": [
    {"path": "rock1.mp3", "genre": "rock", ...},
    {"path": "rock2.mp3", "genre": "rock", ...},
    {"path": "rock3.mp3", "genre": "rock", ...}
  ]
}
```

```bash
python benchmark.py --run --report rock_test.md
```

**Use case:** Deep dive into one genre.

## Recommended Benchmark Sets

### Minimal (Quick Validation)

**Goal:** Quick tier comparison
**Songs:** 9 total (3 genres × 3 songs)
**Genres:** rock, pop, electronic
**Time:** ~30 minutes

### Standard (Good Coverage)

**Goal:** Cover main genres
**Songs:** 15 total (5 genres × 3 songs)
**Genres:** rock, pop, jazz, electronic, acoustic
**Time:** ~60 minutes

### Comprehensive (Full Analysis)

**Goal:** Detailed genre analysis
**Songs:** 25+ total (5+ genres × 5 songs)
**Genres:** rock, pop, jazz, electronic, acoustic, classical, hip-hop, etc.
**Time:** 2+ hours

## Choosing Test Songs

### Good Test Songs

✅ **Variety within genre**
- Mix of simple and complex arrangements
- Different production styles
- Various tempos and dynamics

✅ **Clear genre classification**
- Unambiguous genre assignment
- Representative of genre characteristics

✅ **Consistent quality**
- Well-recorded source files
- No pre-existing artifacts
- Similar audio quality across songs

### Songs to Avoid

❌ **Edge cases**
- Extremely lo-fi recordings
- Experimental/noise music
- Mashups of multiple genres

❌ **Poor source quality**
- Heavily compressed files
- YouTube rips with artifacts
- Files with existing separation attempts

## Interpreting Results

### Quality Scores

- **90-100**: Excellent separation, minimal issues
- **80-89**: Good separation, minor artifacts
- **70-79**: Acceptable, but consider higher tier
- **<70**: Poor separation, definitely upgrade tier

### Tier Recommendations

**If Fast tier scores 85+:**
→ Fast tier is sufficient for this genre

**If Medium tier scores 90+ (Fast < 85):**
→ Medium tier provides good quality improvement

**If Slow tier scores 90+ (Fast/Medium < 85):**
→ Slow tier necessary for this genre

**If all tiers score <80:**
→ This genre is challenging for AI separation
→ Slow tier is best option, but still not perfect

### Genre Patterns

**Common findings:**

- **Electronic/Pop**: Fast tier often sufficient (clean production)
- **Rock/Metal**: Medium or slow tier needed (guitar bleed)
- **Jazz/Classical**: Slow tier recommended (complex arrangements)
- **Acoustic**: Medium tier balances quality and speed
- **Hip-Hop**: Fast or medium tier (depends on complexity)

## Command Reference

### Setup

```bash
python benchmark.py --setup [--config FILE]
```

**Options:**
- `--config FILE` - Config file path (default: benchmark_config.json)

### Run Benchmark

```bash
python benchmark.py --run [OPTIONS]
```

**Options:**
- `--tiers {fast,medium,slow}` - Tiers to test (default: all)
- `--config FILE` - Config file to use
- `--output DIR` - Output directory for stems (default: benchmark_results)
- `--report FILE` - Generate Markdown report

### Generate Report Only

```bash
python benchmark.py --report FILE [--config FILE]
```

Generates report from previously run benchmark.

## Output Files

After running benchmark, you'll have:

```
benchmark_results/
├── song1_fast/
│   ├── vocals.wav
│   ├── drums.wav
│   ├── bass.wav
│   └── other.wav
├── song1_medium/
│   └── [stems...]
├── song1_slow/
│   └── [stems...6 files]
├── song2_fast/
│   └── [stems...]
...
```

Plus:
- `benchmark_config.json` - Your test configuration
- `benchmark_report.md` - Generated report (if requested)

## Advanced Usage

### Comparing Individual Songs

After benchmark, compare the same song across tiers:

```bash
# Listen to vocals from each tier
open benchmark_results/song1_fast/vocals.wav
open benchmark_results/song1_medium/vocals.wav
open benchmark_results/song1_slow/vocals.wav
```

### Statistical Analysis

Export to CSV for deeper analysis:

```python
import json

with open('benchmark_config.json') as f:
    data = json.load(f)

# Analyze in pandas, create charts, etc.
```

### Automation

Create a script to automatically run benchmarks:

```bash
#!/bin/bash
# Weekly benchmark

# Run benchmark
python benchmark.py --run --report weekly_$(date +%Y%m%d).md

# Email report (example)
mail -s "Benchmark Results" you@email.com < weekly_*.md
```

## Performance Expectations

### Processing Time (M1 Max)

Per 3-4 minute song:

- **Fast tier**: ~30-60s
- **Medium tier**: ~60-90s
- **Slow tier**: ~120-180s

### Benchmark Duration

Total time = (songs × 3 tiers × avg_time)

Examples:
- 10 songs: ~20-40 minutes
- 20 songs: ~40-80 minutes
- 30 songs: ~60-120 minutes

## Tips for Best Results

### 1. Start Small

Begin with 3-5 songs to test the system:

```bash
# Quick test
python benchmark.py --setup  # Add 5 songs
python benchmark.py --run --tiers fast medium  # Skip slow initially
```

### 2. Focus on Your Genres

Only benchmark genres you actually work with:

```bash
# If you only do rock and metal
python benchmark.py --setup  # Add 10 rock/metal songs
python benchmark.py --run --report rock_metal.md
```

### 3. Update Over Time

Re-run benchmarks periodically as models improve:

```bash
# Version 1 (current)
python benchmark.py --run --report v1_results.md

# Version 2 (future update)
python benchmark.py --run --report v2_results.md

# Compare improvements
diff v1_results.md v2_results.md
```

## Troubleshooting

### "No songs in benchmark"

Run `--setup` first or create `benchmark_config.json` manually.

### Benchmark taking too long

- Reduce number of songs
- Test fewer tiers: `--tiers fast medium`
- Skip quality analysis (not recommended)

### Different results on re-run

AI models have some variability. Small score differences (<5 points) are normal.

## See Also

- `BATCH_PROCESSING.md` - Process multiple files
- `QUALITY_ANALYSIS_GUIDE.md` - Understanding quality scores
- `TIER_SYSTEM_SUMMARY.md` - Tier details
- `benchmark_config.example.json` - Example configuration
