"""
Command-line interface for audio preprocessing.
"""

import argparse
import sys
import logging
from pathlib import Path

from audio_preprocessor import __version__
from audio_preprocessor.pipeline import preprocess_audio
from audio_preprocessor.exceptions import AudioPreprocessingError


def create_parser() -> argparse.ArgumentParser:
    """Create argument parser for CLI."""
    parser = argparse.ArgumentParser(
        prog="audio-preprocess",
        description="Preprocess audio files for ASR (Automatic Speech Recognition)",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Basic usage
  audio-preprocess --input input.wav --output /path/to/output.wav

  # Specify normalization method
  audio-preprocess --input input.wav --output /path/to/output.wav --normalize rms

  # Use custom configuration
  audio-preprocess --input input.wav --output /path/to/output.wav --config my_config.yaml

  # Quiet mode (no progress output)
  audio-preprocess --input input.wav --output /path/to/output.wav --quiet

Output:
  - /path/to/output.wav   : Preprocessed audio (16kHz mono)
  - /path/to/output.json  : File metadata and processing info
        """
    )

    # Required arguments
    parser.add_argument(
        "--input",
        type=str,
        required=True,
        help="Input audio file path (WAV, MP3, FLAC, OGG, M4A)"
    )

    parser.add_argument(
        "--output",
        type=str,
        required=True,
        help="Output file path (e.g., /path/to/output.wav). JSON will be saved as .json"
    )

    # Optional arguments
    parser.add_argument(
        "--normalize",
        type=str,
        choices=["peak", "rms"],
        default=None,
        help="Normalization method (default: peak)"
    )

    parser.add_argument(
        "--config",
        type=str,
        default=None,
        help="Path to custom configuration YAML file"
    )

    parser.add_argument(
        "-q", "--quiet",
        action="store_true",
        help="Suppress progress output and logging"
    )

    parser.add_argument(
        "-v", "--version",
        action="version",
        version=f"%(prog)s {__version__}"
    )

    return parser


def main():
    """Main CLI entry point."""
    parser = create_parser()
    args = parser.parse_args()

    # Validate input file exists
    input_path = Path(args.input)
    if not input_path.exists():
        print(f"Error: Input file not found: {args.input}", file=sys.stderr)
        return 1

    # Parse output path
    output_path = Path(args.output)
    output_dir = output_path.parent
    output_basename = output_path.stem  # filename without extension

    # Create output directory if needed
    try:
        output_dir.mkdir(parents=True, exist_ok=True)
    except Exception as e:
        print(f"Error: Cannot create output directory: {e}", file=sys.stderr)
        return 1

    # Run preprocessing
    try:
        if not args.quiet:
            print(f"Audio Preprocessor v{__version__}")
            print(f"Input: {args.input}")
            print(f"Output: {args.output}")
            print()

        result = preprocess_audio(
            input_path=str(input_path),
            output_dir=str(output_dir),
            output_basename=output_basename,
            config_path=args.config,
            normalization_method=args.normalize,
            quiet=args.quiet
        )

        # Print success message
        if not args.quiet:
            print()
            print("✓ Preprocessing complete!")
            print(f"  - Audio: {result.output_files['preprocessed_audio']}")
            print(f"  - Metadata: {result.output_files['metadata']}")
            print()
            print(f"Duration: {result.metadata.duration_seconds:.2f}s")
            print(f"Sample rate: {result.metadata.original_sample_rate}Hz → {result.preprocessing_info.target_sample_rate}Hz")
            print(f"Channels: {result.metadata.original_channels}ch → {result.preprocessing_info.target_channels}ch")
            print(f"Normalization: {result.preprocessing_info.normalization_method}")

        return 0

    except AudioPreprocessingError as e:
        # Handled preprocessing errors
        print(f"Error: {e}", file=sys.stderr)
        if not args.quiet:
            logging.exception("Preprocessing failed")
        return 1

    except KeyboardInterrupt:
        print("\nInterrupted by user", file=sys.stderr)
        return 130

    except Exception as e:
        # Unexpected errors
        print(f"Unexpected error: {e}", file=sys.stderr)
        if not args.quiet:
            logging.exception("Unexpected error occurred")
        return 1


if __name__ == "__main__":
    sys.exit(main())
