"""
Text overlay fallback — Pillow-based headline burn-in for when Templated.io errors.

Used by Workflow 1 step 11 as a Try/Catch fallback path. Takes a plate image URL
+ the concept's overlay_layout, returns a 1280x720 PNG binary with the headline
drawn on.

n8n invocation:
  Code node (Python, runOnceForEachItem)
  Input: { plate_url, overlay_layout, headline, subtitle, accent_color }
  Output: { binary: { data, mimeType } } via n8n's binary data protocol

Fonts required on the n8n host or bundled via HTTP fetch:
  - Anton-Regular.ttf
  - BebasNeue-Regular.ttf
  - Impact.ttf

For n8n Cloud: load fonts at runtime from the internet (Google Fonts CDN) since
you can't bundle files. Cache in /tmp on first call.
"""

from PIL import Image, ImageDraw, ImageFont
from io import BytesIO
import requests
import os

# Font URLs (Google Fonts direct TTF)
FONT_URLS = {
    "Anton": "https://github.com/google/fonts/raw/main/ofl/anton/Anton-Regular.ttf",
    "Bebas Neue": "https://github.com/google/fonts/raw/main/ofl/bebasneue/BebasNeue-Regular.ttf",
    "Impact": "https://github.com/google/fonts/raw/main/apache/roboto/Roboto-Black.ttf",  # Impact substitute (Roboto Black)
}

FONT_CACHE = "/tmp/thumbly_fonts"


def load_font(family: str, size: int) -> ImageFont.FreeTypeFont:
    """Load font, caching downloads in /tmp."""
    os.makedirs(FONT_CACHE, exist_ok=True)
    url = FONT_URLS.get(family, FONT_URLS["Anton"])
    filename = os.path.join(FONT_CACHE, url.split("/")[-1])
    if not os.path.exists(filename):
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        with open(filename, "wb") as f:
            f.write(response.content)
    return ImageFont.truetype(filename, size)


def position_for_layout(layout: str, img_w: int, img_h: int, text_w: int, text_h: int) -> tuple:
    """Convert layout string to (x, y) top-left pixel position."""
    padding = 60
    positions = {
        "top-left": (padding, padding),
        "top-center": ((img_w - text_w) // 2, padding),
        "top-right": (img_w - text_w - padding, padding),
        "center": ((img_w - text_w) // 2, (img_h - text_h) // 2),
        "bottom-left": (padding, img_h - text_h - padding),
        "bottom-center": ((img_w - text_w) // 2, img_h - text_h - padding),
        "bottom-right": (img_w - text_w - padding, img_h - text_h - padding),
    }
    return positions.get(layout, positions["bottom-center"])


def draw_stroked_text(draw: ImageDraw.ImageDraw, position: tuple, text: str,
                       font: ImageFont.FreeTypeFont, fill: str, stroke: str,
                       stroke_width: int = 6) -> None:
    """Draw text with thick outline stroke."""
    x, y = position
    # Draw stroke by offsetting in 8 directions
    for dx in range(-stroke_width, stroke_width + 1):
        for dy in range(-stroke_width, stroke_width + 1):
            if dx * dx + dy * dy <= stroke_width * stroke_width:
                draw.text((x + dx, y + dy), text, font=font, fill=stroke)
    draw.text((x, y), text, font=font, fill=fill)


def render_overlay(plate_url: str, overlay_layout: dict, headline: str,
                    subtitle: str = "", accent_color: str = "#ff6b35") -> bytes:
    """
    Download the plate, burn in headline + subtitle, return PNG bytes.

    overlay_layout: {
        headline_position: "bottom-center" | etc,
        headline_color: "#ffffff",
        headline_stroke: "#000000",
        font_family: "Anton",
        font_size_px: 140
    }
    """
    response = requests.get(plate_url, timeout=30)
    response.raise_for_status()
    img = Image.open(BytesIO(response.content)).convert("RGB")

    # Resize to 1280x720 if needed (preserves aspect on 16:9 input)
    if img.size != (1280, 720):
        img = img.resize((1280, 720), Image.LANCZOS)

    draw = ImageDraw.Draw(img)

    font_size = overlay_layout.get("font_size_px", 120)
    font = load_font(overlay_layout.get("font_family", "Anton"), font_size)

    bbox = draw.textbbox((0, 0), headline, font=font)
    text_w = bbox[2] - bbox[0]
    text_h = bbox[3] - bbox[1]

    x, y = position_for_layout(
        overlay_layout.get("headline_position", "bottom-center"),
        1280, 720, text_w, text_h
    )

    draw_stroked_text(
        draw, (x, y), headline, font,
        fill=overlay_layout.get("headline_color", "#ffffff"),
        stroke=overlay_layout.get("headline_stroke", "#000000"),
        stroke_width=max(4, font_size // 20),
    )

    if subtitle:
        sub_font = load_font(overlay_layout.get("font_family", "Anton"), font_size // 3)
        sub_bbox = draw.textbbox((0, 0), subtitle, font=sub_font)
        sub_w = sub_bbox[2] - sub_bbox[0]
        sub_x = x + (text_w - sub_w) // 2
        sub_y = y + text_h + 20
        draw_stroked_text(
            draw, (sub_x, sub_y), subtitle, sub_font,
            fill=accent_color, stroke="#000000", stroke_width=3,
        )

    output = BytesIO()
    img.save(output, format="PNG", optimize=True)
    return output.getvalue()


# ---- n8n Code node entry point ----
# In n8n, this file's contents become the code of a Python Code node.
# Unwrap the n8n input structure, call render_overlay, return binary.

item = items[0]  # n8n's `items` global — list of input items
input_json = item.get("json", {})

plate_url = input_json["plate_url"]
layout = input_json["overlay_layout"]
headline = input_json["headline"]
subtitle = input_json.get("subtitle", "")
accent = input_json.get("accent_color", "#ff6b35")

png_bytes = render_overlay(plate_url, layout, headline, subtitle, accent)

return [{
    "json": {"overlay_applied": True, "width": 1280, "height": 720},
    "binary": {
        "data": {
            "data": png_bytes,
            "mimeType": "image/png",
            "fileName": "variation.png",
        }
    }
}]
