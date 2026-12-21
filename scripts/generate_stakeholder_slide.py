#!/usr/bin/env python3
"""Generate standardised Guidejar Stakeholder cover slide PNGs.

Enforces Rule 1 from references/qa-standards.md:
  - Uses the client profile's standardised hex background color
  - Enforces Title Case stakeholder names (never ALL CAPS; preserves allowed acronyms like HR)
  - Outputs a crisp 1280x800 PNG ready for Guidejar 'Add Media -> Upload Image'

Requires: Pillow (`pip install Pillow`)
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

try:
    from PIL import Image, ImageDraw, ImageFont
except ImportError:
    print(
        "Error: Pillow is required for generate_stakeholder_slide.py. Install it with: pip install Pillow",
        file=sys.stderr,
    )
    raise SystemExit(2)

PROFILES_PATH = Path(__file__).resolve().parent.parent / "references" / "client-profiles.json"

FONT_CANDIDATES_BOLD = [
    "C:/Windows/Fonts/segoeuib.ttf",
    "C:/Windows/Fonts/arialbd.ttf",
    "C:/Windows/Fonts/msyhbd.ttc",
    "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
]
FONT_CANDIDATES_REG = [
    "C:/Windows/Fonts/segoeui.ttf",
    "C:/Windows/Fonts/arial.ttf",
    "C:/Windows/Fonts/msyh.ttc",
    "/System/Library/Fonts/Supplemental/Arial.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
]


def load_font(candidates: list[str], size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    for path in candidates:
        if Path(path).exists():
            try:
                return ImageFont.truetype(path, size=size)
            except OSError:
                continue
    return ImageFont.load_default()


def normalize_stakeholder_name(name: str, allowed_acronyms: set[str]) -> str:
    def fix_word(match: re.Match[str]) -> str:
        w = match.group(0)
        if w.upper() in allowed_acronyms:
            return w.upper()
        return w[0].upper() + w[1:].lower()

    return re.sub(r"[A-Za-z]+", fix_word, name.strip())


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate a standardised Guidejar Stakeholder cover slide PNG.")
    parser.add_argument("--stakeholder", required=True, help="Stakeholder role name (e.g. 'Employee', 'HR Shared Services')")
    parser.add_argument("--subtitle", default="Initiates Request", help="Short action subtitle (e.g. 'Initiates Request')")
    parser.add_argument("--client", default="obayashi", help="Client profile key in references/client-profiles.json")
    parser.add_argument("--color", default=None, help="Override background hex color (e.g. '#009933')")
    parser.add_argument("--text-color", default="#FFFFFF", help="Foreground text hex color (default: '#FFFFFF')")
    parser.add_argument("--width", type=int, default=1280, help="Slide width in pixels (default: 1280)")
    parser.add_argument("--height", type=int, default=800, help="Slide height in pixels (default: 800)")
    parser.add_argument("--output", required=True, help="Output PNG path")
    args = parser.parse_args()

    with PROFILES_PATH.open("r", encoding="utf-8-sig") as f:
        profiles = json.load(f)

    if args.client not in profiles:
        print(f"Error: Unknown client '{args.client}'. Available: {', '.join(profiles.keys())}", file=sys.stderr)
        return 2

    profile = profiles[args.client]
    allowed_acronyms = {a.upper() for a in profile.get("allowed_acronyms", [])}
    bg_color = args.color or profile.get("stakeholder_color") or "#009933"

    stakeholder_clean = normalize_stakeholder_name(args.stakeholder, allowed_acronyms)
    if stakeholder_clean != args.stakeholder.strip():
        print(
            f"Normalized stakeholder casing per Rule 1: {args.stakeholder!r} -> {stakeholder_clean!r}",
            file=sys.stderr,
        )

    img = Image.new("RGB", (args.width, args.height), color=bg_color)
    draw = ImageDraw.Draw(img)

    title_font = load_font(FONT_CANDIDATES_BOLD, size=int(args.height * 0.105))
    sub_font = load_font(FONT_CANDIDATES_REG, size=int(args.height * 0.042))

    cx = args.width / 2
    cy = args.height / 2

    if args.subtitle.strip():
        draw.text((cx, cy - args.height * 0.045), stakeholder_clean, fill=args.text_color, font=title_font, anchor="mm")
        draw.text((cx, cy + args.height * 0.075), args.subtitle.strip(), fill=args.text_color, font=sub_font, anchor="mm")
    else:
        draw.text((cx, cy), stakeholder_clean, fill=args.text_color, font=title_font, anchor="mm")

    out_path = Path(args.output)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_path)
    print(f"Generated stakeholder slide ({bg_color}, {stakeholder_clean!r}) -> {out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
