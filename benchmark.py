#!/usr/bin/env python3
"""
Benchmark System for AI Stem Separator
Tests all quality tiers across different music genres
"""

import os
import sys
import json
from pathlib import Path
from typing import List, Dict, Optional
from dataclasses import dataclass, asdict
from datetime import datetime
import time

from separate_stems import StemSeparator
from quality_analyzer import QualityAnalyzer, format_quality_report


@dataclass
class BenchmarkSong:
    """Represents a song in the benchmark"""
    path: str
    title: str
    artist: str
    genre: str
    duration_sec: Optional[float] = None
    notes: str = ""

    def to_dict(self):
        return asdict(self)


@dataclass
class BenchmarkResult:
    """Results for one song, one tier"""
    song_path: str
    tier: str
    quality_score: float
    processing_time: float
    issues_count: int
    recommended_tier: Optional[str]
    has_vocal_bleed: bool
    has_clipping: bool


class Benchmark:
    """Benchmark runner for testing tiers across genres"""

    def __init__(self, config_path: str = "benchmark_config.json"):
        """
        Initialize benchmark

        Args:
            config_path: Path to benchmark configuration JSON
        """
        self.config_path = Path(config_path)
        self.songs: List[BenchmarkSong] = []
        self.results: List[BenchmarkResult] = []

        if self.config_path.exists():
            self.load_config()

    def load_config(self):
        """Load benchmark configuration"""
        with open(self.config_path, 'r') as f:
            config = json.load(f)

        self.songs = [BenchmarkSong(**song) for song in config.get('songs', [])]
        print(f"Loaded {len(self.songs)} songs from {self.config_path}")

    def save_config(self):
        """Save benchmark configuration"""
        config = {
            'version': '1.0',
            'created': datetime.now().isoformat(),
            'songs': [song.to_dict() for song in self.songs]
        }

        with open(self.config_path, 'w') as f:
            json.dump(config, f, indent=2)

        print(f"Saved configuration to {self.config_path}")

    def setup_interactive(self):
        """Interactive setup to add songs to benchmark"""
        print("\n" + "=" * 60)
        print("Benchmark Setup - Add Test Songs")
        print("=" * 60)
        print("\nAdd songs to test. Press Ctrl+C when done.\n")

        while True:
            try:
                print("\nSong details:")
                path = input("  File path: ").strip()

                if not path:
                    break

                path_obj = Path(path)
                if not path_obj.exists():
                    print(f"  Error: File not found: {path}")
                    continue

                title = input(f"  Title [{path_obj.stem}]: ").strip() or path_obj.stem
                artist = input("  Artist: ").strip()
                genre = input("  Genre (e.g., rock, pop, jazz): ").strip()
                notes = input("  Notes (optional): ").strip()

                song = BenchmarkSong(
                    path=str(path),
                    title=title,
                    artist=artist,
                    genre=genre,
                    notes=notes
                )

                self.songs.append(song)
                print(f"  ✓ Added: {title} ({genre})")

            except KeyboardInterrupt:
                print("\n")
                break

        if self.songs:
            self.save_config()
            print(f"\n✓ Added {len(self.songs)} songs to benchmark")
        else:
            print("\nNo songs added")

    def run(
        self,
        tiers: List[str] = None,
        output_dir: str = "benchmark_results",
        verbose: bool = True
    ) -> Dict[str, any]:
        """
        Run benchmark on all songs with all tiers

        Args:
            tiers: List of tiers to test (default: all 3)
            output_dir: Directory to store separated stems
            verbose: Print detailed progress

        Returns:
            Summary statistics
        """
        if not self.songs:
            print("Error: No songs in benchmark. Run --setup first.")
            return {}

        if tiers is None:
            tiers = ['fast', 'medium', 'slow']

        print(f"\n🎯 Running Benchmark")
        print(f"Songs: {len(self.songs)}")
        print(f"Tiers: {', '.join(tiers)}")
        print(f"Total tests: {len(self.songs) * len(tiers)}")
        print("=" * 60)

        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)

        start_time = time.time()

        # Run each song through each tier
        for song_idx, song in enumerate(self.songs, 1):
            print(f"\n[{song_idx}/{len(self.songs)}] {song.title} - {song.artist} ({song.genre})")
            print("-" * 60)

            for tier in tiers:
                if verbose:
                    print(f"\n  Testing tier: {tier.upper()}")

                try:
                    # Create separator for this tier
                    separator = StemSeparator.from_tier(tier=tier)

                    # Output directory for this test
                    test_output = output_path / f"{Path(song.path).stem}_{tier}"

                    # Run separation with timing
                    tier_start = time.time()
                    result = separator.separate(
                        audio_path=song.path,
                        output_dir=str(test_output),
                        format='wav',
                        verbose=False,
                        analyze_quality=True
                    )
                    processing_time = time.time() - tier_start

                    # Extract results
                    if result['status'] == 'success' and result.get('quality_report'):
                        qr = result['quality_report']

                        # Check for specific issues
                        has_bleed = any(i.code == "POSSIBLE_INSTRUMENTAL_BLEED" for i in qr.issues)
                        has_clipping = any(i.code == "CLIPPING_DETECTED" for i in qr.issues)

                        bench_result = BenchmarkResult(
                            song_path=song.path,
                            tier=tier,
                            quality_score=qr.overall_quality,
                            processing_time=processing_time,
                            issues_count=len(qr.issues),
                            recommended_tier=qr.recommended_tier,
                            has_vocal_bleed=has_bleed,
                            has_clipping=has_clipping
                        )

                        self.results.append(bench_result)

                        if verbose:
                            print(f"    Quality: {qr.overall_quality:.1f}/100")
                            print(f"    Time: {processing_time:.1f}s")
                            print(f"    Issues: {len(qr.issues)}")
                            if qr.recommended_tier:
                                print(f"    💡 Recommends: {qr.recommended_tier}")

                except Exception as e:
                    print(f"    Error: {e}")

        total_time = time.time() - start_time

        # Generate summary
        summary = self._generate_summary(total_time)

        print("\n" + "=" * 60)
        print("Benchmark Complete!")
        print("=" * 60)
        self._print_summary(summary)

        return summary

    def _generate_summary(self, total_time: float) -> Dict[str, any]:
        """Generate benchmark summary statistics"""
        if not self.results:
            return {}

        # Overall stats
        avg_quality = sum(r.quality_score for r in self.results) / len(self.results)
        avg_time = sum(r.processing_time for r in self.results) / len(self.results)

        # Per-tier stats
        tier_stats = {}
        for tier in ['fast', 'medium', 'slow']:
            tier_results = [r for r in self.results if r.tier == tier]
            if tier_results:
                tier_stats[tier] = {
                    'avg_quality': sum(r.quality_score for r in tier_results) / len(tier_results),
                    'avg_time': sum(r.processing_time for r in tier_results) / len(tier_results),
                    'vocal_bleed_count': sum(1 for r in tier_results if r.has_vocal_bleed),
                    'clipping_count': sum(1 for r in tier_results if r.has_clipping),
                }

        # Per-genre stats
        genre_stats = {}
        genres = set(song.genre for song in self.songs)
        for genre in genres:
            genre_songs = [s.path for s in self.songs if s.genre == genre]
            genre_results = [r for r in self.results if r.song_path in genre_songs]

            if genre_results:
                # Best tier for this genre
                tier_quality = {}
                for tier in ['fast', 'medium', 'slow']:
                    tier_genre_results = [r for r in genre_results if r.tier == tier]
                    if tier_genre_results:
                        tier_quality[tier] = sum(r.quality_score for r in tier_genre_results) / len(tier_genre_results)

                best_tier = max(tier_quality, key=tier_quality.get) if tier_quality else None

                genre_stats[genre] = {
                    'song_count': len(genre_songs),
                    'avg_quality': sum(r.quality_score for r in genre_results) / len(genre_results),
                    'best_tier': best_tier,
                    'best_tier_quality': tier_quality.get(best_tier, 0) if best_tier else 0
                }

        return {
            'total_tests': len(self.results),
            'total_songs': len(self.songs),
            'total_time': total_time,
            'avg_quality': avg_quality,
            'avg_processing_time': avg_time,
            'tier_stats': tier_stats,
            'genre_stats': genre_stats
        }

    def _print_summary(self, summary: Dict[str, any]):
        """Print benchmark summary"""
        print(f"\nTotal Tests: {summary['total_tests']}")
        print(f"Total Time: {summary['total_time']:.1f}s")
        print(f"Avg Quality: {summary['avg_quality']:.1f}/100")

        print("\n📊 Tier Comparison:")
        for tier, stats in summary['tier_stats'].items():
            print(f"\n  {tier.upper()}:")
            print(f"    Quality: {stats['avg_quality']:.1f}/100")
            print(f"    Avg Time: {stats['avg_time']:.1f}s")
            print(f"    Vocal Bleed: {stats['vocal_bleed_count']} songs")
            print(f"    Clipping: {stats['clipping_count']} songs")

        print("\n🎵 Genre Analysis:")
        for genre, stats in summary['genre_stats'].items():
            print(f"\n  {genre.upper()}:")
            print(f"    Songs: {stats['song_count']}")
            print(f"    Avg Quality: {stats['avg_quality']:.1f}/100")
            print(f"    💡 Best Tier: {stats['best_tier']} ({stats['best_tier_quality']:.1f}/100)")

    def export_markdown(self, output_path: str):
        """Export benchmark report as Markdown"""
        summary = self._generate_summary(0)

        lines = [
            "# Stem Separation Benchmark Report",
            "",
            f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            f"**Songs Tested:** {summary['total_songs']}",
            f"**Total Tests:** {summary['total_tests']}",
            "",
            "## Overall Results",
            "",
            f"- **Average Quality:** {summary['avg_quality']:.1f}/100",
            f"- **Average Processing Time:** {summary['avg_processing_time']:.1f}s",
            "",
            "## Tier Comparison",
            "",
            "| Tier | Avg Quality | Avg Time (s) | Vocal Bleed | Clipping |",
            "|------|-------------|--------------|-------------|----------|"
        ]

        for tier in ['fast', 'medium', 'slow']:
            if tier in summary['tier_stats']:
                stats = summary['tier_stats'][tier]
                lines.append(
                    f"| {tier.capitalize()} | {stats['avg_quality']:.1f}/100 | "
                    f"{stats['avg_time']:.1f} | {stats['vocal_bleed_count']} | "
                    f"{stats['clipping_count']} |"
                )

        lines.extend([
            "",
            "## Genre Analysis",
            "",
            "| Genre | Songs | Avg Quality | Best Tier | Best Quality |",
            "|-------|-------|-------------|-----------|--------------|"
        ])

        for genre, stats in sorted(summary['genre_stats'].items()):
            lines.append(
                f"| {genre.capitalize()} | {stats['song_count']} | "
                f"{stats['avg_quality']:.1f}/100 | {stats['best_tier']} | "
                f"{stats['best_tier_quality']:.1f}/100 |"
            )

        lines.extend([
            "",
            "## Recommendations",
            ""
        ])

        # Add recommendations based on data
        for genre, stats in summary['genre_stats'].items():
            lines.append(f"- **{genre.capitalize()}**: Use `{stats['best_tier']}` tier for best results")

        with open(output_path, 'w') as f:
            f.write('\n'.join(lines))

        print(f"\nExported Markdown report to: {output_path}")


