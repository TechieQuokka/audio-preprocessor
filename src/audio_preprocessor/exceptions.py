"""
Custom exceptions for audio preprocessing.
"""


class AudioPreprocessingError(Exception):
    """Base exception for all audio preprocessing errors."""
    pass


class AudioFileError(AudioPreprocessingError):
    """Base exception for audio file-related errors."""
    pass


class FileNotFoundError(AudioFileError):
    """Raised when the audio file does not exist."""

    def __init__(self, file_path: str):
        self.file_path = file_path
        super().__init__(f"Audio file not found: {file_path}")


class InvalidFormatError(AudioFileError):
    """Raised when the audio file format is invalid or unsupported."""

    def __init__(self, file_path: str, format_info: str = ""):
        self.file_path = file_path
        self.format_info = format_info
        message = f"Invalid or unsupported audio format: {file_path}"
        if format_info:
            message += f" ({format_info})"
        super().__init__(message)


class CorruptedFileError(AudioFileError):
    """Raised when the audio file is corrupted or cannot be read."""

    def __init__(self, file_path: str, original_error: Exception = None):
        self.file_path = file_path
        self.original_error = original_error
        message = f"Corrupted audio file: {file_path}"
        if original_error:
            message += f" (Error: {str(original_error)})"
        super().__init__(message)


class AudioProcessingError(AudioPreprocessingError):
    """Base exception for audio processing-related errors."""
    pass


class ResamplingError(AudioProcessingError):
    """Raised when audio resampling fails."""

    def __init__(self, from_sr: int, to_sr: int, original_error: Exception = None):
        self.from_sr = from_sr
        self.to_sr = to_sr
        self.original_error = original_error
        message = f"Failed to resample from {from_sr}Hz to {to_sr}Hz"
        if original_error:
            message += f" (Error: {str(original_error)})"
        super().__init__(message)


class NormalizationError(AudioProcessingError):
    """Raised when audio normalization fails."""

    def __init__(self, method: str, original_error: Exception = None):
        self.method = method
        self.original_error = original_error
        message = f"Failed to normalize audio using method '{method}'"
        if original_error:
            message += f" (Error: {str(original_error)})"
        super().__init__(message)


class ConfigurationError(AudioPreprocessingError):
    """Raised when configuration is invalid or missing."""

    def __init__(self, message: str, config_key: str = None):
        self.config_key = config_key
        full_message = f"Configuration error: {message}"
        if config_key:
            full_message += f" (Key: {config_key})"
        super().__init__(full_message)


class OutputError(AudioPreprocessingError):
    """Raised when output file operations fail."""

    def __init__(self, file_path: str, operation: str, original_error: Exception = None):
        self.file_path = file_path
        self.operation = operation
        self.original_error = original_error
        message = f"Failed to {operation}: {file_path}"
        if original_error:
            message += f" (Error: {str(original_error)})"
        super().__init__(message)
