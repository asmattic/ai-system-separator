#!/usr/bin/env python3
"""
Batch Processing System for AI Stem Separator
Processes multiple audio files with progress tracking and reporting
"""

import os
import sys
import json
import csv
from pathlib import Path
from typing import List, Dict, Optional
from datetime import datetime
from dataclasses import dataclass, asdict
import time

try:
    from tqdm import tqdm
    TQDM_AVAILABLE = True
except ImportError:
    TQDM_AVAILABLE = False
    print("Note: Install 'tqdm' for better progress bars: pip install tqdm")

from separate_stems import StemSeparator


@dataclass
class BatchJob:
    """Represents a single file in the batch"""
    input_path: str
    output_dir: str
    status: str = 'pending'  # pending, processing, completed, failed, skipped
    tier: str = 'fast'
    quality_score: Optional[float] = None
    processing_time: Optional[float] = None
    error_message: Optional[str] = None
    issues_found: int = 0
    recommended_tier: Optional[str] = None

    def to_dict(self):
        """Convert to dictionary for JSON/CSV export"""
        return {
            'input_file': Path(self.input_path).name,
            'input_path': self.input_path,
            'output_dir': self.output_dir,
            'status': self.status,
            'tier': self.tier,
            'quality_score': f"{self.quality_score:.1f}" if self.quality_score else "N/A",
            'processing_time_sec': f"{self.processing_time:.1f}" if self.processing_time else "N/A",
            'issues_found': self.issues_found,
            'recommended_tier': self.recommended_tier or "None",
            'error': self.error_message or ""
        }