def main():
    """CLI for benchmark system"""
    import argparse

    parser = argparse.ArgumentParser(
        description='Benchmark stem separation across tiers and genres',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
Examples:
  # Interactive setup
  python benchmark.py --setup

  # Run benchmark
  python benchmark.py --run

  # Run specific tiers only
  python benchmark.py --run --tiers fast medium

  # Generate report
  python benchmark.py --report benchmark_report.md
        '''
    )

    parser.add_argument(
        '--setup',
        action='store_true',
        help='Interactive setup to add songs'
    )

    parser.add_argument(
        '--run',
        action='store_true',
        help='Run benchmark on all songs'
    )

    parser.add_argument(
        '--tiers',
        nargs='+',
        choices=['fast', 'medium', 'slow'],
        help='Tiers to test (default: all)'
    )

    parser.add_argument(
        '--config',
        default='benchmark_config.json',
        help='Config file path (default: benchmark_config.json)'
    )

    parser.add_argument(
        '--output',
        default='benchmark_results',
        help='Output directory for stems (default: benchmark_results)'
    )

    parser.add_argument(
        '--report',
        help='Generate Markdown report to specified file'
    )

    args = parser.parse_args()

    # Create benchmark instance
    benchmark = Benchmark(config_path=args.config)

    # Run requested action
    if args.setup:
        benchmark.setup_interactive()

    elif args.run:
        benchmark.run(
            tiers=args.tiers,
            output_dir=args.output,
            verbose=True
        )

        # Auto-generate report if path provided
        if args.report:
            benchmark.export_markdown(args.report)

    elif args.report:
        # Generate report from existing results
        if benchmark.results:
            benchmark.export_markdown(args.report)
        else:
            print("No benchmark results available. Run --run first.")

    else:
        parser.print_help()
        return 1

    return 0


if __name__ == '__main__':
    sys.exit(main())
