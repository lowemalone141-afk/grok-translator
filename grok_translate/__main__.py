"""CLI: python -m grok_translate "Hello, how are you?" [--to es|fr|de|Japanese ...] [--tone casual]"""
from __future__ import annotations

import argparse
import sys

from .core import LANGUAGES, TONES, Translator, detect_language
from .grok import GrokClient, GrokError


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="grok-translate", description="Translate between languages with Grok")
    p.add_argument("text", nargs="*", help="text to translate (default: stdin)")
    p.add_argument("--to", help=f"target language code or name ({', '.join(sorted(LANGUAGES))})")
    p.add_argument("--tone", default="neutral", choices=sorted(TONES))
    p.add_argument("--keep", action="append", default=[], help="extra term to never translate (repeatable)")
    p.add_argument("--detect", action="store_true", help="only detect the language")
    a = p.parse_args(argv)
    text = " ".join(a.text) if a.text else sys.stdin.read()
    if a.detect:
        print(detect_language(text))
        return 0
    t = Translator(GrokClient(), a.tone)
    t.glossary += a.keep
    try:
        lang, out = t.translate(text, a.to)
    except (GrokError, ValueError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 1
    print(f"[{lang}] {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
