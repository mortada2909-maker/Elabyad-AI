"""Video scene & cue-point analyzer using ffprobe/ffmpeg."""
from __future__ import annotations

import json
import re
import subprocess
from pathlib import Path
from typing import Any, Dict, List


def probe_duration(video_path: str | Path, ffprobe_bin: str = "ffprobe") -> float:
    """Return video duration in seconds."""
    cmd = [
        ffprobe_bin, "-v", "quiet", "-print_format", "json",
        "-show_format", str(video_path),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, check=True)
    data = json.loads(res.stdout or "{}")
    return round(float(data.get("format", {}).get("duration", 0.0)), 3)


def detect_scene_cues(
    video_path: str | Path,
    threshold: float = 0.35,
    ffmpeg_bin: str = "ffmpeg",
    ffprobe_bin: str = "ffprobe",
) -> List[Dict[str, Any]]:
    """Extract scene-change timestamps for Foley placement."""
    vp = Path(video_path)
    if not vp.exists():
        raise FileNotFoundError(f"Video not found: {vp}")

    dur = probe_duration(vp, ffprobe_bin=ffprobe_bin)
    cmd = [
        ffmpeg_bin, "-hide_banner", "-i", str(vp),
        "-vf", f"select='gt(scene,{threshold})',showinfo",
        "-f", "null", "-",
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, errors="replace")
    cues: List[Dict[str, Any]] = [{"time_s": 0.1, "role": "whoosh"}]

    for m in re.finditer(r"pts_time:([0-9]+(?:\.[0-9]+)?)", res.stderr or ""):
        ts = round(float(m.group(1)), 2)
        if ts - cues[-1]["time_s"] >= 1.2 and ts < max(0.5, dur - 0.3):
            cues.append({"time_s": ts, "role": "impact" if len(cues) % 2 else "whoosh"})

    return cues
