"""Clean-room FFmpeg timeline Foley mixer (-14.5 LUFS + alimiter)."""
from __future__ import annotations

import subprocess
from pathlib import Path
from typing import Any, Dict, List


def build_mix_command(
    cues: List[Dict[str, Any]],
    duration_s: float,
    output_wav: str | Path,
    ffmpeg_bin: str = "ffmpeg",
) -> List[str]:
    """Build deterministic FFmpeg filter_complex command for natural Foley cues."""
    cmd = [
        ffmpeg_bin, "-y", "-hide_banner", "-loglevel", "warning",
        "-f", "lavfi", "-t", f"{duration_s:.2f}", "-i", "anullsrc=r=48000:cl=stereo",
    ]
    filters: List[str] = []
    mix_labels = ["[0:a]"]

    for idx, cue in enumerate(cues, start=1):
        fpath = cue.get("file")
        if not fpath:
            continue
        ts_ms = max(0, int(round(float(cue.get("time_s", 0.0)) * 1000)))
        gain_db = float(cue.get("gain_db", -10.0))
        max_d = float(cue.get("max_dur_s", 1.2))
        cmd += ["-i", str(fpath)]
        lbl = f"c{idx}"
        filters.append(
            f"[{idx}:a]aformat=sample_rates=48000:channel_layouts=stereo,"
            f"atrim=0:{max_d:.2f},asetpts=PTS-STARTPTS,"
            f"highpass=f=60,volume={gain_db:.1f}dB,adelay={ts_ms}|{ts_ms}[{lbl}]"
        )
        mix_labels.append(f"[{lbl}]")

    filters.append(
        f"{''.join(mix_labels)}amix=inputs={len(mix_labels)}:duration=first:normalize=0,"
        f"loudnorm=I=-14.5:TP=-1.5:LRA=8,alimiter=limit=0.83:level=disabled[aout]"
    )
    cmd += [
        "-filter_complex", ";".join(filters),
        "-map", "[aout]", "-t", f"{duration_s:.2f}",
        "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le", str(output_wav),
    ]
    return cmd


def mix_cues(
    cues: List[Dict[str, Any]],
    duration_s: float,
    output_wav: str | Path,
    ffmpeg_bin: str = "ffmpeg",
) -> Path:
    """Execute FFmpeg mix and return output WAV path."""
    out = Path(output_wav)
    out.parent.mkdir(parents=True, exist_ok=True)
    cmd = build_mix_command(cues, duration_s, out, ffmpeg_bin=ffmpeg_bin)
    subprocess.run(cmd, check=True)
    return out
