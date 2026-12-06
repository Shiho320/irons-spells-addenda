"""Render both sides of the closed grimoire from the installed Iron's model."""

from __future__ import annotations

import json

from PIL import Image

from book_asset_common import read_iron_asset
from holy_cross_render import render_model


def render_model_preview(texture: Image.Image) -> Image.Image:
    """Show the outer boards, fore edge and binding using their in-game UVs."""
    template = json.loads(read_iron_asset("models/item/template_spell_book_model.json"))
    sheet = Image.new("RGB", (824, 456), "#514f58")

    # The physical spine runs along Z at the +Y edge. Turning the book over
    # exposes the other board and the narrow spine panel between the boards.
    for size, center, eye, up in (
        (440, (230, 226), (-1.0, -0.53, -1.08), (0, -0.14, 1)),
        (340, (632, 231), (0.82, 0.89, 0.27), (0, 0.12, 1)),
    ):
        view = render_model(
            template, texture, size=size, view=eye, up=up, fit=0.94,
            shading=0.17, cull=True, background=(0, 0, 0, 0),
        )
        pos = (center[0] - size // 2, center[1] - size // 2)
        sheet.paste(view, pos, view.getchannel("A"))
    return sheet
