import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from elabyad_ai.fetcher import is_natural_recording, write_attribution_md
from elabyad_ai.mixer import build_mix_command


def test_anti_synthetic_filter():
    assert is_natural_recording("Wooden Door Slam Close", ["wood", "door"]) is True
    assert is_natural_recording("8-bit Laser Synth Blip", ["retro", "ui"]) is False


def test_build_mix_command():
    cmd = build_mix_command(
        cues=[{"file": "whoosh.wav", "time_s": 0.5, "gain_db": -9.0, "max_dur_s": 0.8}],
        duration_s=10.0,
        output_wav="out.wav",
    )
    joined = " ".join(cmd)
    assert "loudnorm=I=-14.5" in joined
    assert "alimiter=limit=0.83" in joined
    assert "adelay=500|500" in joined


def test_attribution_writer(tmp_path):
    out = write_attribution_md(
        [{"title": "Wind", "creator": "FieldRec", "license": "cc-by", "url": "https://example.com"}],
        tmp_path / "ATTRIBUTION.md",
    )
    txt = out.read_text(encoding="utf-8")
    assert "Wind" in txt and "FieldRec" in txt and "CC-BY" in txt
