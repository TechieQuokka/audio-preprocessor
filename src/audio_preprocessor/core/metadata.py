"""
Audio metadata extraction.
"""

import logging
from pathlib import Path
import soundfile as sf

from audio_preprocessor.models import AudioMetadata
from audio_preprocessor.exceptions import CorruptedFileError


logger = logging.getLogger(__name__)


class MetadataExtractor:
    """
    Extracts metadata from audio files.
    """

    def extract(self, file_path: str) -> AudioMetadata:
        """
        Extract metadata from audio file.

        Args:
            file_path: Path to audio file

        Returns:
            AudioMetadata object with file information

        Raises:
            CorruptedFileError: If metadata cannot be extracted
        """
        path = Path(file_path).absolute()

        logger.info(f"Extracting metadata from: {path.name}")

        try:
            # Get file info using soundfile
            info = sf.info(str(path))

            # Get file size
            size_bytes = path.stat().st_size

            # Extract format (extension without dot)
            file_format = path.suffix.lstrip('.').lower()

            # Create metadata object
            metadata = AudioMetadata(
                path=str(path),
                filename=path.name,
                size_bytes=size_bytes,
                duration_seconds=info.duration,
                original_sample_rate=info.samplerate,
                original_channels=info.channels,
                original_bit_depth=info.subtype_info.bits_per_sample if hasattr(info.subtype_info, 'bits_per_sample') else 16,
                format=file_format
            )

            logger.info(
                f"Metadata extracted: {metadata.duration_seconds:.2f}s, "
                f"{metadata.original_sample_rate}Hz, "
                f"{metadata.original_channels}ch, "
                f"{metadata.size_bytes / 1024 / 1024:.2f}MB"
            )

            return metadata

        except Exception as e:
            logger.error(f"Failed to extract metadata: {e}")
            raise CorruptedFileError(str(path), e)
