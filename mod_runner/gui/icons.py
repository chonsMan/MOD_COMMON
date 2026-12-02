#######################################################################################################################
# Title:   icons.py
# Author:  Jesse Harris
# Version: v1 (shared)
# Purpose: Small button icons drawn with Pillow, for glyphs Tk can't render reliably
# Notes:   Tk on Windows draws "⚙" (U+2699) from a fallback font that looks like a flower, so the Settings button
#          uses gear_icon() instead (engineer, 2026-11-13). Keep a reference to the returned image (e.g. on the
#          widget) or Tk drops it.
#######################################################################################################################
import math

from PIL import Image, ImageDraw, ImageTk


def gear_icon(size=16, color="#1B1F2A", teeth=8):
    """Anti-aliased gear as an ImageTk.PhotoImage (drawn 4x, then downsampled)."""
    k = 4
    n = size * k
    c = n / 2
    r_out, r_root, r_hole = 0.50 * n, 0.36 * n, 0.15 * n
    pts = []
    for i in range(teeth):
        a0 = 2 * math.pi * i / teeth
        step = 2 * math.pi / teeth
        # tooth: root -> tip (flat top) -> root, slightly tapered
        for frac, r in ((0.00, r_root), (0.12, r_out), (0.38, r_out), (0.50, r_root)):
            a = a0 + frac * step
            pts.append((c + r * math.cos(a), c + r * math.sin(a)))
    img = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.polygon(pts, fill=color)
    d.ellipse((c - r_root, c - r_root, c + r_root, c + r_root), fill=color)
    d.ellipse((c - r_hole, c - r_hole, c + r_hole, c + r_hole), fill=(0, 0, 0, 0))
    return ImageTk.PhotoImage(img.resize((size, size), Image.LANCZOS))
