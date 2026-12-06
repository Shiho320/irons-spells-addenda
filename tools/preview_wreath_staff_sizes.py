"""Render the Wreath Staff GUI icon at inventory sizes for legibility checks."""

from __future__ import annotations

import json
from pathlib import Path

from PIL import Image

from holy_cross_render import render_model
import wreath_staff_composite

ROOT = Path(__file__).resolve().parent.parent
MODEL, TEXTURE = wreath_staff_composite.load()
OUT = ROOT / "build" / "wreath_staff_sizes"
OUT.mkdir(parents=True, exist_ok=True)


def main() -> None:
    for size in (16, 32, 48, 64, 128):
        frame = render_model(
            MODEL, TEXTURE, size=size, display=MODEL["display"]["gui"],
            background=(52, 54, 62, 255), fit=0.9, shading=0.18,
        )
        frame.save(OUT / f"gui_{size}.png")
        # 3x nearest upscale so the review image is readable
        frame.resize((size * 3, size * 3), Image.Resampling.NEAREST).save(
            OUT / f"gui_{size}_x3.png")
    print(f"wrote {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
