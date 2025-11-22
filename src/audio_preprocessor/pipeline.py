"""
Main preprocessing pipeline that coordinates all components.
"""

import logging
from pathlib import Path
from typing import Optional

from audio_preprocessor.config import Config
from audio_preprocessor.models import PreprocessingInfo, PreprocessingResult
from audio_preprocessor.core.loader import AudioLoader
from audio_preprocessor.core.metadata import MetadataExtractor
from audio_preprocessor.core.processor import AudioProcessor
from audio_preprocessor.core.builder import OutputBuilder


logger = logging.getLogger(__name__)


class PreprocessingPipeline:
    """
    Main preprocessing pipeline that coordinates all components.

    This pipeline:
    1. Loads audio file
    2. Extracts metadata
    3. Processes audio (resample, mono, normalize)
    4. Builds result and optionally saves outputs
    """

    def __init__(
        self,
        config: Optional[Config] = None,
        show_progress: bool = True,
        loader: Optional[AudioLoader] = None,
        metadata_extractor: Optional[MetadataExtractor] = None,
        processor: Optional[AudioProcessor] = None,
        builder: Optional[OutputBuilder] = None
    ):
        """
        Initialize preprocessing pipeline.

        Args:
            config: Configuration object. If None, uses default config.
            show_progress: If True, display progress bars
            loader: Custom AudioLoader instance (for testing/customization)
            metadata_extractor: Custom MetadataExtractor instance
            processor: Custom AudioProcessor instance
            builder: Custom OutputBuilder instance
        """
        # Use default config if not provided
        if config is None:
            from audio_preprocessor.config import get_default_config
            config = get_default_config()

        self.config = config

        # Initialize components (use injected or create new)
        self.loader = loader or AudioLoader(show_progress=show_progress)
        self.metadata_extractor = metadata_extractor or MetadataExtractor()
        self.processor = processor or AudioProcessor(
            target_sr=config.target_sample_rate,
            target_channels=config.target_channels,
            normalization_method=config.normalization_method,
            show_progress=show_progress
        )
        self.builder = builder or OutputBuilder(
            audio_format=config.audio_format,
            audio_subtype=config.audio_subtype,
            json_indent=config.json_indent,
            show_progress=show_progress
        )

    def process(
        self,
        input_path: str,
        output_dir: Optional[str] = None,
        output_basename: Optional[str] = None,
        save_outputs: bool = True
    ) -> PreprocessingResult:
        """
        Process audio file through complete preprocessing pipeline.

        Args:
            input_path: Path to input audio file
            output_dir: Output directory for saving files.
                       If None, saves to same directory as input.
            output_basename: Base name for output files (without extension).
                           If None, uses input filename.
            save_outputs: If True, saves preprocessed audio and metadata to files

        Returns:
            PreprocessingResult object

        Raises:
            Various exceptions from component operations
        """
        logger.info(f"Starting preprocessing pipeline: {input_path}")

        # Step 1: Validate and extract metadata
        logger.info("Step 1: Extracting metadata")
        self.loader.validate_file(input_path)
        metadata = self.metadata_extractor.extract(input_path)

        # Step 2: Load audio
        logger.info("Step 2: Loading audio")
        audio, sr = self.loader.load(input_path)

        # Step 3: Process audio
        logger.info("Step 3: Processing audio")
        processed_audio = self.processor.process(audio, sr)

        # Step 4: Build result
        logger.info("Step 4: Building result")
        preprocessing_info = PreprocessingInfo(
            target_sample_rate=self.processor.target_sr,
            target_channels=self.processor.target_channels,
            normalization_method=self.processor.normalization_method
        )
        result = self.builder.build_result(
            audio=processed_audio,
            metadata=metadata,
            preprocessing_info=preprocessing_info
        )

        # Step 5: Save outputs (if requested)
        if save_outputs:
            logger.info("Step 5: Saving outputs")

            # Determine output directory
            if output_dir is None:
                output_dir = Path(input_path).parent
            else:
                output_dir = Path(output_dir)

            # Save outputs
            output_files = self.builder.save_outputs(
                result=result,
                output_dir=output_dir,
                base_name=output_basename
            )

            # Update result with output file paths
            result.output_files = output_files

            logger.info(f"Preprocessing complete! Outputs saved to: {output_dir}")
        else:
            logger.info("Preprocessing complete (outputs not saved)")

        return result


def preprocess_audio(
    input_path: str,
    output_dir: Optional[str] = None,
    output_basename: Optional[str] = None,
    config_path: Optional[str] = None,
    normalization_method: Optional[str] = None,
    quiet: bool = False
) -> PreprocessingResult:
    """
    Convenience function for basic audio preprocessing.

    Args:
        input_path: Path to input audio file
        output_dir: Output directory. If None, uses input file directory.
        output_basename: Base name for output files (without extension). If None, uses input filename.
        config_path: Path to custom config file. If None, uses default.
        normalization_method: Override normalization method ('peak' or 'rms')
        quiet: If True, suppress progress output and logging

    Returns:
        PreprocessingResult object

    Example:
        >>> result = preprocess_audio("movie.wav", output_dir="./output", output_basename="output")
        >>> print(result.metadata.duration_seconds)
        7200.5
    """
    # Load configuration
    if config_path:
        config = Config(Path(config_path))
    else:
        from audio_preprocessor.config import get_default_config
        config = get_default_config()

    # Setup logging
    config.setup_logging(quiet=quiet)

    # Override normalization method if specified
    if normalization_method:
        # Create modified config (Note: Config is currently immutable)
        # For now, we'll pass it to AudioProcessor directly
        pass

    # Create and run pipeline
    pipeline = PreprocessingPipeline(
        config=config,
        show_progress=not quiet
    )

    # Override processor if normalization method specified
    if normalization_method:
        pipeline.processor = AudioProcessor(
            target_sr=config.target_sample_rate,
            target_channels=config.target_channels,
            normalization_method=normalization_method,
            show_progress=not quiet
        )

    result = pipeline.process(
        input_path=input_path,
        output_dir=output_dir,
        output_basename=output_basename,
        save_outputs=True
    )

    return result
