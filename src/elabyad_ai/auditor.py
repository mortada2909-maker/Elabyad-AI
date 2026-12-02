"""Audio quality & realism auditor (Earshot integration with ffprobe fallback)."""
from __future__ import annotations

import json
import subprocess
from pathlib import Path
from typing import Any, Dict


def audit_audio(audio_path: str | Path, ffprobe_bin: str = "ffprobe") -> Dict[str, Any]:
    """Audit audio file using Earshot if available, else ffprobe metadata."""
    ap = Path(audio_path)
    if not ap.exists():
        raise FileNotFoundError(f"Audio not found: {ap}")

    try:
        import earshot  # type: ignore

        m = earshot.measure(str(ap))
        return {"engine": "earshot", "path": str(ap), "metrics": m}
    except ImportError:
        cmd = [
            ffprobe_bin, "-v", "quiet", "-print_format", "json",
            "-show_format", "-show_streams", str(ap),
        ]
        res = subprocess.run(cmd, capture_output=True, text=True, check=True)
        info = json.loads(res.stdout or "{}")
        return {
            "engine": "ffprobe_fallback",
            "path": str(ap),
            "duration_s": float(info.get("format", {}).get("duration", 0.0)),
        }
