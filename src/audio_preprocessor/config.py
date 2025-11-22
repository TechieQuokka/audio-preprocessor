"""
Configuration management for audio preprocessing.
"""

import logging
from pathlib import Path
from typing import Optional, Dict, Any
import yaml

from audio_preprocessor.exceptions import ConfigurationError


class Config:
    """
    Configuration manager for audio preprocessing.

    Loads configuration from YAML files and provides typed access to settings.
    """

    DEFAULT_CONFIG_PATH = Path(__file__).parent.parent.parent / "config" / "default_config.yaml"

    def __init__(self, config_path: Optional[Path] = None):
        """
        Initialize configuration.

        Args:
            config_path: Path to custom configuration file. If None, uses default.

        Raises:
            ConfigurationError: If configuration file is invalid or missing
        """
        self._config = self._load_config(config_path)
        self._validate_config()

    def _load_config(self, config_path: Optional[Path]) -> Dict[str, Any]:
        """Load configuration from YAML file."""
        # Use custom config if provided, otherwise use default
        path_to_load = config_path if config_path else self.DEFAULT_CONFIG_PATH

        if not path_to_load.exists():
            raise ConfigurationError(
                f"Configuration file not found: {path_to_load}",
                config_key="config_path"
            )

        try:
            with open(path_to_load, 'r', encoding='utf-8') as f:
                config = yaml.safe_load(f)

            if config is None:
                raise ConfigurationError("Configuration file is empty")

            return config

        except yaml.YAMLError as e:
            raise ConfigurationError(
                f"Failed to parse YAML configuration: {e}",
                config_key="yaml_parse"
            )
        except Exception as e:
            raise ConfigurationError(f"Failed to load configuration: {e}")

    def _validate_config(self) -> None:
        """Validate configuration structure and values."""
        # Check required sections
        required_sections = ["preprocessing", "output", "logging"]
        for section in required_sections:
            if section not in self._config:
                raise ConfigurationError(
                    f"Missing required section: {section}",
                    config_key=section
                )

        # Validate preprocessing settings
        preprocessing = self._config["preprocessing"]

        if preprocessing["target_sample_rate"] <= 0:
            raise ConfigurationError(
                "target_sample_rate must be positive",
                config_key="preprocessing.target_sample_rate"
            )

        if preprocessing["target_channels"] not in [1, 2]:
            raise ConfigurationError(
                "target_channels must be 1 (mono) or 2 (stereo)",
                config_key="preprocessing.target_channels"
            )

        if preprocessing["normalization_method"] not in ["peak", "rms"]:
            raise ConfigurationError(
                "normalization_method must be 'peak' or 'rms'",
                config_key="preprocessing.normalization_method"
            )

    # Preprocessing settings
    @property
    def target_sample_rate(self) -> int:
        """Target sample rate in Hz."""
        return self._config["preprocessing"]["target_sample_rate"]

    @property
    def target_channels(self) -> int:
        """Target number of channels (1=mono, 2=stereo)."""
        return self._config["preprocessing"]["target_channels"]

    @property
    def normalization_method(self) -> str:
        """Normalization method ('peak' or 'rms')."""
        return self._config["preprocessing"]["normalization_method"]

    @property
    def chunk_size_mb(self) -> int:
        """Chunk size for large file processing in MB."""
        return self._config["preprocessing"].get("chunk_size_mb", 500)

    # Output settings
    @property
    def audio_format(self) -> str:
        """Output audio format."""
        return self._config["output"]["audio_format"]

    @property
    def audio_subtype(self) -> str:
        """Output audio subtype (e.g., 'PCM_16', 'FLOAT')."""
        return self._config["output"]["audio_subtype"]

    @property
    def json_indent(self) -> int:
        """Indentation for JSON output."""
        return self._config["output"].get("json_indent", 2)

    # Logging settings
    @property
    def log_level(self) -> str:
        """Logging level."""
        return self._config["logging"]["level"]

    @property
    def log_format(self) -> str:
        """Log message format."""
        return self._config["logging"]["format"]

    @property
    def log_date_format(self) -> str:
        """Log date format."""
        return self._config["logging"].get("date_format", "%Y-%m-%d %H:%M:%S")

    def setup_logging(self, quiet: bool = False) -> None:
        """
        Setup logging based on configuration.

        Args:
            quiet: If True, suppress all logging output
        """
        if quiet:
            logging.basicConfig(level=logging.CRITICAL + 1)
        else:
            logging.basicConfig(
                level=getattr(logging, self.log_level),
                format=self.log_format,
                datefmt=self.log_date_format
            )


# Default configuration instance
def get_default_config() -> Config:
    """Get default configuration instance."""
    return Config()
