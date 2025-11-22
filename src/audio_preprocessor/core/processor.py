"""
Audio processing operations (resampling, mono conversion, normalization).
"""

import logging
from typing import Literal
import numpy as np
import librosa
from tqdm import tqdm

from audio_preprocessor.exceptions import ResamplingError, NormalizationError


logger = logging.getLogger(__name__)


class AudioProcessor:
    """
    Handles audio processing operations.
    """

    def __init__(
        self,
        target_sr: int = 16000,
        target_channels: int = 1,
        normalization_method: Literal["peak", "rms"] = "peak",
        show_progress: bool = True
    ):
        """
        Initialize AudioProcessor.

        Args:
            target_sr: Target sample rate in Hz
            target_channels: Target number of channels (1=mono, 2=stereo)
            normalization_method: Normalization method ('peak' or 'rms')
            show_progress: If True, display processing progress
        """
        self.target_sr = target_sr
        self.target_channels = target_channels
        self.normalization_method = normalization_method
        self.show_progress = show_progress

    def process(self, audio: np.ndarray, sr: int) -> np.ndarray:
        """
        Process audio: resample, convert to mono, normalize.

        Args:
            audio: Audio data (shape: (samples,) or (channels, samples))
            sr: Original sample rate

        Returns:
            Processed audio array

        Raises:
            ResamplingError: If resampling fails
            NormalizationError: If normalization fails
        """
        logger.info(
            f"Processing audio: {audio.shape}, {sr}Hz → "
            f"{self.target_sr}Hz, {self.target_channels}ch"
        )

        # Step 1: Resample
        if sr != self.target_sr:
            audio = self._resample(audio, sr, self.target_sr)
        else:
            logger.info("Skipping resampling (already at target rate)")

        # Step 2: Convert to mono if needed
        if self.target_channels == 1:
            audio = self._convert_to_mono(audio)
        else:
            logger.info("Skipping mono conversion")

        # Step 3: Normalize
        audio = self._normalize(audio)

        logger.info(f"Processing complete: shape={audio.shape}")

        return audio

    def _resample(self, audio: np.ndarray, orig_sr: int, target_sr: int) -> np.ndarray:
        """Resample audio to target sample rate."""
        try:
            if self.show_progress:
                with tqdm(total=1, desc=f"Resampling to {target_sr}Hz", unit="op") as pbar:
                    resampled = librosa.resample(
                        audio,
                        orig_sr=orig_sr,
                        target_sr=target_sr
                    )
                    pbar.update(1)
            else:
                resampled = librosa.resample(
                    audio,
                    orig_sr=orig_sr,
                    target_sr=target_sr
                )

            logger.info(f"Resampled: {orig_sr}Hz → {target_sr}Hz")
            return resampled

        except Exception as e:
            logger.error(f"Resampling failed: {e}")
            raise ResamplingError(orig_sr, target_sr, e)

    def _convert_to_mono(self, audio: np.ndarray) -> np.ndarray:
        """Convert audio to mono."""
        if audio.ndim == 1:
            # Already mono
            logger.info("Audio is already mono")
            return audio

        elif audio.ndim == 2:
            # Stereo or multi-channel
            if audio.shape[0] <= 2:
                # Standard stereo (2, samples)
                if self.show_progress:
                    with tqdm(total=1, desc="Converting to mono", unit="op") as pbar:
                        mono = librosa.to_mono(audio)
                        pbar.update(1)
                else:
                    mono = librosa.to_mono(audio)

                logger.info(f"Converted to mono: {audio.shape[0]}ch → 1ch")
                return mono
            else:
                # Multi-channel (channels > 2)
                # Take mean across all channels
                mono = np.mean(audio, axis=0)
                logger.info(f"Converted to mono: {audio.shape[0]}ch → 1ch")
                return mono

        else:
            # Unexpected shape
            logger.warning(f"Unexpected audio shape: {audio.shape}, using as-is")
            return audio

    def _normalize(self, audio: np.ndarray) -> np.ndarray:
        """Normalize audio."""
        try:
            if self.show_progress:
                with tqdm(total=1, desc=f"Normalizing ({self.normalization_method})", unit="op") as pbar:
                    normalized = self._apply_normalization(audio)
                    pbar.update(1)
            else:
                normalized = self._apply_normalization(audio)

            logger.info(f"Normalized using {self.normalization_method} method")
            return normalized

        except Exception as e:
            logger.error(f"Normalization failed: {e}")
            raise NormalizationError(self.normalization_method, e)

    def _apply_normalization(self, audio: np.ndarray) -> np.ndarray:
        """Apply normalization method."""
        if self.normalization_method == "peak":
            # Peak normalization: scale to [-1, 1] based on max absolute value
            peak = np.max(np.abs(audio))
            if peak > 0:
                return audio / peak
            else:
                logger.warning("Audio is silent (peak=0), skipping normalization")
                return audio

        elif self.normalization_method == "rms":
            # RMS normalization: scale to target RMS level
            target_rms = 0.1  # Target RMS level (10% of full scale)
            current_rms = np.sqrt(np.mean(audio ** 2))

            if current_rms > 0:
                return audio * (target_rms / current_rms)
            else:
                logger.warning("Audio is silent (RMS=0), skipping normalization")
                return audio

        else:
            # Should not reach here due to config validation
            raise NormalizationError(
                self.normalization_method,
                ValueError(f"Unknown normalization method: {self.normalization_method}")
            )
