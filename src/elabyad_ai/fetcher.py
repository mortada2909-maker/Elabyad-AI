"""Openverse commercial-licensed natural audio fetcher with anti-synthetic filtering."""
from __future__ import annotations

import json
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any, Dict, List

SYNTHETIC_BLOCKLIST = {
    "synth", "synthesizer", "8bit", "8-bit", "chiptune", "retro", "arcade",
    "laser", "sci-fi", "scifi", "ui", "beep", "bleep", "glitch", "edm",
}


def is_natural_recording(title: str, tags: List[str]) -> bool:
    """Reject synthetic/electronic/UI-sounding metadata."""
    blob = f"{title} {' '.join(tags)}".lower()
    return not any(bad in blob for bad in SYNTHETIC_BLOCKLIST)


def search_openverse_audio(query: str, page_size: int = 10) -> List[Dict[str, Any]]:
    """Query Openverse Audio API for commercial-licensed natural recordings."""
    url = (
        "https://api.openverse.org/v1/audio/?q="
        + urllib.parse.quote(query)
        + "&license_type=commercial&page_size="
        + str(max(1, min(20, page_size)))
    )
    req = urllib.request.Request(url, headers={"User-Agent": "elabyad-ai/0.1.0"})
    with urllib.request.urlopen(req, timeout=15) as resp:
        data = json.loads(resp.read().decode("utf-8"))

    results: List[Dict[str, Any]] = []
    for item in data.get("results", []):
        title = str(item.get("title") or "")
        tags = [str(t.get("name", "")) for t in (item.get("tags") or []) if isinstance(t, dict)]
        if not is_natural_recording(title, tags):
            continue
        if item.get("url"):
            results.append({
                "id": item.get("id"),
                "title": title,
                "url": item.get("url"),
                "creator": item.get("creator") or "Unknown",
                "license": item.get("license") or "cc",
                "license_url": item.get("license_url") or "",
            })
    return results


def write_attribution_md(records: List[Dict[str, Any]], out_path: str | Path) -> Path:
    """Write ATTRIBUTION.md for CC-BY / CC0 Openverse assets."""
    lines = ["# Audio Attribution\n"]
    for r in records:
        lines.append(
            f"- **{r.get('title', 'Audio')}** by *{r.get('creator', 'Unknown')}* "
            f"({str(r.get('license', 'cc')).upper()}) — {r.get('url', '')}"
        )
    p = Path(out_path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return p
