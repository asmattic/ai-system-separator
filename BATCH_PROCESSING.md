# Batch Processing Guide

Process multiple audio files efficiently with automatic progress tracking and quality reports.

## Overview

The batch processing system allows you to:
- ✅ Process entire directories of music files
- ✅ Track progress across all files
- ✅ Skip already-processed files
- ✅ Generate CSV/JSON reports
- ✅ Get aggregate quality statistics

## Quick Start

### Process Directory

```bash
# Activate environment
source venv/bin/activate

# Process all MP3s in a directory (fast tier)
python batch_processor.py music/*.mp3

# Process recursively
python batch_processor.py --directory ./music --pattern "**/*.mp3"
```

### With Options

```bash
# Use medium tier with CSV report
python batch_processor.py music/*.mp3 --tier medium --csv results.csv

# Use slow tier, custom output, skip quality analysis
python batch_processor.py music/*.mp3 --tier slow --output ./stems --no-analysis
```

## Features

### 1. Automatic Progress Tracking

Shows progress for each file:
```
[1/10] Processing: song1.mp3
✓ Separation complete!
Quality Score: 88/100

[2/10] Processing: song2.mp3
...
```

With `tqdm` installed (recommended):
```bash
pip install tqdm
python batch_processor.py music/*.mp3 --quiet
```

Shows nice progress bar:
```
Processing: 45%|████▌     | 9/20 [05:23<06:34, 1.98s/it]
```

### 2. Skip Already Processed

By default, skips files that already have output directories:

```bash
# First run: processes all 50 files
python batch_processor.py music/*.mp3

# Second run: skips the 50 already done, processes 0
python batch_processor.py music/*.mp3

# Force reprocess
python batch_processor.py music/*.mp3 --no-skip
```

### 3. Quality Reports

Generates summary statistics:

```
Batch Processing Complete!
============================================================

Files Processed: 45/50
  Skipped (already processed): 5
  Failed: 0

Total Time: 2847.3s
Average Time per File: 63.3s

Average Quality Score: 84.2/100
Total Issues Found: 67

💡 12 files could benefit from a higher tier
```

### 4. Export Results

Export to CSV for analysis:

```bash
python batch_processor.py music/*.mp3 --csv batch_results.csv
```

CSV includes:
- Input filename and path
- Output directory
- Processing status
- Tier used
- Quality score
- Processing time
- Issues found
- Recommended tier upgrade
- Error messages (if failed)

Export to JSON:

```bash
python batch_processor.py music/*.mp3 --json batch_results.json
```

JSON includes all CSV data plus batch summary statistics.

## Usage Examples

### Example 1: Quick Preview of Music Library

```bash
# Fast tier, minimal output
python batch_processor.py ~/Music/**/*.mp3 --tier fast --quiet
```

**Use case:** Quickly separate entire library for previewing stems.

---

### Example 2: High-Quality Production Batch

```bash
# Slow tier with detailed reports
python batch_processor.py projects/album/*.wav \
  --tier slow \
  --output ./album_stems \
  --csv album_report.csv
```

**Use case:** Process album for professional production work.

---

### Example 3: Find Problem Files

```bash
# Process with quality analysis
python batch_processor.py music/*.mp3 --tier fast --csv results.csv

# Open results.csv and filter by:
# - quality_score < 70 (poor quality)
# - recommended_tier != None (needs upgrade)
```

**Use case:** Identify which files need re-processing with higher tier.

---

### Example 4: Re-process Only Problem Files

```bash
# First pass: fast tier
python batch_processor.py music/*.mp3 --tier fast --csv fast_results.csv

# Identify problem files from CSV
# Re-process only those with medium tier
python batch_processor.py \
  music/problem_song1.mp3 \
  music/problem_song2.mp3 \
  --tier medium \
  --csv medium_results.csv
```

**Use case:** Optimize processing time by using higher tiers only where needed.

## Command Reference

### Basic Usage

```bash
python batch_processor.py [files...] [options]
```

### Options

**Input:**
- `files` - List of audio files to process
- `--directory DIR` / `-d DIR` - Process all audio in directory
- `--pattern PATTERN` / `-p PATTERN` - Glob pattern (default: `*`)

**Processing:**
- `--tier {fast,medium,slow}` / `-t` - Quality tier (default: fast)
- `--output DIR` / `-o DIR` - Base output directory
- `--no-analysis` - Skip quality analysis (faster)

**Behavior:**
- `--skip-existing` - Skip already processed files (default: true)
- `--no-skip` - Force reprocess all files

**Output:**
- `--csv FILE` - Export results to CSV
- `--json FILE` - Export results to JSON
- `--quiet` / `-q` - Minimal output (requires tqdm)

## Performance Tips

### 1. Use Fast Tier First

Start with fast tier to get quick results, then selectively upgrade:

```bash
# Step 1: Fast tier for all
python batch_processor.py music/*.mp3 --tier fast --csv fast.csv

# Step 2: Check CSV, re-process poor quality with medium
# (manually select files or use script)
```

### 2. Skip Quality Analysis for Speed

If you don't need quality reports:

```bash
python batch_processor.py music/*.mp3 --no-analysis
```

Saves ~2-5 seconds per file.

### 3. Process in Chunks

For very large batches, process in chunks:

```bash
# Day 1: A-M
python batch_processor.py music/[A-M]*.mp3 --csv day1.csv

# Day 2: N-Z
python batch_processor.py music/[N-Z]*.mp3 --csv day2.csv
```

## CSV Report Format

Example `results.csv`:

| input_file | status | tier | quality_score | processing_time_sec | issues_found | recommended_tier |
|------------|--------|------|---------------|---------------------|--------------|------------------|
| song1.mp3 | completed | fast | 88.5 | 45.2 | 1 | None |
| song2.mp3 | completed | fast | 72.0 | 52.1 | 3 | medium |
| song3.mp3 | failed | fast | N/A | 12.3 | 0 | None |

Use in Excel/Google Sheets for:
- Sorting by quality score
- Filtering failed files
- Finding upgrade candidates
- Calculating statistics

## Integration with Quality Analysis

Each file gets full quality analysis (unless `--no-analysis`):

```
Processing: song.mp3
✓ Separation complete!

🔍 Analyzing quality...
Quality Score: 75/100
⚠️ [VOCALS] Possible bleed detected
💡 RECOMMENDATION: Try 'MEDIUM' tier
```

This info is captured in the CSV/JSON reports.

## Troubleshooting

### "No audio files found"

Check your path and pattern:

```bash
# Correct
python batch_processor.py music/*.mp3  # Shell expands wildcard

# OR
python batch_processor.py --directory music --pattern "*.mp3"

# Wrong
python batch_processor.py "music/*.mp3"  # Quoted, shell doesn't expand
```

### Progress bar not showing

Install tqdm:

```bash
pip install tqdm
python batch_processor.py music/*.mp3 --quiet
```

### Files being skipped unexpectedly

The script skips files with existing output directories. To force reprocess:

```bash
python batch_processor.py music/*.mp3 --no-skip
```

Or delete the output directories first.

## Next Steps

After batch processing:

1. **Review CSV report** - Identify quality issues
2. **Re-process with higher tiers** - For files that need it
3. **Run benchmark** - Test tiers on representative songs (see BENCHMARKING_GUIDE.md)
4. **Automate workflows** - Use batch processing in scripts

## See Also

- `QUALITY_ANALYSIS_GUIDE.md` - Understanding quality reports
- `BENCHMARKING_GUIDE.md` - Testing tiers across genres
- `TIER_SYSTEM_SUMMARY.md` - Choosing the right tier
