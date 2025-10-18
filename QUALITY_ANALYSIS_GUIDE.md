# Quality Analysis Guide

## Overview

The AI Stem Separator now includes **automatic quality analysis** that:
- ✅ Detects common separation artifacts
- ✅ Analyzes each stem for quality issues
- ✅ Recommends tier upgrades when problems are found
- ✅ Provides detailed metrics and explanations

## How It Works

After separation completes, the quality analyzer:

1. **Analyzes Each Stem** for:
   - Excessive silence (poor separation)
   - Clipping/distortion
   - Energy levels
   - Spectral quality (noise)

2. **Cross-Stem Analysis**:
   - Vocal bleed detection
   - Instrumental leakage
   - Frequency balance

3. **Generates Report** with:
   - Overall quality score (0-100)
   - Specific issues found
   - Tier upgrade recommendations

## Usage

### Automatic (Default)

Quality analysis runs automatically:

```bash
python separate_stems.py song.mp3 --tier fast
```

Output includes quality report:
```
✓ Separation complete!

🔍 Analyzing quality...
============================================================
Quality Analysis Report
============================================================
Tier Used: FAST
Overall Quality Score: 85.0/100

Issues Found: 2
------------------------------------------------------------
⚠️ [VOCALS] Possible instrumental bleed detected
ℹ️ [DRUMS] Stem has moderate spectral noise

============================================================
💡 RECOMMENDATION: Try 'MEDIUM' tier for better quality
============================================================
```

### Disable Analysis

Skip analysis for faster processing:

```bash
python separate_stems.py song.mp3 --no-analysis
```

### Standalone Analysis

Analyze existing stems:

```bash
python quality_analyzer.py ./song_separated/ fast
```

## Quality Issues Detected

### 1. Excessive Silence ⚠️
**What it means:** Stem is very quiet or empty
**Likely cause:** Poor separation, instrument not present
**Action:** Normal for some stems (e.g., no drums in ballad)

**Example:**
```
⚠️ [VOCALS] Stem 'vocals' is very quiet (-65.2 dB).
   May indicate poor separation or missing content.
```

### 2. Clipping ⚠️
**What it means:** Audio signal exceeds maximum amplitude
**Likely cause:** Separation algorithm artifacts
**Action:** Try higher quality tier

**Example:**
```
⚠️ [DRUMS] Clipping detected (0.85% of samples).
   This may cause distortion.
```

### 3. Vocal Bleed ⚠️
**What it means:** Instrumental content leaked into vocals (or vice versa)
**Likely cause:** Complex mixing, overlapping frequencies
**Action:** **Definitely try higher tier**

**Example:**
```
⚠️ [VOCALS] Possible instrumental bleed detected.
   Unusual low-frequency content. Consider higher quality tier.
```

### 4. High Noise Floor ℹ️
**What it means:** Stem has noisy character
**Likely cause:** Separation artifacts, reverb remnants
**Action:** Usually minor, but higher tier may help

**Example:**
```
ℹ️ [OTHER] Stem may have noisy character (spectral flatness: 0.85)
```

## Quality Score Interpretation

| Score | Meaning | Action |
|-------|---------|--------|
| 90-100 | Excellent | No issues, tier is appropriate |
| 70-89 | Good | Minor issues, consider upgrade if critical |
| 50-69 | Fair | Multiple issues, **recommend upgrade** |
| < 50 | Poor | Significant problems, **use higher tier** |

## Tier Upgrade Recommendations

The analyzer recommends upgrades based on:

1. **Quality Score < 70** → Upgrade one tier
2. **Vocal Bleed Detected** → Upgrade one tier
3. **Multiple Warnings** on Fast tier → Try Medium
4. **Already on Slow tier** → No upgrade possible (best available)

### Example Flow

```bash
# First attempt: Fast tier
python separate_stems.py song.mp3 --tier fast

# Output shows:
# Quality Score: 65/100
# ⚠️ Vocal bleed detected
# 💡 RECOMMENDATION: Try 'MEDIUM' tier

# Re-run with recommended tier
python separate_stems.py song.mp3 --tier medium

# Output shows:
# Quality Score: 88/100
# ✅ No quality issues detected!
```

## Detailed Metrics

Use verbose mode to see all metrics:

```bash
python separate_stems.py song.mp3 --tier fast
```

Shows metrics like:
- `vocals_rms_db`: Overall energy level
- `drums_max_amplitude`: Peak amplitude
- `vocals_spectral_flatness`: Noise characteristic
- `vocal_high_low_ratio`: Frequency balance

