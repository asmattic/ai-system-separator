#!/usr/bin/env python3
"""
Standalone Stem Separation Script
Optimized for Apple Silicon (M1/M2/M3) MacBooks
Uses Demucs for high-quality audio source separation
"""

import os
import sys
import argparse
from pathlib import Path
import json
from typing import Optional
import warnings
warnings.filterwarnings('ignore')

# Import tier system
try:
    from model_tiers import MODEL_TIERS, get_tier_info, estimate_processing_time, recommend_tier
except ImportError:
    MODEL_TIERS = None  # Fallback if model_tiers.py not available

# Import quality analyzer
try:
    from quality_analyzer import QualityAnalyzer, format_quality_report
    QUALITY_ANALYSIS_AVAILABLE = True
except ImportError:
    QUALITY_ANALYSIS_AVAILABLE = False

try:
    import torch
    import soundfile as sf
    import numpy as np
except ImportError:
    print("ERROR: Required libraries not installed. Install with:")
    print("  pip install torch soundfile numpy")
    sys.exit(1)

try:
    from demucs import pretrained
    from demucs.apply import apply_model
    from demucs.pretrained import get_model
except ImportError:
    print("ERROR: Demucs not installed. Install with:")
    print("  pip install demucs")
    sys.exit(1)


class StemSeparator:
    """Handles audio stem separation using Demucs models."""

    # Legacy model definitions (kept for backward compatibility)
    MODELS = {
        'htdemucs': {
            'stems': 4,
            'instruments': ['drums', 'bass', 'other', 'vocals'],
            'description': '4-stem model (fastest, best quality)',
            'tier': 'fast'
        },
        'htdemucs_ft': {
            'stems': 4,
            'instruments': ['drums', 'bass', 'other', 'vocals'],
            'description': '4-stem model (fine-tuned, higher quality)',
            'tier': 'medium'
        },
        'htdemucs_6s': {
            'stems': 6,
            'instruments': ['drums', 'bass', 'other', 'vocals', 'guitar', 'piano'],
            'description': '6-stem model (slowest, highest quality)',
            'tier': 'slow'
        }
    }

    @classmethod
    def from_tier(cls, tier: str, device: Optional[str] = None):
        """
        Initialize separator from a tier name ('fast', 'medium', 'slow').

        Args:
            tier: 'fast', 'medium', or 'slow'
            device: Device to run on. Auto-detected if None.

        Returns:
            StemSeparator instance
        """
        if MODEL_TIERS:
            tier_info = get_tier_info(tier)
            model_name = tier_info['model_name']
        else:
            # Fallback mapping
            tier_map = {'fast': 'htdemucs', 'medium': 'htdemucs_ft', 'slow': 'htdemucs_6s'}
            model_name = tier_map.get(tier, 'htdemucs')

        return cls(model_name=model_name, device=device)

    def __init__(self, model_name: str = 'htdemucs', device: Optional[str] = None, tier: Optional[str] = None):
        """
        Initialize the stem separator.

        Args:
            model_name: Name of the Demucs model to use
            device: Device to run on ('cpu', 'mps', 'cuda'). Auto-detected if None.
            tier: Optional tier name ('fast', 'medium', 'slow') - overrides model_name
        """
        # If tier is provided, use it to determine model_name
        if tier and MODEL_TIERS:
            tier_info = get_tier_info(tier)
            model_name = tier_info['model_name']
            self.tier = tier
        else:
            self.tier = self.MODELS.get(model_name, {}).get('tier', 'fast')

        if model_name not in self.MODELS:
            raise ValueError(f"Unknown model: {model_name}. Available: {list(self.MODELS.keys())}")

        self.model_name = model_name
        self.model_info = self.MODELS[model_name]

        # Auto-detect best device for M1 Macs
        if device is None:
            if torch.backends.mps.is_available():
                self.device = 'mps'  # Apple Silicon GPU acceleration
                print(f"✓ Using Apple Silicon GPU (MPS)")
            elif torch.cuda.is_available():
                self.device = 'cuda'
                print(f"✓ Using NVIDIA GPU (CUDA)")
            else:
                self.device = 'cpu'
                print(f"⚠ Using CPU (slower)")
        else:
            self.device = device

        print(f"✓ Loading model: {model_name} ({self.model_info['description']})")
        print(f"  First run will download model (~300MB), please wait...")

        # Load the pretrained model
        self.model = get_model(model_name)
        self.model.to(self.device)
        self.model.eval()

        print(f"✓ Model loaded successfully")

    def separate(
        self,
        audio_path: str,
        output_dir: Optional[str] = None,
        format: str = 'wav',
        verbose: bool = True,
        analyze_quality: bool = True
    ) -> dict:
        """
        Separate an audio file into stems.

        Args:
            audio_path: Path to input audio file
            output_dir: Directory to save separated stems (default: input_filename_separated/)
            format: Output format ('wav', 'flac')
            verbose: Print progress information

        Returns:
            Dictionary with paths to separated stems
        """
        audio_path = Path(audio_path)

        if not audio_path.exists():
            raise FileNotFoundError(f"Audio file not found: {audio_path}")

        # Setup output directory
        if output_dir is None:
            output_dir = audio_path.parent / f"{audio_path.stem}_separated"
        else:
            output_dir = Path(output_dir)

        output_dir.mkdir(parents=True, exist_ok=True)

        if verbose:
            print(f"\n{'='*60}")
            print(f"Input: {audio_path.name}")
            print(f"Output: {output_dir}/")
            print(f"Stems: {self.model_info['stems']} ({', '.join(self.model_info['instruments'])})")
            print(f"{'='*60}\n")

        # Perform separation
        if verbose:
            print("🎵 Loading audio...")

        try:
            # Load audio using soundfile
            wav, sr = sf.read(str(audio_path), always_2d=True)

            # Convert from (samples, channels) to (channels, samples)
            wav = wav.T

            # Resample if necessary (simple linear interpolation)
            if sr != self.model.samplerate:
                from scipy import signal
                num_samples = int(wav.shape[1] * self.model.samplerate / sr)
                wav_resampled = np.zeros((wav.shape[0], num_samples))
                for ch in range(wav.shape[0]):
                    wav_resampled[ch] = signal.resample(wav[ch], num_samples)
                wav = wav_resampled
                sr = self.model.samplerate

            # Convert to stereo if mono
            if wav.shape[0] == 1:
                wav = np.repeat(wav, 2, axis=0)
            elif wav.shape[0] > 2:
                wav = wav[:2]  # Take first 2 channels if more

            # Normalize
            ref = wav.mean(axis=0, keepdims=True)
            wav = (wav - ref.mean()) / (ref.std() + 1e-8)

            if verbose:
                print(f"  ✓ Audio loaded: {wav.shape[1]/sr:.1f} seconds")
                print(f"🎵 Processing with {self.model_name}...")

            # Convert to tensor, add batch dimension, and move to device
            wav_tensor = torch.from_numpy(wav.astype(np.float32)).unsqueeze(0).to(self.device)

            # Apply the model
            with torch.no_grad():
                sources = apply_model(self.model, wav_tensor, device=self.device)[0]

            # Denormalize and move back to CPU
            sources = sources * (ref.std() + 1e-8) + ref.mean()
            sources = sources.cpu().numpy()

            # Get stem names from model
            stem_names = self.model.sources

            # Save each stem
            output_paths = {}
            for i, stem_name in enumerate(stem_names):
                output_path = output_dir / f"{stem_name}.{format}"

                if verbose:
                    print(f"  ✓ Saving {stem_name}... ", end='', flush=True)

                # Clamp to prevent clipping
                stem_audio = np.clip(sources[i], -1.0, 1.0)

                # Transpose back to (samples, channels) for soundfile
                stem_audio_t = stem_audio.T

                # Save using soundfile
                sf.write(
                    str(output_path),
                    stem_audio_t,
                    self.model.samplerate
                )

                output_paths[stem_name] = str(output_path)

                if verbose:
                    file_size = output_path.stat().st_size / (1024 * 1024)
                    print(f"{file_size:.1f} MB")

            if verbose:
                print(f"\n✓ Separation complete!")
                print(f"  Output directory: {output_dir}")

            # Quality analysis
            quality_report = None
            if analyze_quality and QUALITY_ANALYSIS_AVAILABLE:
                if verbose:
                    print(f"\n🔍 Analyzing quality...")

                analyzer = QualityAnalyzer()
                quality_report = analyzer.analyze_stems(
                    output_paths,
                    tier_used=self.tier,
                    original_audio_path=str(audio_path)
                )

                if verbose:
                    print(format_quality_report(quality_report, verbose=False))

            return {
                'status': 'success',
                'input_file': str(audio_path),
                'output_directory': str(output_dir),
                'stems': output_paths,
                'model': self.model_name,
                'tier': self.tier,
                'quality_report': quality_report
            }

        except Exception as e:
            error_msg = f"Separation failed: {type(e).__name__}: {e}"
            if verbose:
                print(f"\n✗ {error_msg}")
                import traceback
                traceback.print_exc()
            return {
                'status': 'failed',
                'error': error_msg,
                'input_file': str(audio_path)
            }

    def analyze_quality(self, stems_dir: str) -> dict:
        """
        Analyze separated stems for quality issues.

        Args:
            stems_dir: Directory containing separated stems

        Returns:
            Dictionary with quality metrics and warnings
        """
        # TODO: Implement artifact detection from python-worker-artifact-check.py
        # This would include:
        # - Residual energy analysis
        # - Silence/clipping detection
        # - Spectral analysis
        return {'status': 'not_implemented'}


