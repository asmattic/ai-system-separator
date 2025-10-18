"""
Model Tier Configuration for AI Stem Separation
Defines fast/medium/slow tiers with quality/speed tradeoffs
"""

from typing import Dict, Any

# 3-Tier Model System
MODEL_TIERS = {
    'fast': {
        'model_name': 'htdemucs',
        'display_name': 'Fast (4 stems)',
        'description': 'Quick processing with good quality. Best for previews and rapid iteration.',
        'stems': 4,
        'instruments': ['drums', 'bass', 'other', 'vocals'],
        'estimated_time_multiplier': 1.0,  # Baseline
        'quality_score': 8.5,  # Out of 10
        'use_cases': [
            'Quick previews',
            'Batch processing large libraries',
            'Real-time applications',
            'Simple vocal extraction'
        ],
        'recommended_for': [
            'Pop music',
            'Electronic music',
            'Podcasts with background music',
            'Clean studio recordings'
        ]
    },

    'medium': {
        'model_name': 'htdemucs_ft',
        'display_name': 'Medium (4 stems, fine-tuned)',
        'description': 'Balanced quality and speed. Fine-tuned for better separation accuracy.',
        'stems': 4,
        'instruments': ['drums', 'bass', 'other', 'vocals'],
        'estimated_time_multiplier': 1.3,
        'quality_score': 9.0,
        'use_cases': [
            'Professional vocal extraction',
            'Remix production',
            'Karaoke creation',
            'Music education'
        ],
        'recommended_for': [
            'Complex arrangements',
            'Live recordings',
            'Rock/Metal with heavy distortion',
            'Classical music'
        ]
    },

    'slow': {
        'model_name': 'htdemucs_6s',
        'display_name': 'Slow (6 stems, highest quality)',
        'description': 'Maximum accuracy with detailed separation. Separates guitar and piano individually.',
        'stems': 6,
        'instruments': ['drums', 'bass', 'other', 'vocals', 'guitar', 'piano'],
        'estimated_time_multiplier': 2.0,
        'quality_score': 9.5,
        'use_cases': [
            'Professional production',
            'Detailed stem analysis',
            'Music transcription',
            'High-quality remixing'
        ],
        'recommended_for': [
            'Guitar-heavy tracks',
            'Piano-driven songs',
            'Jazz with multiple instruments',
            'Acoustic performances'
        ]
    }
}

# Audio characteristics that suggest a specific tier
AUDIO_CHARACTERISTICS = {
    'simple': {
        'description': 'Clean, simple arrangement with few instruments',
        'recommended_tier': 'fast',
        'indicators': [
            'Short duration (< 3 minutes)',
            'Low spectral complexity',
            'Minimal instrument overlap',
            'Clear separation in frequency spectrum'
        ]
    },

    'moderate': {
        'description': 'Moderate complexity with some overlapping instruments',
        'recommended_tier': 'medium',
        'indicators': [
            'Medium duration (3-5 minutes)',
            'Moderate spectral complexity',
            'Some frequency overlap between instruments',
            'Studio production quality'
        ]
    },

    'complex': {
        'description': 'Complex arrangement requiring detailed separation',
        'recommended_tier': 'slow',
        'indicators': [
            'Multiple guitar/piano tracks',
            'Dense orchestration',
            'Live recording with bleed',
            'Long duration (> 5 minutes)'
        ]
    }
}

def get_tier_info(tier: str) -> Dict[str, Any]:
    """Get information about a specific tier"""
    if tier not in MODEL_TIERS:
        raise ValueError(f"Unknown tier: {tier}. Available: {list(MODEL_TIERS.keys())}")
    return MODEL_TIERS[tier]

def estimate_processing_time(tier: str, duration_seconds: float, device: str = 'mps') -> float:
    """
    Estimate processing time for a given tier and audio duration

    Args:
        tier: 'fast', 'medium', or 'slow'
        duration_seconds: Length of audio in seconds
        device: 'mps' (Apple Silicon), 'cuda' (NVIDIA), or 'cpu'

    Returns:
        Estimated processing time in seconds
    """
    tier_info = get_tier_info(tier)

    # Base processing time (seconds of processing per second of audio)
    # These are estimates based on M1 Max performance
    device_multipliers = {
        'mps': 1.0,      # Apple Silicon GPU (baseline)
        'cuda': 0.8,     # NVIDIA GPU (typically faster)
        'cpu': 4.0       # CPU only (much slower)
    }

    # Base: ~0.5 seconds processing per second of audio on MPS for 'fast'
    base_rate = 0.5

    tier_multiplier = tier_info['estimated_time_multiplier']
    device_multiplier = device_multipliers.get(device, 1.0)

    estimated_time = duration_seconds * base_rate * tier_multiplier * device_multiplier

    return estimated_time

def recommend_tier(
    duration_seconds: float = None,
    has_guitar: bool = False,
    has_piano: bool = False,
    is_live_recording: bool = False,
    complexity: str = None
) -> str:
    """
    Recommend a tier based on audio characteristics

    Args:
        duration_seconds: Length of audio
        has_guitar: Whether audio contains prominent guitar
        has_piano: Whether audio contains prominent piano
        is_live_recording: Whether it's a live recording
        complexity: 'simple', 'moderate', or 'complex'

    Returns:
        Recommended tier: 'fast', 'medium', or 'slow'
    """
    # Priority 1: If user needs guitar/piano separation
    if has_guitar or has_piano:
        return 'slow'

    # Priority 2: Live recordings benefit from better quality
    if is_live_recording:
        return 'medium'

    # Priority 3: Use provided complexity rating
    if complexity:
        return AUDIO_CHARACTERISTICS.get(complexity, {}).get('recommended_tier', 'medium')

    # Priority 4: Duration-based heuristic
    if duration_seconds:
        if duration_seconds < 180:  # < 3 minutes
            return 'fast'
        elif duration_seconds < 300:  # < 5 minutes
            return 'medium'
        else:
            return 'slow'

    # Default: balanced option
    return 'medium'

def get_all_tiers_comparison() -> str:
    """Generate a comparison table of all tiers"""
    output = ["Model Tier Comparison", "=" * 80, ""]

    for tier_name in ['fast', 'medium', 'slow']:
        tier = MODEL_TIERS[tier_name]
        output.append(f"{tier_name.upper()}: {tier['display_name']}")
        output.append(f"  Model: {tier['model_name']}")
        output.append(f"  Stems: {tier['stems']} ({', '.join(tier['instruments'])})")
        output.append(f"  Speed: {tier['estimated_time_multiplier']}x baseline")
        output.append(f"  Quality: {tier['quality_score']}/10")
        output.append(f"  Description: {tier['description']}")
        output.append("")

    return "\n".join(output)

if __name__ == '__main__':
    # Demo the tier system
    print(get_all_tiers_comparison())

    print("\nExample Recommendations:")
    print(f"  3-minute pop song: {recommend_tier(duration_seconds=180)}")
    print(f"  6-minute guitar ballad: {recommend_tier(duration_seconds=360, has_guitar=True)}")
    print(f"  Live jazz recording: {recommend_tier(is_live_recording=True)}")
    print(f"  Complex arrangement: {recommend_tier(complexity='complex')}")

    print("\nEstimated Processing Times (for 4-minute song on M1 Max):")
    for tier in ['fast', 'medium', 'slow']:
        time = estimate_processing_time(tier, 240, 'mps')
        print(f"  {tier}: ~{time:.1f} seconds")
