"""
Output building and file saving operations.
"""

import json
import logging
from pathlib import Path
from typing import Optional
import numpy as np
import soundfile as sf
from tqdm import tqdm

from audio_preprocessor.models import (
    AudioMetadata,
    PreprocessingInfo,
    PreprocessingResult
)
from audio_preprocessor.exceptions import OutputError


logger = logging.getLogger(__name__)


class OutputBuilder:
    """
    Builds and saves preprocessing outputs.
    """

    def __init__(
        self,
        audio_format: str = "wav",
        audio_subtype: str = "PCM_16",
        json_indent: int = 2,
        show_progress: bool = True
    ):
        """
        Initialize OutputBuilder.

        Args:
            audio_format: Output audio format (e.g., 'wav')
            audio_subtype: Audio subtype (e.g., 'PCM_16', 'FLOAT')
            json_indent: Indentation for JSON output
            show_progress: If True, display saving progress
        """
        self.audio_format = audio_format
        self.audio_subtype = audio_subtype
        self.json_indent = json_indent
        self.show_progress = show_progress

    def build_result(
        self,
        audio: np.ndarray,
        metadata: AudioMetadata,
        preprocessing_info: PreprocessingInfo
    ) -> PreprocessingResult:
        """
        Build preprocessing result object.

        Args:
            audio: Preprocessed audio data
            metadata: Original file metadata
            preprocessing_info: Preprocessing information

        Returns:
            PreprocessingResult object
        """
        return PreprocessingResult(
            preprocessed_audio=audio,
            metadata=metadata,
            preprocessing_info=preprocessing_info
        )

    def save_outputs(
        self,
        result: PreprocessingResult,
        output_dir: Path,
        base_name: Optional[str] = None
    ) -> dict:
        """
        Save preprocessed audio and metadata to files.

        Args:
            result: Preprocessing result to save
            output_dir: Output directory path
            base_name: Base name for output files (without extension).
                      If None, uses original filename.

        Returns:
            Dictionary with output file paths

        Raises:
            OutputError: If saving fails
        """
        # Create output directory if it doesn't exist
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)

        # Determine base name
        if base_name is None:
            original_path = Path(result.metadata.filename)
            base_name = original_path.stem

        # Define output file paths (same name as input, different extension only)
        audio_path = output_dir / f"{base_name}.{self.audio_format}"
        metadata_path = output_dir / f"{base_name}.json"

        # Save audio file
        self._save_audio(result.preprocessed_audio, audio_path, result.preprocessing_info.target_sample_rate)

        # Save metadata JSON
        self._save_metadata(result, metadata_path)

        output_files = {
            "preprocessed_audio": str(audio_path),
            "metadata": str(metadata_path)
        }

        logger.info(f"Outputs saved to: {output_dir}")

        return output_files

    def _save_audio(self, audio: np.ndarray, path: Path, sr: int) -> None:
        """Save audio to file."""
        try:
            if self.show_progress:
                with tqdm(total=1, desc="Saving preprocessed audio", unit="file") as pbar:
                    sf.write(
                        str(path),
                        audio,
                        sr,
                        subtype=self.audio_subtype
                    )
                    pbar.update(1)
            else:
                sf.write(
                    str(path),
                    audio,
                    sr,
                    subtype=self.audio_subtype
                )

            logger.info(f"Audio saved: {path.name}")

        except Exception as e:
            logger.error(f"Failed to save audio: {e}")
            raise OutputError(str(path), "save audio", e)

    def _save_metadata(self, result: PreprocessingResult, path: Path) -> None:
        """Save metadata to JSON file."""
        try:
            # Build JSON structure
            json_data = result.to_dict(include_audio=False)

            # Add output file paths
            json_data["output_files"] = {
                "preprocessed_audio": str(path.parent / f"{path.stem}.{self.audio_format}"),
                "metadata": str(path)
            }

            # Write JSON file
            with open(path, 'w', encoding='utf-8') as f:
                json.dump(json_data, f, indent=self.json_indent, ensure_ascii=False)

            logger.info(f"Metadata saved: {path.name}")

        except Exception as e:
            logger.error(f"Failed to save metadata: {e}")
            raise OutputError(str(path), "save metadata", e)
