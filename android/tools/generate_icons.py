#!/usr/bin/env python3
"""Generate native Android launcher icons and a square store icon from the canonical logo."""

from __future__ import annotations

import statistics
from pathlib import Path

from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "ai_council_brand.png"
RES = ROOT / "android" / "app" / "src" / "main" / "res"
STORE = ROOT / "android" / "store-assets"


def sample_background(image: Image.Image) -> tuple[int, int, int, int]:
    rgba = image.convert("RGBA")
    width, height = rgba.size
    patch_w = max(1, width // 24)
    patch_h = max(1, height // 24)
    samples: list[tuple[int, int, int, int]] = []
    for left, top in ((0, 0), (width - patch_w, 0), (0, height - patch_h), (width - patch_w, height - patch_h)):
        for y in range(top, top + patch_h):
            for x in range(left, left + patch_w):
                samples.append(rgba.getpixel((x, y)))
    alpha = int(statistics.median(pixel[3] for pixel in samples))
    if alpha < 32:
        return (20, 36, 59, 255)
    channels = [
        int(statistics.median(pixel[channel] for pixel in samples))
        for channel in range(3)
    ]
    return (channels[0], channels[1], channels[2], 255)


def centered_logo(image: Image.Image, size: int, background: tuple[int, int, int, int]) -> Image.Image:
    canvas = Image.new("RGBA", (size, size), background)
    safe_size = int(size * 0.86)
    fitted = ImageOps.contain(
        image.convert("RGBA"),
        (safe_size, safe_size),
        method=Image.Resampling.LANCZOS,
    )
    x = (size - fitted.width) // 2
    y = (size - fitted.height) // 2
    canvas.alpha_composite(fitted, (x, y))
    return canvas


def main() -> None:
    if not SOURCE.is_file():
        raise SystemExit(f"Canonical logo not found: {SOURCE}")
    source = Image.open(SOURCE).convert("RGBA")
    if source.width < 512 or source.height < 512:
        raise SystemExit(f"Canonical logo must be at least 512x512; got {source.size}")

    background = sample_background(source)
    hex_color = "#{:02X}{:02X}{:02X}".format(*background[:3])

    STORE.mkdir(parents=True, exist_ok=True)
    store_icon = centered_logo(source, 512, background)
    store_icon.save(STORE / "ai_council_icon_512.png", format="PNG", optimize=True)

    densities = {
        "mipmap-mdpi": 48,
        "mipmap-hdpi": 72,
        "mipmap-xhdpi": 96,
        "mipmap-xxhdpi": 144,
        "mipmap-xxxhdpi": 192,
    }
    for folder, size in densities.items():
        destination = RES / folder
        destination.mkdir(parents=True, exist_ok=True)
        centered_logo(source, size, background).save(
            destination / "ic_launcher.png",
            format="PNG",
            optimize=True,
        )
        centered_logo(source, size, background).save(
            destination / "ic_launcher_round.png",
            format="PNG",
            optimize=True,
        )

    foreground = Image.new("RGBA", (432, 432), (0, 0, 0, 0))
    fitted = ImageOps.contain(
        source,
        (int(432 * 0.78), int(432 * 0.78)),
        method=Image.Resampling.LANCZOS,
    )
    foreground.alpha_composite(
        fitted,
        ((432 - fitted.width) // 2, (432 - fitted.height) // 2),
    )
    foreground_dir = RES / "drawable-nodpi"
    foreground_dir.mkdir(parents=True, exist_ok=True)
    foreground.save(foreground_dir / "ic_launcher_foreground.png", format="PNG", optimize=True)

    values_dir = RES / "values"
    values_dir.mkdir(parents=True, exist_ok=True)
    (values_dir / "icon_colors.xml").write_text(
        '<?xml version="1.0" encoding="utf-8"?>\n'
        '<resources>\n'
        f'    <color name="brand_icon_background">{hex_color}</color>\n'
        '</resources>\n',
        encoding="utf-8",
    )

    print(f"ANDROID_ICON_SOURCE={SOURCE.name}")
    print(f"ANDROID_ICON_BACKGROUND={hex_color}")
    print("ANDROID_LAUNCHER_ICONS=GENERATED")
    print("ANDROID_STORE_ICON_512=GENERATED")


if __name__ == "__main__":
    main()
