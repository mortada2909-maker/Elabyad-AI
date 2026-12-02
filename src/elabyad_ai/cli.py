"""CLI entry point for elabyad-ai."""
from __future__ import annotations

import argparse
import json

from .analyzer import detect_scene_cues
from .auditor import audit_audio
from .fetcher import search_openverse_audio


def main() -> int:
    parser = argparse.ArgumentParser(prog="elabyad-ai", description="Open-source Natural Foley Pipeline")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_an = sub.add_parser("analyze", help="Detect scene cues from a video")
    p_an.add_argument("video")

    p_fe = sub.add_parser("fetch", help="Search Openverse natural recordings")
    p_fe.add_argument("query")
    p_fe.add_argument("--limit", type=int, default=5)

    p_au = sub.add_parser("audit", help="Audit an audio file")
    p_au.add_argument("audio")

    args = parser.parse_args()
    if args.cmd == "analyze":
        print(json.dumps(detect_scene_cues(args.video), indent=2))
    elif args.cmd == "fetch":
        print(json.dumps(search_openverse_audio(args.query, page_size=args.limit), ensure_ascii=False, indent=2))
    elif args.cmd == "audit":
        print(json.dumps(audit_audio(args.audio), ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