class BatchProcessor:
    """Processes multiple audio files in batch"""

    def __init__(
        self,
        tier: str = 'fast',
        output_base_dir: Optional[str] = None,
        skip_existing: bool = True,
        analyze_quality: bool = True,
        device: Optional[str] = None
    ):
        """
        Initialize batch processor

        Args:
            tier: Quality tier to use for all files
            output_base_dir: Base directory for outputs (default: same as input)
            skip_existing: Skip files that already have output directories
            analyze_quality: Run quality analysis on each file
            device: Device to use (auto-detect if None)
        """
        self.tier = tier
        self.output_base_dir = output_base_dir
        self.skip_existing = skip_existing
        self.analyze_quality = analyze_quality
        self.device = device

        self.jobs: List[BatchJob] = []
        self.separator: Optional[StemSeparator] = None
        self.start_time: Optional[float] = None

    def add_files(self, file_paths: List[str]):
        """Add files to the batch queue"""
        for path in file_paths:
            path_obj = Path(path)
            if not path_obj.exists():
                print(f"Warning: File not found: {path}")
                continue

            # Determine output directory
            if self.output_base_dir:
                output_dir = Path(self.output_base_dir) / f"{path_obj.stem}_separated"
            else:
                output_dir = path_obj.parent / f"{path_obj.stem}_separated"

            job = BatchJob(
                input_path=str(path),
                output_dir=str(output_dir),
                tier=self.tier
            )

            # Check if already processed (if skip_existing enabled)
            if self.skip_existing and output_dir.exists():
                # Check if output has stems
                stem_files = list(output_dir.glob('*.wav')) + list(output_dir.glob('*.flac'))
                if len(stem_files) >= 4:  # At least 4 stems
                    job.status = 'skipped'

            self.jobs.append(job)

    def add_directory(self, directory: str, pattern: str = '*'):
        """
        Add all audio files from a directory

        Args:
            directory: Directory path
            pattern: Glob pattern (e.g., '*.mp3', '**/*.wav' for recursive)
        """
        dir_path = Path(directory)
        if not dir_path.exists():
            print(f"Error: Directory not found: {directory}")
            return

        # Common audio extensions
        audio_extensions = {'.mp3', '.wav', '.flac', '.m4a', '.ogg', '.aac'}

        # Find all audio files matching pattern
        files = []
        for file_path in dir_path.glob(pattern):
            if file_path.suffix.lower() in audio_extensions and file_path.is_file():
                files.append(str(file_path))

        if files:
            print(f"Found {len(files)} audio files in {directory}")
            self.add_files(files)
        else:
            print(f"No audio files found in {directory} matching pattern '{pattern}'")

    def process(self, verbose: bool = True) -> Dict[str, any]:
        """
        Process all jobs in the batch

        Args:
            verbose: Print progress information

        Returns:
            Summary statistics
        """
        if not self.jobs:
            print("No files to process!")
            return {}

        # Initialize separator once (model loads once, used for all files)
        if verbose:
            print(f"\n🎵 Batch Processing: {len(self.jobs)} files")
            print(f"Tier: {self.tier.upper()}")
            print(f"Skip existing: {self.skip_existing}")
            print(f"Quality analysis: {self.analyze_quality}")
            print("=" * 60)

        try:
            self.separator = StemSeparator.from_tier(tier=self.tier, device=self.device)
        except Exception as e:
            print(f"Error initializing separator: {e}")
            return {}

        self.start_time = time.time()

        # Process each job
        jobs_to_process = [j for j in self.jobs if j.status == 'pending']

        if TQDM_AVAILABLE and not verbose:
            iterator = tqdm(jobs_to_process, desc="Processing")
        else:
            iterator = jobs_to_process

        for i, job in enumerate(iterator, 1):
            if verbose and not TQDM_AVAILABLE:
                print(f"\n[{i}/{len(jobs_to_process)}] Processing: {Path(job.input_path).name}")

            job.status = 'processing'
            job_start_time = time.time()

            try:
                result = self.separator.separate(
                    audio_path=job.input_path,
                    output_dir=job.output_dir,
                    format='wav',
                    verbose=verbose,
                    analyze_quality=self.analyze_quality
                )

                job.processing_time = time.time() - job_start_time

                if result['status'] == 'success':
                    job.status = 'completed'

                    # Extract quality info if available
                    if 'quality_report' in result and result['quality_report']:
                        qr = result['quality_report']
                        job.quality_score = qr.overall_quality
                        job.issues_found = len(qr.issues)
                        job.recommended_tier = qr.recommended_tier
                else:
                    job.status = 'failed'
                    job.error_message = result.get('error', 'Unknown error')

            except Exception as e:
                job.status = 'failed'
                job.error_message = str(e)
                job.processing_time = time.time() - job_start_time

                if verbose:
                    print(f"  Error: {e}")

        # Generate summary
        summary = self._generate_summary()

        if verbose:
            print("\n" + "=" * 60)
            print("Batch Processing Complete!")
            print("=" * 60)
            self._print_summary(summary)

        return summary

    def _generate_summary(self) -> Dict[str, any]:
        """Generate summary statistics"""
        total_time = time.time() - self.start_time if self.start_time else 0

        completed = [j for j in self.jobs if j.status == 'completed']
        failed = [j for j in self.jobs if j.status == 'failed']
        skipped = [j for j in self.jobs if j.status == 'skipped']

        avg_quality = sum(j.quality_score for j in completed if j.quality_score) / len(completed) if completed else 0
        avg_time = sum(j.processing_time for j in completed if j.processing_time) / len(completed) if completed else 0
        total_issues = sum(j.issues_found for j in completed)

        # Count tier recommendations
        upgrade_needed = sum(1 for j in completed if j.recommended_tier)

        return {
            'total_files': len(self.jobs),
            'completed': len(completed),
            'failed': len(failed),
            'skipped': len(skipped),
            'total_processing_time': total_time,
            'avg_quality_score': avg_quality,
            'avg_processing_time': avg_time,
            'total_issues_found': total_issues,
            'files_needing_upgrade': upgrade_needed,
            'tier_used': self.tier
        }

    def _print_summary(self, summary: Dict[str, any]):
        """Print summary statistics"""
        print(f"\nFiles Processed: {summary['completed']}/{summary['total_files']}")
        if summary['skipped'] > 0:
            print(f"  Skipped (already processed): {summary['skipped']}")
        if summary['failed'] > 0:
            print(f"  Failed: {summary['failed']}")

        print(f"\nTotal Time: {summary['total_processing_time']:.1f}s")
        print(f"Average Time per File: {summary['avg_processing_time']:.1f}s")

        if summary['completed'] > 0:
            print(f"\nAverage Quality Score: {summary['avg_quality_score']:.1f}/100")
            print(f"Total Issues Found: {summary['total_issues_found']}")

            if summary['files_needing_upgrade'] > 0:
                print(f"\n💡 {summary['files_needing_upgrade']} files could benefit from a higher tier")

    def export_csv(self, output_path: str):
        """Export results to CSV file"""
        with open(output_path, 'w', newline='') as f:
            if not self.jobs:
                return

            fieldnames = list(self.jobs[0].to_dict().keys())
            writer = csv.DictWriter(f, fieldnames=fieldnames)

            writer.writeheader()
            for job in self.jobs:
                writer.writerow(job.to_dict())

        print(f"Exported results to: {output_path}")

    def export_json(self, output_path: str):
        """Export results to JSON file"""
        data = {
            'batch_info': {
                'tier': self.tier,
                'timestamp': datetime.now().isoformat(),
                'total_files': len(self.jobs)
            },
            'summary': self._generate_summary(),
            'jobs': [job.to_dict() for job in self.jobs]
        }

        with open(output_path, 'w') as f:
            json.dump(data, f, indent=2)

        print(f"Exported results to: {output_path}")


