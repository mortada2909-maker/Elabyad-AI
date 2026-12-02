# Elabyad AI (`elabyad-ai`)

An open-source, clean-room **Natural Foley & Audio Post-Production Pipeline** for video creators.

## Architecture
1. **Analyzer (`analyzer.py`)**: Extracts video duration and scene-cut timestamps using `ffprobe` / `ffmpeg`.
2. **Fetcher (`fetcher.py`)**: Searches commercial-licensed (`CC0` / `CC-BY`) natural field recordings from **Openverse**, filters out synthetic/electronic tags, and generates `ATTRIBUTION.md`.
3. **Auditor (`auditor.py`)**: Evaluates audio realism, peak dB, and integrated LUFS (via **Earshot** when installed, or `ffprobe`/`ffmpeg` fallback).
4. **Mixer (`mixer.py`)**: Clean-room timeline placement engine that mixes natural Foley cues with `loudnorm` (`-14.5 LUFS`) and `alimiter`.

## Quick Start
```bash
pip install -e .
elabyad-ai --help
```

## License
MIT License — see [LICENSE](LICENSE).
