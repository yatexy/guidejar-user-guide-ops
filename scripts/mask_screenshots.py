#!/usr/bin/env python3
"""Local screenshot PII redaction helper for Guidejar uploads.

Blurs or covers sensitive employee fields and the Workday top black
'On behalf of:' proxy bar on a single screenshot or an entire directory.

Requires: Pillow (`pip install Pillow`)
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

try:
    from PIL import Image, ImageDraw, ImageFilter
except ImportError:
    print(
        "Error: Pillow is required for mask_screenshots.py. Install it with: pip install Pillow",
        file=sys.stderr,
    )
    raise SystemExit(2)

IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".webp"}


def parse_box(spec: str, width: int, height: int) -> tuple[int, int, int, int]:
    """Parse 'x,y,w,h' where values may be pixels (e.g. 260) or percentages (e.g. 20%)."""
    parts = [p.strip() for p in spec.split(",")]
    if len(parts) != 4:
        raise ValueError(f"Invalid box '{spec}'. Expected 4 comma-separated values: x,y,w,h")

    def to_px(val: str, total: int) -> int:
        if val.endswith("%"):
            return int(round(float(val[:-1]) / 100.0 * total))
        return int(round(float(val)))

    x = to_px(parts[0], width)
    y = to_px(parts[1], height)
    w = to_px(parts[2], width)
    h = to_px(parts[3], height)

    x1 = max(0, min(width, x))
    y1 = max(0, min(height, y))
    x2 = max(x1, min(width, x + w))
    y2 = max(y1, min(height, y + h))
    return (x1, y1, x2, y2)


def apply_mask(
    img: Image.Image,
    regions: list[tuple[int, int, int, int]],
    mode: str = "blur",
    radius: int = 14,
    solid_color: str = "#1f2937",
) -> Image.Image:
    out = img.copy()
    for (x1, y1, x2, y2) in regions:
        if x2 <= x1 or y2 <= y1:
            continue
        if mode == "solid":
            draw = ImageDraw.Draw(out)
            draw.rectangle([x1, y1, x2, y2], fill=solid_color)
        else:
            crop = out.crop((x1, y1, x2, y2))
            blurred = crop.filter(ImageFilter.GaussianBlur(radius=radius))
            out.paste(blurred, (x1, y1))
    return out


def process_image(
    src: Path,
    dst: Path,
    blur_topbar: bool,
    topbar_ratio: float,
    box_specs: list[str],
    mode: str,
    radius: int,
    solid_color: str,
) -> None:
    with Image.open(src) as img:
        width, height = img.size
        regions: list[tuple[int, int, int, int]] = []
        if blur_topbar:
            bar_h = max(1, int(round(height * topbar_ratio)))
            regions.append((0, 0, width, bar_h))
        for spec in box_specs:
            regions.append(parse_box(spec, width, height))

        masked = apply_mask(img, regions, mode=mode, radius=radius, solid_color=solid_color)
        dst.parent.mkdir(parents=True, exist_ok=True)
        masked.save(dst)


def main() -> int:
    parser = argparse.ArgumentParser(description="Blur or cover PII and Workday top proxy bars in screenshots.")
    parser.add_argument("input", help="Source image file or directory")
    parser.add_argument("output", help="Destination image file or directory")
    parser.add_argument(
        "--blur-workday-topbar",
        action="store_true",
        help="Mask the top black 'On behalf of:' proxy bar across the full image width",
    )
    parser.add_argument(
        "--topbar-ratio",
        type=float,
        default=0.048,
        help="Height ratio of top proxy bar to mask (default: 0.048 = top 4.8%%)",
    )
    parser.add_argument(
        "--box",
        action="append",
        default=[],
        help="Region to mask as x,y,w,h in pixels or percentages (repeatable, e.g. --box 20%%,30%%,25%%,12%%)",
    )
    parser.add_argument("--mode", choices=["blur", "solid"], default="blur", help="Masking style (default: blur)")
    parser.add_argument("--radius", type=int, default=14, help="Gaussian blur radius (default: 14 ~ Guidejar 40)")
    parser.add_argument("--color", default="#1f2937", help="Fill hex color when --mode solid (default: #1f2937)")
    args = parser.parse_args()

    if not args.blur_workday_topbar and not args.box:
        print("Error: Specify at least one of --blur-workday-topbar or --box x,y,w,h.", file=sys.stderr)
        return 2

    src = Path(args.input)
    dst = Path(args.output)
    if not src.exists():
        print(f"Error: Input path not found: {src}", file=sys.stderr)
        return 2

    if src.is_dir():
        files = sorted(p for p in src.iterdir() if p.is_file() and p.suffix.lower() in IMAGE_EXTS)
        if not files:
            print(f"No images found in {src}", file=sys.stderr)
            return 1
        for f in files:
            process_image(
                f,
                dst / f.name,
                args.blur_workday_topbar,
                args.topbar_ratio,
                args.box,
                args.mode,
                args.radius,
                args.color,
            )
        print(f"Masked {len(files)} image(s) -> {dst}")
    else:
        out_file = dst / src.name if dst.is_dir() else dst
        process_image(
            src,
            out_file,
            args.blur_workday_topbar,
            args.topbar_ratio,
            args.box,
            args.mode,
            args.radius,
            args.color,
        )
        print(f"Masked {src.name} -> {out_file}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
