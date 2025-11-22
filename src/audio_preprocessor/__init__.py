"""
Audio Preprocessor for Movie Subtitle Generation System.

This package provides audio preprocessing capabilities for preparing
WAV files for ASR (Automatic Speech Recognition) processing.
"""

__version__ = "0.1.0"
__author__ = "Audio Transcription Team"

from audio_preprocessor.pipeline import PreprocessingPipeline
from audio_preprocessor.models import AudioMetadata, PreprocessingInfo

__all__ = [
    "PreprocessingPipeline",
    "AudioMetadata",
    "PreprocessingInfo",
]
