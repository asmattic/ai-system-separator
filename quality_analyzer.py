"""
Quality Analysis Module for AI Stem Separation
Analyzes separated stems for artifacts and quality issues
Suggests tier upgrades when problems are detected
"""

import numpy as np
import soundfile as sf
from pathlib import Path
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass
from enum import Enum


class IssueLevel(Enum):
    """Severity levels for quality issues"""
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"


@dataclass
class QualityIssue:
    """Represents a quality issue found during analysis"""
    level: IssueLevel
    code: str
    message: str
    stem: str
    metric_value: Optional[float] = None
    threshold: Optional[float] = None


@dataclass
class QualityReport:
    """Complete quality analysis report"""
    overall_quality: float  # 0-100 score
    issues: List[QualityIssue]
    tier_used: str
    recommended_tier: Optional[str] = None
    metrics: Dict[str, float] = None

    def has_warnings(self) -> bool:
        return any(i.level == IssueLevel.WARNING for i in self.issues)

    def has_errors(self) -> bool:
        return any(i.level == IssueLevel.ERROR for i in self.issues)

    def should_upgrade_tier(self) -> bool:
        """Determine if user should try a higher quality tier"""
        return self.has_warnings() or self.overall_quality < 70


class QualityAnalyzer:
    """Analyzes separated audio stems for quality issues"""

    # Thresholds for different metrics
    THRESHOLDS = {
        'vocal_bleed_db': -20.0,      # dB below which is considered bleed
        'silence_threshold': -60.0,    # dB for silence detection
        'clipping_threshold': 0.99,    # Amplitude threshold for clipping
        'min_energy_db': -80.0,        # Minimum expected energy
        'spectral_flatness': 0.8,      # Threshold for noisy stems
    }

    def __init__(self):
        self.issues = []
        self.metrics = {}

    def analyze_stems(
        self,
        stem_paths: Dict[str, str],
        tier_used: str,
        original_audio_path: Optional[str] = None
    ) -> QualityReport:
        """
        Analyze all separated stems for quality issues

        Args:
            stem_paths: Dict mapping stem names to file paths
            tier_used: Which tier was used ('fast', 'medium', 'slow')
            original_audio_path: Path to original audio (optional)

        Returns:
            QualityReport with all findings
        """
        self.issues = []
        self.metrics = {}

        # Analyze each stem
        for stem_name, stem_path in stem_paths.items():
            self._analyze_stem(stem_name, stem_path)

        # Cross-stem analysis (e.g., vocal bleed)
        if 'vocals' in stem_paths:
            self._analyze_vocal_bleed(stem_paths)

        # Calculate overall quality score
        quality_score = self._calculate_quality_score()

        # Determine if tier upgrade recommended
        recommended_tier = self._recommend_tier_upgrade(tier_used, quality_score)

        return QualityReport(
            overall_quality=quality_score,
            issues=self.issues,
            tier_used=tier_used,
            recommended_tier=recommended_tier,
            metrics=self.metrics
        )

    def _analyze_stem(self, stem_name: str, stem_path: str):
        """Analyze a single stem for common issues"""
        try:
            audio, sr = sf.read(stem_path)

            # Convert to mono for analysis
            if len(audio.shape) > 1:
                audio_mono = audio.mean(axis=1)
            else:
                audio_mono = audio

            # 1. Check for silence
            self._check_silence(stem_name, audio_mono, sr)

            # 2. Check for clipping
            self._check_clipping(stem_name, audio)

            # 3. Check energy levels
            self._check_energy(stem_name, audio_mono)

            # 4. Check for noise/artifacts
            self._check_spectral_quality(stem_name, audio_mono, sr)

        except Exception as e:
            self.issues.append(QualityIssue(
                level=IssueLevel.ERROR,
                code="READ_ERROR",
                message=f"Failed to analyze {stem_name}: {str(e)}",
                stem=stem_name
            ))

    def _check_silence(self, stem_name: str, audio: np.ndarray, sr: int):
        """Check if stem is mostly silent (might indicate poor separation)"""
        # Calculate RMS energy in dB
        rms = np.sqrt(np.mean(audio**2))
        db = 20 * np.log10(rms + 1e-10)

        self.metrics[f'{stem_name}_rms_db'] = db

        if db < self.THRESHOLDS['silence_threshold']:
            self.issues.append(QualityIssue(
                level=IssueLevel.WARNING,
                code="EXCESSIVE_SILENCE",
                message=f"Stem '{stem_name}' is very quiet ({db:.1f} dB). May indicate poor separation or missing content.",
                stem=stem_name,
                metric_value=db,
                threshold=self.THRESHOLDS['silence_threshold']
            ))

    def _check_clipping(self, stem_name: str, audio: np.ndarray):
        """Check for clipping (samples at maximum amplitude)"""
        max_amp = np.abs(audio).max()
        clipping_ratio = np.sum(np.abs(audio) > self.THRESHOLDS['clipping_threshold']) / audio.size

        self.metrics[f'{stem_name}_max_amplitude'] = max_amp
        self.metrics[f'{stem_name}_clipping_ratio'] = clipping_ratio

        if clipping_ratio > 0.001:  # More than 0.1% of samples clipping
            self.issues.append(QualityIssue(
                level=IssueLevel.WARNING,
                code="CLIPPING_DETECTED",
                message=f"Stem '{stem_name}' has clipping ({clipping_ratio*100:.2f}% of samples). This may cause distortion.",
                stem=stem_name,
                metric_value=clipping_ratio * 100,
                threshold=0.1
            ))

    def _check_energy(self, stem_name: str, audio: np.ndarray):
        """Check overall energy distribution"""
        # Calculate energy in different frequency bands (simplified)
        energy = np.sum(audio**2) / len(audio)
        energy_db = 10 * np.log10(energy + 1e-10)

        self.metrics[f'{stem_name}_energy_db'] = energy_db

        if energy_db < self.THRESHOLDS['min_energy_db']:
            self.issues.append(QualityIssue(
                level=IssueLevel.INFO,
                code="LOW_ENERGY",
                message=f"Stem '{stem_name}' has very low energy. This is normal for some stems.",
                stem=stem_name,
                metric_value=energy_db
            ))

    def _check_spectral_quality(self, stem_name: str, audio: np.ndarray, sr: int):
        """Check spectral characteristics for noise/artifacts"""
        # Simple spectral flatness check
        # High flatness = noisy/white noise (might indicate artifacts)

        # Calculate spectral flatness over short windows
        window_size = min(2048, len(audio))
        if len(audio) < window_size:
            return

        # Sample a few windows
        n_windows = min(10, len(audio) // window_size)
        flatness_values = []

        for i in range(n_windows):
            start = i * (len(audio) // n_windows)
            end = start + window_size
            if end > len(audio):
                break

            window = audio[start:end]
            spectrum = np.abs(np.fft.rfft(window))

            # Spectral flatness = geometric mean / arithmetic mean
            geo_mean = np.exp(np.mean(np.log(spectrum + 1e-10)))
            arith_mean = np.mean(spectrum)
            flatness = geo_mean / (arith_mean + 1e-10)
            flatness_values.append(flatness)

        avg_flatness = np.mean(flatness_values)
        self.metrics[f'{stem_name}_spectral_flatness'] = avg_flatness

        if avg_flatness > self.THRESHOLDS['spectral_flatness']:
            self.issues.append(QualityIssue(
                level=IssueLevel.INFO,
                code="HIGH_NOISE_FLOOR",
                message=f"Stem '{stem_name}' may have a noisy character (spectral flatness: {avg_flatness:.2f}).",
                stem=stem_name,
                metric_value=avg_flatness,
                threshold=self.THRESHOLDS['spectral_flatness']
            ))

    def _analyze_vocal_bleed(self, stem_paths: Dict[str, str]):
        """
        Analyze vocal bleed - checking if instrumental content leaked into vocals
        or vice versa
        """
        if 'vocals' not in stem_paths:
            return

        try:
            vocals, sr = sf.read(stem_paths['vocals'])

            # Load accompaniment stems if available
            instrumental_stems = []
            for stem_name in ['drums', 'bass', 'other', 'guitar', 'piano']:
                if stem_name in stem_paths:
                    audio, _ = sf.read(stem_paths[stem_name])
                    instrumental_stems.append(audio)

            if not instrumental_stems:
                return

            # Convert to mono
            if len(vocals.shape) > 1:
                vocals_mono = vocals.mean(axis=1)
            else:
                vocals_mono = vocals

            # Simple heuristic: compare energy in high frequencies
            # Vocals typically have more energy in mid-high frequencies
            # If vocals have too much low-frequency energy, might be bleed

            from scipy import signal as scipy_signal

            # High-pass filter at 200 Hz
            sos = scipy_signal.butter(4, 200, 'hp', fs=sr, output='sos')
            vocals_highpass = scipy_signal.sosfilt(sos, vocals_mono)

            # Low-pass filter at 200 Hz
            sos_low = scipy_signal.butter(4, 200, 'lp', fs=sr, output='sos')
            vocals_lowpass = scipy_signal.sosfilt(sos_low, vocals_mono)

            # Calculate energy ratio
            high_energy = np.sum(vocals_highpass**2)
            low_energy = np.sum(vocals_lowpass**2)

            if low_energy > 0:
                energy_ratio = high_energy / low_energy
                self.metrics['vocal_high_low_ratio'] = energy_ratio

                # If too much low frequency energy, might be bleed
                if energy_ratio < 2.0:
                    self.issues.append(QualityIssue(
                        level=IssueLevel.WARNING,
                        code="POSSIBLE_INSTRUMENTAL_BLEED",
                        message="Vocals may contain instrumental bleed (unusual low-frequency content). Consider using a higher quality tier.",
                        stem='vocals',
                        metric_value=energy_ratio,
                        threshold=2.0
                    ))

        except Exception as e:
            # Don't fail if bleed analysis fails
            pass

    def _calculate_quality_score(self) -> float:
        """
        Calculate overall quality score (0-100)
        Based on number and severity of issues
        """
        base_score = 100.0

        for issue in self.issues:
            if issue.level == IssueLevel.ERROR:
                base_score -= 30
            elif issue.level == IssueLevel.WARNING:
                base_score -= 10
            elif issue.level == IssueLevel.INFO:
                base_score -= 2

        return max(0.0, min(100.0, base_score))

    def _recommend_tier_upgrade(self, current_tier: str, quality_score: float) -> Optional[str]:
        """
        Recommend upgrading to a higher tier if quality is poor

        Args:
            current_tier: Current tier used ('fast', 'medium', 'slow')
            quality_score: Quality score (0-100)

        Returns:
            Recommended tier or None if no upgrade needed
        """
        tier_order = ['fast', 'medium', 'slow']

        if current_tier not in tier_order:
            return None

        current_index = tier_order.index(current_tier)

        # If already using slowest tier, can't upgrade
        if current_index == len(tier_order) - 1:
            return None

        # Recommend upgrade based on quality score and issues
        has_bleed = any(i.code == "POSSIBLE_INSTRUMENTAL_BLEED" for i in self.issues)
        has_warnings = any(i.level == IssueLevel.WARNING for i in self.issues)

        if has_bleed or quality_score < 70:
            # Recommend next tier up
            return tier_order[current_index + 1]
        elif has_warnings and current_index == 0:
            # If on fast tier with any warnings, suggest medium
            return 'medium'

        return None


def format_quality_report(report: QualityReport, verbose: bool = True) -> str:
    """
    Format quality report for display

    Args:
        report: QualityReport to format
        verbose: Include detailed metrics

    Returns:
        Formatted string report
    """
    lines = []

    lines.append("=" * 60)
    lines.append("Quality Analysis Report")
    lines.append("=" * 60)
    lines.append(f"Tier Used: {report.tier_used.upper()}")
    lines.append(f"Overall Quality Score: {report.overall_quality:.1f}/100")

    if report.issues:
        lines.append(f"\nIssues Found: {len(report.issues)}")
        lines.append("-" * 60)

        for issue in report.issues:
            icon = {"error": "❌", "warning": "⚠️", "info": "ℹ️"}[issue.level.value]
            lines.append(f"{icon} [{issue.stem.upper()}] {issue.message}")
            if verbose and issue.metric_value is not None:
                lines.append(f"   Value: {issue.metric_value:.2f}, Threshold: {issue.threshold}")
    else:
        lines.append("\n✅ No quality issues detected!")

    if report.recommended_tier:
        lines.append("\n" + "=" * 60)
        lines.append(f"💡 RECOMMENDATION: Try '{report.recommended_tier.upper()}' tier for better quality")
        lines.append("=" * 60)

    if verbose and report.metrics:
        lines.append("\nDetailed Metrics:")
        lines.append("-" * 60)
        for key, value in sorted(report.metrics.items()):
            lines.append(f"  {key}: {value:.2f}")

    return "\n".join(lines)


# Quick test function
if __name__ == '__main__':
    import sys

    if len(sys.argv) < 2:
        print("Usage: python quality_analyzer.py <stem_directory> [tier]")
        sys.exit(1)

    stem_dir = Path(sys.argv[1])
    tier = sys.argv[2] if len(sys.argv) > 2 else 'unknown'

    # Find all .wav files in directory
    stem_files = {}
    for stem_path in stem_dir.glob('*.wav'):
        stem_name = stem_path.stem
        stem_files[stem_name] = str(stem_path)

    if not stem_files:
        print(f"No .wav files found in {stem_dir}")
        sys.exit(1)

    print(f"Analyzing {len(stem_files)} stems...")
    analyzer = QualityAnalyzer()
    report = analyzer.analyze_stems(stem_files, tier)

    print("\n" + format_quality_report(report, verbose=True))
