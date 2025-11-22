"""
Audio file loading and validation.
"""

import logging
from pathlib import Path
from typing import Tuple
import numpy as np
import librosa
from tqdm import tqdm

from audio_preprocessor.exceptions import (
    FileNotFoundError,
    InvalidFormatError,
    CorruptedFileError
)


logger = logging.getLogger(__name__)


class AudioLoader:
    """
    Handles loading and validation of audio files.
    """

    # Supported audio formats
    SUPPORTED_FORMATS = {'.wav', '.mp3', '.flac', '.ogg', '.m4a'}

    def __init__(self, show_progress: bool = True):
        """
        Initialize AudioLoader.

        Args:
            show_progress: If True, display loading progress bar
        """
        self.show_progress = show_progress

    def load(self, file_path: str, sr: int = None) -> Tuple[np.ndarray, int]:
        """
        Load audio file and return audio data with sample rate.

        Args:
            file_path: Path to audio file
            sr: Target sample rate (if None, uses original)

        Returns:
            Tuple of (audio_data, sample_rate)

        Raises:
            FileNotFoundError: If file doesn't exist
            InvalidFormatError: If file format is unsupported
            CorruptedFileError: If file cannot be read
        """
        path = Path(file_path)

        # Validate file exists
        if not path.exists():
            raise FileNotFoundError(str(path.absolute()))

        # Validate file format
        if path.suffix.lower() not in self.SUPPORTED_FORMATS:
            raise InvalidFormatError(
                str(path.absolute()),
                f"Supported formats: {', '.join(self.SUPPORTED_FORMATS)}"
            )

        logger.info(f"Loading audio file: {path.name}")

        try:
            # Load audio with progress bar
            if self.show_progress:
                with tqdm(total=1, desc="Loading audio", unit="file") as pbar:
                    audio, sample_rate = librosa.load(
                        str(path),
                        sr=sr,
                        mono=False  # Keep original channels for now
                    )
                    pbar.update(1)
            else:
                audio, sample_rate = librosa.load(
                    str(path),
                    sr=sr,
                    mono=False
                )

            logger.info(
                f"Loaded audio: shape={audio.shape}, sr={sample_rate}Hz"
            )

            return audio, sample_rate

        except Exception as e:
            logger.error(f"Failed to load audio file: {e}")
            raise CorruptedFileError(str(path.absolute()), e)

    def validate_file(self, file_path: str) -> bool:
        """
        Validate that file exists and has supported format.

        Args:
            file_path: Path to audio file

        Returns:
            True if file is valid

        Raises:
            FileNotFoundError: If file doesn't exist
            InvalidFormatError: If file format is unsupported
        """
        path = Path(file_path)

        if not path.exists():
            raise FileNotFoundError(str(path.absolute()))

        if path.suffix.lower() not in self.SUPPORTED_FORMATS:
            raise InvalidFormatError(
                str(path.absolute()),
                f"Supported formats: {', '.join(self.SUPPORTED_FORMATS)}"
            )

        return True
