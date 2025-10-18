#!/bin/bash
# Demo script to showcase all three quality tiers
# This will separate the same test audio file using all three tiers for comparison

set -e

echo "🎵 AI Stem Separator - Tier Comparison Demo"
echo "==========================================="
echo ""
echo "This demo will process the same test audio file using all three tiers:"
echo "  ⚡ FAST   - Quick processing, 4 stems"
echo "  ⚖️  MEDIUM - Balanced quality, 4 stems (fine-tuned)"
echo "  🎯 SLOW   - Best quality, 6 stems (includes guitar & piano)"
echo ""

# Ensure virtual environment is activated
if [ -z "$VIRTUAL_ENV" ]; then
    echo "Activating virtual environment..."
    source venv/bin/activate
fi

# Check if test audio exists
if [ ! -f "test_audio.wav" ]; then
    echo "Creating test audio file..."
    python create_test_audio.py
fi

echo ""
echo "Starting tier comparison..."
echo ""

# Fast tier
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "1️⃣  FAST TIER"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
START_FAST=$(date +%s)
python separate_stems.py test_audio.wav --tier fast --output test_fast_tier
END_FAST=$(date +%s)
DURATION_FAST=$((END_FAST - START_FAST))
echo "⏱️  Fast tier completed in: ${DURATION_FAST}s"
echo ""

# Medium tier
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "2️⃣  MEDIUM TIER"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
START_MEDIUM=$(date +%s)
python separate_stems.py test_audio.wav --tier medium --output test_medium_tier
END_MEDIUM=$(date +%s)
DURATION_MEDIUM=$((END_MEDIUM - START_MEDIUM))
echo "⏱️  Medium tier completed in: ${DURATION_MEDIUM}s"
echo ""

# Slow tier
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "3️⃣  SLOW TIER (6 stems)"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
START_SLOW=$(date +%s)
python separate_stems.py test_audio.wav --tier slow --output test_slow_tier
END_SLOW=$(date +%s)
DURATION_SLOW=$((END_SLOW - START_SLOW))
echo "⏱️  Slow tier completed in: ${DURATION_SLOW}s"
echo ""

# Summary
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "📊 COMPARISON SUMMARY"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "Processing Times (for 10-second test audio):"
echo "  Fast:   ${DURATION_FAST}s"
echo "  Medium: ${DURATION_MEDIUM}s ($(echo "scale=1; $DURATION_MEDIUM * 100 / $DURATION_FAST" | bc)% of fast)"
echo "  Slow:   ${DURATION_SLOW}s ($(echo "scale=1; $DURATION_SLOW * 100 / $DURATION_FAST" | bc)% of fast)"
echo ""
echo "Output Files:"
echo "  Fast tier:   test_fast_tier/   (4 stems)"
echo "  Medium tier: test_medium_tier/ (4 stems, fine-tuned)"
echo "  Slow tier:   test_slow_tier/   (6 stems with guitar & piano)"
echo ""
echo "File Sizes:"
ls -lh test_fast_tier/ | tail -n +2 | awk '{print "  Fast:  ", $9, "-", $5}'
echo ""
ls -lh test_medium_tier/ | tail -n +2 | awk '{print "  Medium:", $9, "-", $5}'
echo ""
ls -lh test_slow_tier/ | tail -n +2 | awk '{print "  Slow:  ", $9, "-", $5}'
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "✅ Demo complete!"
echo ""
echo "💡 Recommendations:"
echo "  • For quick previews or batch processing → Use FAST tier"
echo "  • For balanced quality/speed → Use MEDIUM tier"
echo "  • For maximum quality or guitar/piano separation → Use SLOW tier"
echo ""
echo "🎧 Listen to the separated stems to compare quality!"
