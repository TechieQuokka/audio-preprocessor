"""
Unit tests for custom exceptions.
"""

import pytest

from audio_preprocessor.exceptions import (
    AudioPreprocessingError,
    FileNotFoundError,
    InvalidFormatError,
    CorruptedFileError,
    ResamplingError,
    NormalizationError,
    ConfigurationError,
    OutputError
)


class TestExceptions:
    """Tests for custom exceptions."""

    def test_file_not_found_error(self):
        """Test FileNotFoundError."""
        error = FileNotFoundError("/path/to/file.wav")

        assert error.file_path == "/path/to/file.wav"
        assert "not found" in str(error).lower()

    def test_invalid_format_error(self):
        """Test InvalidFormatError."""
        error = InvalidFormatError("/path/to/file.xyz", "unsupported")

        assert error.file_path == "/path/to/file.xyz"
        assert "unsupported" in str(error).lower()

    def test_resampling_error(self):
        """Test ResamplingError."""
        original_error = ValueError("test error")
        error = ResamplingError(48000, 16000, original_error)

        assert error.from_sr == 48000
        assert error.to_sr == 16000
        assert error.original_error == original_error

    def test_configuration_error(self):
        """Test ConfigurationError."""
        error = ConfigurationError("invalid value", "test_key")

        assert error.config_key == "test_key"
        assert "invalid value" in str(error).lower()


# Placeholder for more comprehensive exception tests
