#!/usr/bin/env python3
"""Generate PWA icons for tallinn-bus (run from the repo root: python3 tools/make-icons.py).

Flat blue tile with a white bus glyph. Produces:
  icon-192.png, icon-512.png            purpose "any"
  icon-maskable-512.png                 purpose "maskable" (glyph inside the 80% safe zone)
  apple-touch-icon.png                  180x180, opaque (iOS)
  favicon.ico                           16/32/48
"""
from PIL import Image, ImageDraw

BG = (47, 111, 237)          # #2f6fed
BG_DARK = (36, 90, 200)      # subtle bottom edge
FG = (255, 255, 255)


def rounded(draw, box, r, fill):
    draw.rounded_rectangle(box, radius=r, fill=fill)


def bus_glyph(img_size, scale, opaque_bg=True):
    """Draw tile of img_size px; glyph occupies `scale` of the canvas (centered)."""
    S = img_size
    img = Image.new("RGBA", (S, S), BG + (255,) if opaque_bg else (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    if opaque_bg:
        d.rectangle([0, 0, S, S], fill=BG)
        # a touch of depth at the bottom
        d.rectangle([0, int(S * 0.86), S, S], fill=BG_DARK)

    m = (1 - scale) / 2.0                 # margin
    def X(f): return int(S * (m + f * scale))
    def Y(f): return int(S * (m + f * scale))
    def L(f): return max(1, int(S * f * scale))

    # body
    rounded(d, [X(0.10), Y(0.14), X(0.90), Y(0.78)], L(0.12), FG)
    # window band (punched back to blue)
    rounded(d, [X(0.18), Y(0.24), X(0.82), Y(0.48)], L(0.06), BG)
    # door line
    d.rectangle([X(0.47), Y(0.24), X(0.53), Y(0.48)], fill=BG)
    # wheels (white with blue hub)
    for cx in (0.28, 0.72):
        d.ellipse([X(cx - 0.085), Y(0.72), X(cx + 0.085), Y(0.89)], fill=FG)
        d.ellipse([X(cx - 0.035), Y(0.755), X(cx + 0.035), Y(0.86)], fill=BG)
    # headlights
    for cx in (0.18, 0.82):
        d.ellipse([X(cx - 0.035), Y(0.58), X(cx + 0.035), Y(0.64)], fill=BG)
    return img


def main():
    bus_glyph(512, 0.86).save("icon-512.png")
    bus_glyph(192, 0.86).save("icon-192.png")
    bus_glyph(512, 0.60).save("icon-maskable-512.png")     # safe zone for Android masks
    bus_glyph(180, 0.82).convert("RGB").save("apple-touch-icon.png")
    bus_glyph(48, 0.86).save("favicon.ico", sizes=[(16, 16), (24, 24), (32, 32), (48, 48)])
    print("icons written")


if __name__ == "__main__":
    main()
