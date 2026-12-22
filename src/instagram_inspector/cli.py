"""CLI para inspecionar links do Instagram e transcrever Reels localmente."""

from __future__ import annotations

import argparse
import json
import sys
from instagram_inspector.extractor import inspect_instagram_url


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="Extrai legenda e transcrição de links do Instagram.")
    parser.add_argument("url", help="URL do post ou Reel do Instagram")
    parser.add_argument("--no-transcribe", action="store_true", help="Não baixar/transcrever áudio")
    parser.add_argument("--model", default="small", help="Modelo faster-whisper (tiny, base, small, medium)")
    parser.add_argument("--cookies-from-browser", default=None, help="Ex: chrome, edge, firefox")
    parser.add_argument("--cookies-file", default=None, help="Caminho para cookies.txt")
    args = parser.parse_args()

    data = inspect_instagram_url(
        url=args.url,
        transcribe=not args.no_transcribe,
        model_size=args.model,
        cookies_from_browser=args.cookies_from_browser,
        cookies_file=args.cookies_file,
    )
    print(json.dumps(data, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