def main():
    """Command-line interface for stem separation."""
    parser = argparse.ArgumentParser(
        description='Separate audio files into individual instrument stems using AI',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
Examples:
  # Quick separation with default (fast) tier
  python separate_stems.py song.mp3

  # Balanced quality/speed (medium tier)
  python separate_stems.py song.mp3 --tier medium

  # Best quality with 6 stems (guitar, piano separated)
  python separate_stems.py song.mp3 --tier slow

  # Advanced: Use specific model
  python separate_stems.py song.mp3 --model htdemucs_ft

  # Custom output directory and format
  python separate_stems.py song.mp3 --tier slow --output ./stems --format flac

  # Process multiple files
  python separate_stems.py *.mp3 --tier fast

Quality Tiers:
  fast   - Quick processing (4 stems) ~30-60s for 4min song
  medium - Balanced quality (4 stems, fine-tuned) ~60-90s for 4min song
  slow   - Best quality (6 stems: +guitar +piano) ~2-3min for 4min song
        '''
    )

    parser.add_argument(
        'audio_files',
        nargs='+',
        help='Audio file(s) to separate'
    )

    # Tier selection (recommended)
    parser.add_argument(
        '-t', '--tier',
        choices=['fast', 'medium', 'slow'],
        help='Quality tier: fast (quick/good), medium (balanced), slow (best quality, 6 stems)'
    )

    # Model selection (advanced, overrides tier)
    parser.add_argument(
        '-m', '--model',
        choices=['htdemucs', 'htdemucs_ft', 'htdemucs_6s'],
        help='Specific model to use (advanced). Overrides --tier.'
    )

    parser.add_argument(
        '-o', '--output',
        help='Output directory (default: <input_name>_separated/)'
    )

    parser.add_argument(
        '-f', '--format',
        choices=['wav', 'flac'],
        default='wav',
        help='Output audio format (default: wav)'
    )

    parser.add_argument(
        '-d', '--device',
        choices=['cpu', 'mps', 'cuda'],
        help='Device to use (default: auto-detect)'
    )

    parser.add_argument(
        '--json',
        action='store_true',
        help='Output results as JSON'
    )

    parser.add_argument(
        '-q', '--quiet',
        action='store_true',
        help='Suppress progress output'
    )

    parser.add_argument(
        '--no-analysis',
        action='store_true',
        help='Skip quality analysis (faster, but no tier recommendations)'
    )

    args = parser.parse_args()

    # Determine which model/tier to use
    if args.model:
        # Explicit model specified
        model_name = args.model
        tier = None
    elif args.tier:
        # Tier specified
        tier = args.tier
        model_name = None
    else:
        # Default to fast tier
        tier = 'fast'
        model_name = None

    # Initialize separator (model loads once, used for all files)
    try:
        if tier:
            separator = StemSeparator.from_tier(tier=tier, device=args.device)
            if not args.quiet:
                print(f"Using tier: {tier.upper()}")
                if MODEL_TIERS:
                    tier_info = get_tier_info(tier)
                    print(f"  {tier_info['description']}")
        else:
            separator = StemSeparator(model_name=model_name, device=args.device)
    except Exception as e:
        print(f"ERROR: Failed to initialize separator: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        return 1

    # Process each file
    results = []
    for audio_file in args.audio_files:
        result = separator.separate(
            audio_path=audio_file,
            output_dir=args.output,
            format=args.format,
            verbose=not args.quiet,
            analyze_quality=not args.no_analysis
        )
        results.append(result)

    # Output results
    if args.json:
        print(json.dumps(results, indent=2))

    # Return exit code based on success
    failed = sum(1 for r in results if r['status'] == 'failed')
    if failed > 0:
        if not args.quiet:
            print(f"\n⚠ {failed}/{len(results)} files failed", file=sys.stderr)
        return 1

    return 0


if __name__ == '__main__':
    sys.exit(main())
