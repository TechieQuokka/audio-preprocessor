# Audio Preprocessor

**Project 1** of the Movie Subtitle Generation System

Audio preprocessing tool that prepares WAV files for ASR (Automatic Speech Recognition) processing.

## Features

- 🎵 **Audio Loading**: Supports WAV, MP3, FLAC, OGG, M4A formats
- 🔄 **Resampling**: Converts to 16kHz (ASR standard)
- 📻 **Mono Conversion**: Stereo/multi-channel → mono
- 📊 **Normalization**: Peak or RMS normalization
- 📋 **Metadata Extraction**: Complete file information
- 🎯 **Progress Display**: Real-time progress bars (tqdm)
- ⚙️ **Configurable**: YAML-based configuration

## Installation

```bash
# Install in development mode
cd audio-preprocessor
pip install -e .

# Or install dependencies directly
pip install -r requirements.txt
```

## Quick Start

### CLI Usage

```bash
# Basic usage
audio-preprocess input.wav -o output/

# Specify normalization method
audio-preprocess input.wav -o output/ --normalize rms

# Use custom configuration
audio-preprocess input.wav -o output/ --config my_config.yaml

# Quiet mode (no progress output)
audio-preprocess input.wav -o output/ --quiet

# Show help
audio-preprocess --help
```

### Python API Usage

```python
from audio_preprocessor import preprocess_audio

# Simple preprocessing
result = preprocess_audio(
    input_path="movie.wav",
    output_dir="./output"
)

# Access metadata
print(f"Duration: {result.metadata.duration_seconds}s")
print(f"Sample rate: {result.preprocessing_info.target_sample_rate}Hz")

# Advanced usage with custom config
from audio_preprocessor import PreprocessingPipeline
from audio_preprocessor.config import Config

config = Config("my_config.yaml")
pipeline = PreprocessingPipeline(config=config)

result = pipeline.process(
    input_path="movie.wav",
    output_dir="./output"
)
```

## Output Files

For input file `movie.wav`, the following files are generated:

```
output/
├── movie_preprocessed.wav    # 16kHz mono WAV file
└── movie_metadata.json        # Metadata and processing info
```

### Metadata JSON Format

```json
{
  "input_file": {
    "path": "/path/to/movie.wav",
    "filename": "movie.wav",
    "size_bytes": 1234567,
    "duration_seconds": 7200.5,
    "original_sample_rate": 48000,
    "original_channels": 2,
    "original_bit_depth": 16,
    "format": "wav"
  },
  "preprocessing_info": {
    "target_sample_rate": 16000,
    "target_channels": 1,
    "normalization_method": "peak",
    "processed_at": "2025-11-22T12:34:56Z"
  },
  "output_files": {
    "preprocessed_audio": "output/movie_preprocessed.wav",
    "metadata": "output/movie_metadata.json"
  }
}
```

## Configuration

Default configuration is in `config/default_config.yaml`:

```yaml
preprocessing:
  target_sample_rate: 16000
  target_channels: 1
  normalization_method: "peak"  # or "rms"

output:
  audio_format: "wav"
  audio_subtype: "PCM_16"
  json_indent: 2

logging:
  level: "INFO"
```

## Project Structure

```
audio-preprocessor/
├── src/audio_preprocessor/
│   ├── core/
│   │   ├── loader.py          # Audio loading
│   │   ├── metadata.py        # Metadata extraction
│   │   ├── processor.py       # Audio processing
│   │   └── builder.py         # Output building
│   ├── pipeline.py            # Main pipeline
│   ├── cli.py                 # CLI interface
│   ├── models.py              # Data models
│   ├── exceptions.py          # Custom exceptions
│   └── config.py              # Configuration
├── tests/
│   ├── unit/                  # Unit tests
│   └── integration/           # Integration tests
├── config/
│   └── default_config.yaml    # Default configuration
├── requirements.txt
├── setup.py
└── README.md
```

## Development

### Running Tests

```bash
# Install test dependencies
pip install pytest pytest-cov

# Run tests
pytest tests/

# Run with coverage
pytest --cov=audio_preprocessor tests/
```

### Code Quality

```bash
# Type checking
mypy src/audio_preprocessor/

# Linting
flake8 src/audio_preprocessor/
pylint src/audio_preprocessor/
```

## Integration with Project 2 (ASR Core)

This preprocessor is designed to seamlessly integrate with Project 2:

```python
from audio_preprocessor import PreprocessingPipeline
from asr_core import WhisperTranscriber  # Project 2

# Step 1: Preprocess
pipeline = PreprocessingPipeline()
result = pipeline.process("movie.wav", save_outputs=False)

# Step 2: Transcribe (Project 2)
transcriber = WhisperTranscriber()
segments = transcriber.transcribe(
    audio=result.preprocessed_audio,
    sample_rate=result.preprocessing_info.target_sample_rate,
    language="ko"
)
```

## Technical Details

### Supported Input Formats

- **WAV**: All standard configurations
- **MP3**: MPEG audio
- **FLAC**: Lossless audio
- **OGG**: Vorbis audio
- **M4A**: AAC audio

### Processing Pipeline

1. **File Validation**: Check existence, format, permissions
2. **Metadata Extraction**: Sample rate, channels, duration, bit depth
3. **Audio Loading**: Load with librosa (memory-efficient)
4. **Resampling**: Convert to 16kHz using high-quality resampling
5. **Mono Conversion**: Average channels if stereo/multi-channel
6. **Normalization**: Peak or RMS normalization
7. **Output Saving**: WAV file + JSON metadata

### Performance

- **1-hour audio**: ~20-30 seconds processing time
- **2-hour movie**: ~40-60 seconds processing time
- **Memory usage**: ~2x original file size (peak)

## Troubleshooting

### Common Issues

**1. "Audio file not found"**
- Check file path is correct
- Use absolute paths or ensure correct working directory

**2. "Invalid or unsupported audio format"**
- Verify file extension is supported
- Check file is not corrupted

**3. Memory issues with large files**
- Files are processed in chunks automatically
- Reduce concurrent operations if needed

**4. "Failed to save audio"**
- Check output directory permissions
- Ensure sufficient disk space

## License

Part of the Audio Transcription Pipeline System.

## Next Steps

After preprocessing, proceed to **Project 2: ASR Core** for transcription using Whisper.

---

**Project Status**: ✅ Complete
**Version**: 0.1.0
**Python**: 3.8+
