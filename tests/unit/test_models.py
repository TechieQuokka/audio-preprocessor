"""
Unit tests for data models.
"""

import pytest
from datetime import datetime, timezone
import numpy as np

from audio_preprocessor.models import (
    AudioMetadata,
    PreprocessingInfo,
    PreprocessingResult
)


class TestAudioMetadata:
    """Tests for AudioMetadata model."""

    def test_create_metadata(self):
        """Test creating AudioMetadata instance."""
        metadata = AudioMetadata(
            path="/test/audio.wav",
            filename="audio.wav",
            size_bytes=1024000,
            duration_seconds=60.5,
            original_sample_rate=48000,
            original_channels=2,
            original_bit_depth=16,
            format="wav"
        )

        assert metadata.path == "/test/audio.wav"
        assert metadata.duration_seconds == 60.5
        assert metadata.original_sample_rate == 48000

    def test_to_dict(self):
        """Test converting metadata to dictionary."""
        metadata = AudioMetadata(
            path="/test/audio.wav",
            filename="audio.wav",
            size_bytes=1024000,
            duration_seconds=60.5,
            original_sample_rate=48000,
            original_channels=2,
            original_bit_depth=16,
            format="wav"
        )

        data = metadata.to_dict()

        assert isinstance(data, dict)
        assert data["filename"] == "audio.wav"
        assert data["duration_seconds"] == 60.5


class TestPreprocessingInfo:
    """Tests for PreprocessingInfo model."""

    def test_defaults(self):
        """Test default values."""
        info = PreprocessingInfo()

        assert info.target_sample_rate == 16000
        assert info.target_channels == 1
        assert info.normalization_method == "peak"
        assert info.processed_at is not None

    def test_custom_values(self):
        """Test custom values."""
        timestamp = datetime.now(timezone.utc).isoformat()
        info = PreprocessingInfo(
            target_sample_rate=22050,
            target_channels=2,
            normalization_method="rms",
            processed_at=timestamp
        )

        assert info.target_sample_rate == 22050
        assert info.normalization_method == "rms"


# Placeholder for more comprehensive tests
# TODO: Add tests for PreprocessingResult
