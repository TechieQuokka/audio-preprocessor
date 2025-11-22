"""
Data models for audio preprocessing.
"""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Optional
import numpy as np


@dataclass(frozen=True)
class AudioMetadata:
    """
    Metadata extracted from the original audio file.

    Attributes:
        path: Absolute path to the audio file
        filename: Name of the audio file
        size_bytes: File size in bytes
        duration_seconds: Audio duration in seconds
        original_sample_rate: Original sample rate (Hz)
        original_channels: Number of audio channels
        original_bit_depth: Bit depth (8, 16, 24, 32)
        format: Audio format (e.g., 'wav', 'mp3')
    """
    path: str
    filename: str
    size_bytes: int
    duration_seconds: float
    original_sample_rate: int
    original_channels: int
    original_bit_depth: int
    format: str

    def to_dict(self) -> dict:
        """Convert to dictionary for JSON serialization."""
        return {
            "path": self.path,
            "filename": self.filename,
            "size_bytes": self.size_bytes,
            "duration_seconds": self.duration_seconds,
            "original_sample_rate": self.original_sample_rate,
            "original_channels": self.original_channels,
            "original_bit_depth": self.original_bit_depth,
            "format": self.format,
        }


@dataclass(frozen=True)
class PreprocessingInfo:
    """
    Information about the preprocessing operations performed.

    Attributes:
        target_sample_rate: Target sample rate (Hz) after resampling
        target_channels: Target number of channels after conversion
        normalization_method: Method used for normalization ('peak' or 'rms')
        processed_at: ISO timestamp when processing occurred
    """
    target_sample_rate: int = 16000
    target_channels: int = 1
    normalization_method: str = "peak"
    processed_at: str = field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat()
    )

    def to_dict(self) -> dict:
        """Convert to dictionary for JSON serialization."""
        return {
            "target_sample_rate": self.target_sample_rate,
            "target_channels": self.target_channels,
            "normalization_method": self.normalization_method,
            "processed_at": self.processed_at,
        }


@dataclass
class PreprocessingResult:
    """
    Result of audio preprocessing operation.

    Attributes:
        preprocessed_audio: Audio data as numpy array (samples,)
        metadata: Original audio file metadata
        preprocessing_info: Information about preprocessing operations
        output_files: Optional dictionary of output file paths
    """
    preprocessed_audio: np.ndarray
    metadata: AudioMetadata
    preprocessing_info: PreprocessingInfo
    output_files: Optional[dict] = None

    def to_dict(self, include_audio: bool = False) -> dict:
        """
        Convert to dictionary for JSON serialization.

        Args:
            include_audio: If True, include audio data shape info

        Returns:
            Dictionary representation
        """
        result = {
            "input_file": self.metadata.to_dict(),
            "preprocessing_info": self.preprocessing_info.to_dict(),
        }

        if include_audio:
            result["audio_shape"] = self.preprocessed_audio.shape
            result["audio_dtype"] = str(self.preprocessed_audio.dtype)

        if self.output_files:
            result["output_files"] = self.output_files

        return result