## Technical Details

### Metrics Calculated

**Per Stem:**
- RMS Energy (dB)
- Peak Amplitude
- Clipping Ratio
- Spectral Flatness

**Cross-Stem:**
- Vocal High/Low Frequency Ratio (bleed detection)
- Energy distribution comparison

### Thresholds

```python
THRESHOLDS = {
    'vocal_bleed_db': -20.0,      # Bleed detection threshold
    'silence_threshold': -60.0,    # Silence detection
    'clipping_threshold': 0.99,    # Amplitude for clipping
    'min_energy_db': -80.0,        # Minimum expected energy
    'spectral_flatness': 0.8,      # Noise threshold
}
```

These are tuned for general music but can be adjusted in `quality_analyzer.py`.

## When to Ignore Warnings

### Normal Warnings

Some warnings are expected and don't require action:

1. **"Stem is very quiet"** for:
   - Acapella (no drums/bass/other)
   - Instrumental (no vocals)
   - Simple arrangements (missing instruments)

2. **"High noise floor"** for:
   - Live recordings
   - Heavily reverbed tracks
   - Lo-fi music

3. **"Low energy"** for:
   - Quiet passages
   - Minimalist arrangements
   - Ambient music

### When to Act

Take warnings seriously if:
- **Vocal bleed** detected (always worth upgrading)
- **Multiple warnings** on the same stem
- **Quality score** < 70
- **You hear** obvious artifacts in the output

## Integration with Web UI

Quality analysis integrates seamlessly with the web UI:

```typescript
// After separation completes
const report = result.quality_report;

if (report.recommended_tier) {
  showNotification(
    `Quality could be improved! Try ${report.recommended_tier} tier`,
    'warning'
  );
}
```

## Performance Impact

Quality analysis adds minimal overhead:

| Song Length | Analysis Time |
|-------------|---------------|
| 3 minutes   | ~2-3 seconds  |
| 5 minutes   | ~3-5 seconds  |
| 10 minutes  | ~5-8 seconds  |

Disable with `--no-analysis` if processing speed is critical.

## Examples

### Example 1: Clean Separation (No Issues)

```bash
python separate_stems.py pop_song.mp3 --tier medium
```

Output:
```
Quality Score: 95/100
✅ No quality issues detected!
```

**Action:** None needed, separation is excellent.

---

### Example 2: Minor Warnings

```bash
python separate_stems.py rock_song.mp3 --tier fast
```

Output:
```
Quality Score: 82/100
ℹ️ [DRUMS] High noise floor detected
ℹ️ [OTHER] Spectral flatness high
```

**Action:** Optional upgrade to medium if quality is critical.

---

### Example 3: Vocal Bleed (Upgrade Recommended)

```bash
python separate_stems.py complex_mix.mp3 --tier fast
```

Output:
```
Quality Score: 68/100
⚠️ [VOCALS] Possible instrumental bleed
⚠️ [BASS] Clipping detected
💡 RECOMMENDATION: Try 'MEDIUM' tier
```

**Action:** Re-run with medium tier:
```bash
python separate_stems.py complex_mix.mp3 --tier medium
```

---

### Example 4: Already Using Best Tier

```bash
python separate_stems.py difficult_track.mp3 --tier slow
```

Output:
```
Quality Score: 75/100
⚠️ [VOCALS] Some bleed detected
```

**Action:** None available (already using highest quality tier). This may be the best possible separation for this track.

## Comparison: With vs Without Analysis

### Without Analysis (--no-analysis)
```
✓ Separation complete!
  Output directory: song_separated
```

**Pros:**
- Slightly faster
- Less verbose output

**Cons:**
- No quality feedback
- No tier recommendations
- May miss issues

### With Analysis (Default)
```
✓ Separation complete!

🔍 Analyzing quality...
Quality Score: 85/100
✅ No issues found!
```

**Pros:**
- Automatic quality check
- Smart tier recommendations
- Catch problems early

**Cons:**
- +2-5 seconds processing
- More verbose output

**Recommendation:** Keep analysis enabled (default) unless processing hundreds of files where speed is critical.

## Summary

Quality analysis is a powerful feature that:

1. ✅ **Automatically detects** separation issues
2. ✅ **Recommends upgrades** when quality is poor
3. ✅ **Provides insights** into stem characteristics
4. ✅ **Saves time** by catching problems immediately

Use it to make informed decisions about which tier to use and when to re-process files for better quality.
