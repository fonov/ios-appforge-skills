#!/usr/bin/env python3
"""Validate Fastlane App Store screenshot folders without image dependencies."""

from __future__ import annotations

import argparse
import struct
import sys
from pathlib import Path


PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
COLOR_TYPES = {
    0: "grayscale",
    2: "rgb",
    3: "indexed",
    4: "grayscale-alpha",
    6: "rgba",
}


def read_png_info(path: Path) -> tuple[int, int, int, bool]:
    data = path.read_bytes()
    if not data.startswith(PNG_SIGNATURE):
        raise ValueError("not a PNG file")
    if data[12:16] != b"IHDR":
        raise ValueError("missing IHDR chunk")
    width, height, _bit_depth, color_type = struct.unpack(">IIBB", data[16:26])
    has_srgb = b"sRGB" in data or b"iCCP" in data
    return width, height, color_type, has_srgb


def validate_locale(locale_dir: Path, count: int, width: int, height: int, require_rgb: bool) -> list[str]:
    errors: list[str] = []
    files = sorted(locale_dir.glob("*.png"))
    expected_names = [f"screen_{index:02d}.png" for index in range(1, count + 1)]

    if not locale_dir.is_dir():
        return [f"{locale_dir}: missing locale directory"]
    if len(files) != count:
        errors.append(f"{locale_dir}: expected {count} PNG files, found {len(files)}")

    names = [path.name for path in files]
    missing_names = [name for name in expected_names if name not in names]
    if missing_names:
        errors.append(f"{locale_dir}: missing {', '.join(missing_names)}")

    for path in files:
        try:
            actual_width, actual_height, color_type, has_srgb = read_png_info(path)
        except ValueError as error:
            errors.append(f"{path}: {error}")
            continue

        if (actual_width, actual_height) != (width, height):
            errors.append(f"{path}: expected {width}x{height}, found {actual_width}x{actual_height}")
        if color_type in (4, 6):
            errors.append(f"{path}: has alpha channel ({COLOR_TYPES[color_type]})")
        if require_rgb and color_type != 2:
            errors.append(f"{path}: expected RGB color type, found {COLOR_TYPES.get(color_type, color_type)}")
        if not has_srgb:
            print(f"warning: {path}: no sRGB/iCCP chunk found", file=sys.stderr)

    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate App Store screenshot PNG folders.")
    parser.add_argument("--root", required=True, help="Root screenshot folder containing locale subfolders.")
    parser.add_argument("--locales", required=True, help="Comma-separated App Store locales.")
    parser.add_argument("--count", type=int, required=True, help="Expected PNG count per locale.")
    parser.add_argument("--width", type=int, required=True, help="Expected PNG width.")
    parser.add_argument("--height", type=int, required=True, help="Expected PNG height.")
    parser.add_argument("--allow-non-rgb", action="store_true", help="Allow PNG color types without alpha besides RGB.")
    args = parser.parse_args()

    root = Path(args.root)
    locales = [locale.strip() for locale in args.locales.split(",") if locale.strip()]
    errors: list[str] = []

    for locale in locales:
        errors.extend(
            validate_locale(root / locale, args.count, args.width, args.height, not args.allow_non_rgb)
        )

    if errors:
        for error in errors:
            print(error, file=sys.stderr)
        return 1

    print(f"Validated {len(locales)} locales x {args.count} screenshots at {args.width}x{args.height}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