def main():
    """CLI for batch processing"""
    import argparse

    parser = argparse.ArgumentParser(
        description='Batch process multiple audio files for stem separation',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
Examples:
  # Process all MP3s in a directory
  python batch_processor.py music/*.mp3 --tier fast

  # Process entire directory recursively
  python batch_processor.py --directory ./music --pattern "**/*.mp3"

  # Skip already processed files and export report
  python batch_processor.py music/*.mp3 --skip-existing --csv results.csv

  # Use slow tier for best quality
  python batch_processor.py music/*.mp3 --tier slow --output ./stems
        '''
    )

    parser.add_argument(
        'files',
        nargs='*',
        help='Audio files to process'
    )

    parser.add_argument(
        '--directory', '-d',
        help='Process all audio files in directory'
    )

    parser.add_argument(
        '--pattern', '-p',
        default='*',
        help='Glob pattern for directory search (default: *)'
    )

    parser.add_argument(
        '--tier', '-t',
        choices=['fast', 'medium', 'slow'],
        default='fast',
        help='Quality tier (default: fast)'
    )

    parser.add_argument(
        '--output', '-o',
        help='Base output directory (default: same as input)'
    )

    parser.add_argument(
        '--skip-existing',
        action='store_true',
        default=True,
        help='Skip files that already have output directories (default: true)'
    )

    parser.add_argument(
        '--no-skip',
        action='store_true',
        help='Process all files even if already processed'
    )

    parser.add_argument(
        '--no-analysis',
        action='store_true',
        help='Skip quality analysis (faster)'
    )

    parser.add_argument(
        '--csv',
        help='Export results to CSV file'
    )

    parser.add_argument(
        '--json',
        help='Export results to JSON file'
    )

    parser.add_argument(
        '--quiet', '-q',
        action='store_true',
        help='Minimal output (requires tqdm)'
    )

    args = parser.parse_args()

    # Create processor
    processor = BatchProcessor(
        tier=args.tier,
        output_base_dir=args.output,
        skip_existing=not args.no_skip,
        analyze_quality=not args.no_analysis
    )

    # Add files
    if args.directory:
        processor.add_directory(args.directory, args.pattern)
    elif args.files:
        processor.add_files(args.files)
    else:
        parser.print_help()
        return 1

    # Process
    summary = processor.process(verbose=not args.quiet)

    # Export if requested
    if args.csv:
        processor.export_csv(args.csv)

    if args.json:
        processor.export_json(args.json)

    return 0 if summary.get('failed', 0) == 0 else 1


if __name__ == '__main__':
    sys.exit(main())
