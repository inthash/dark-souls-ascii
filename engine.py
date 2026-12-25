"""
Katana ZERO ASCII CRT GIF Engine
--------------------------------
High-craft procedural ASCII art frame builder & CRT/VHS GIF renderer.
Produces razor-sharp truecolor monospace ASCII GIFs with phosphor bloom,
scanlines, chromatic aberration, VHS glitch/tracking, and raw .txt exports.
"""
from __future__ import annotations

import json
import math
import os
import random
from dataclasses import dataclass
from typing import Iterable, Sequence

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

# ---------------------------------------------------------------------------
# Color Palette (Katana ZERO Neo-Noir Synthwave)
# ---------------------------------------------------------------------------
PAL = {
    "void": (6, 4, 14),
    "night": (12, 8, 28),
    "plum_dark": (24, 10, 38),
    "slate_dark": (16, 20, 36),
    "steel": (72, 84, 112),
    "steel_light": (140, 158, 192),
    "white": (245, 248, 255),
    "warm_white": (255, 240, 214),
    "cyan": (0, 240, 255),
    "cyan_soft": (88, 212, 245),
    "cyan_dim": (20, 96, 130),
    "chronos": (32, 224, 255),
    "magenta": (255, 36, 142),
    "hot_pink": (255, 72, 180),
    "pink_soft": (255, 168, 212),
    "petal": (255, 138, 192),
    "crimson": (235, 28, 62),
    "blood": (200, 12, 48),
    "blood_dark": (96, 8, 28),
    "red_neon": (255, 48, 64),
    "purple": (148, 42, 225),
    "purple_dark": (62, 18, 108),
    "violet": (196, 88, 255),
    "gold": (255, 208, 64),
    "amber": (255, 148, 36),
    "orange": (255, 92, 28),
    "robe_dark": (30, 28, 44),
    "robe_mid": (54, 48, 74),
    "skin": (232, 178, 146),
    "skin_shade": (172, 118, 92),
    "brown": (118, 74, 48),
    "blonde": (248, 218, 118),
    "green_crt": (48, 255, 138),
    "green_dim": (16, 104, 58),
    "emerald": (38, 238, 162),
    "silver": (205, 214, 232),
    "sepia_dark": (28, 18, 10),
    "sepia_mid": (122, 82, 46),
    "sepia_light": (222, 176, 118),
}

# Pure printable ASCII shading ramps (guaranteed font & terminal safe)
RAMP_DENSE = " .'`^\",:;Il!i><~+_-?][}{1)(|\\/tfjrxnuvczXYUJCLQ0OZmwqpdbkhao*#MW&8%B@$"
RAMP_SIMPLE = " .:-=+*#%@"
RAMP_SOFT = " .,:;i1tfLCG08@"
RAMP_BLOCK = " .,-~:;+=*#%@"

# Crisp 5x5 uppercase/symbol bitmap font for dramatic ASCII banners
BIG_FONT_5X5: dict[str, list[str]] = {
    "A": [" ### ", "#   #", "#####", "#   #", "#   #"],
    "B": ["#### ", "#   #", "#### ", "#   #", "#### "],
    "C": [" ####", "#    ", "#    ", "#    ", " ####"],
    "D": ["#### ", "#   #", "#   #", "#   #", "#### "],
    "E": ["#####", "#    ", "#### ", "#    ", "#####"],
    "F": ["#####", "#    ", "#### ", "#    ", "#    "],
    "G": [" ####", "#    ", "#  ##", "#   #", " ####"],
    "H": ["#   #", "#   #", "#####", "#   #", "#   #"],
    "I": ["#####", "  #  ", "  #  ", "  #  ", "#####"],
    "J": ["  ###", "   # ", "   # ", "#  # ", " ##  "],
    "K": ["#   #", "#  # ", "###  ", "#  # ", "#   #"],
    "L": ["#    ", "#    ", "#    ", "#    ", "#####"],
    "M": ["#   #", "## ##", "# # #", "#   #", "#   #"],
    "N": ["#   #", "##  #", "# # #", "#  ##", "#   #"],
    "O": [" ### ", "#   #", "#   #", "#   #", " ### "],
    "P": ["#### ", "#   #", "#### ", "#    ", "#    "],
    "Q": [" ### ", "#   #", "# # #", "#  # ", " ## #"],
    "R": ["#### ", "#   #", "#### ", "#  # ", "#   #"],
    "S": [" ####", "#    ", " ### ", "    #", "#### "],
    "T": ["#####", "  #  ", "  #  ", "  #  ", "  #  "],
    "U": ["#   #", "#   #", "#   #", "#   #", " ### "],
    "V": ["#   #", "#   #", "#   #", " # # ", "  #  "],
    "W": ["#   #", "#   #", "# # #", "## ##", "#   #"],
    "X": ["#   #", " # # ", "  #  ", " # # ", "#   #"],
    "Y": ["#   #", " # # ", "  #  ", "  #  ", "  #  "],
    "Z": ["#####", "   # ", "  #  ", " #   ", "#####"],
    "0": [" ### ", "#  ##", "# # #", "##  #", " ### "],
    "1": ["  #  ", " ##  ", "  #  ", "  #  ", "#####"],
    "2": [" ### ", "#   #", "  ## ", " #   ", "#####"],
    "3": ["#### ", "    #", " ### ", "    #", "#### "],
    "4": ["#  # ", "#  # ", "#####", "   # ", "   # "],
    "5": ["#####", "#    ", "#### ", "    #", "#### "],
    "6": [" ### ", "#    ", "#### ", "#   #", " ### "],
    "7": ["#####", "   # ", "  #  ", " #   ", " #   "],
    "8": [" ### ", "#   #", " ### ", "#   #", " ### "],
    "9": [" ### ", "#   #", " ####", "    #", " ### "],
    " ": ["     ", "     ", "     ", "     ", "     "],
    ":": ["     ", "  #  ", "     ", "  #  ", "     "],
    ".": ["     ", "     ", "     ", "     ", "  #  "],
    ",": ["     ", "     ", "     ", "  #  ", " #   "],
    "!": ["  #  ", "  #  ", "  #  ", "     ", "  #  "],
    "?": [" ### ", "#   #", "  ## ", "     ", "  #  "],
    "-": ["     ", "     ", "#####", "     ", "     "],
    "/": ["    #", "   # ", "  #  ", " #   ", "#    "],
    "<": ["   # ", "  #  ", " #   ", "  #  ", "   # "],
    ">": [" #   ", "  #  ", "   # ", "  #  ", " #   "],
    "'": ["  #  ", "  #  ", "     ", "     ", "     "],
    "_": ["     ", "     ", "     ", "     ", "#####"],
}

# ---------------------------------------------------------------------------
# Color helpers
# ---------------------------------------------------------------------------
RGB = tuple[int, int, int]


def lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


def clamp01(t: float) -> float:
    return 0.0 if t < 0.0 else (1.0 if t > 1.0 else t)


def lerp_rgb(c1: RGB, c2: RGB, t: float) -> RGB:
    t = clamp01(t)
    return (
        int(c1[0] + (c2[0] - c1[0]) * t),
        int(c1[1] + (c2[1] - c1[1]) * t),
        int(c1[2] + (c2[2] - c1[2]) * t),
    )


def scale_rgb(c: RGB, s: float) -> RGB:
    return (
        max(0, min(255, int(c[0] * s))),
        max(0, min(255, int(c[1] * s))),
        max(0, min(255, int(c[2] * s))),
    )


def add_rgb(c1: RGB, c2: RGB) -> RGB:
    return (
        min(255, int(c1[0] + c2[0])),
        min(255, int(c1[1] + c2[1])),
        min(255, int(c1[2] + c2[2])),
    )


def hsv_to_rgb(h: float, s: float, v: float) -> RGB:
    h = h % 1.0
    i = int(h * 6.0)
    f = h * 6.0 - i
    p = v * (1.0 - s)
    q = v * (1.0 - f * s)
    t = v * (1.0 - (1.0 - f) * s)
    r, g, b = [
        (v, t, p),
        (q, v, p),
        (p, v, t),
        (p, q, v),
        (t, p, v),
        (v, p, q),
    ][i % 6]
    return (int(r * 255), int(g * 255), int(b * 255))


def sanitize_char(ch: str) -> int:
    if not ch:
        return 32
    code = ord(ch[0])
    if 32 <= code <= 126:
        return code
    # Friendly fallback mapping for occasional unicode arrows/blocks
    repl = {
        "►": ">", "◄": "<", "▲": "^", "▼": "v",
        "█": "#", "▓": "%", "▒": "*", "░": ":",
        "▀": "^", "▄": "_", "─": "-", "│": "|",
        "┌": "+", "┐": "+", "└": "+", "┘": "+",
        "═": "=", "║": "|", "●": "o", "○": "o",
        "•": "*", "—": "-", "–": "-", "…": ".",
    }
    return ord(repl.get(ch[0], "#"))


def _angle_char(dx: float, dy: float) -> str:
    """Pick crisp directional ASCII stroke based on vector direction (char coords)."""
    if abs(dx) < 1e-6 and abs(dy) < 1e-6:
        return "*"
    # Account for typical char height ~1.9x width
    ang = math.degrees(math.atan2(dy * 1.9, dx)) % 180.0
    if ang < 22.5 or ang >= 157.5:
        return "-"
    if ang < 67.5:
        return "\\"
    if ang < 112.5:
        return "|"
    return "/"


# ---------------------------------------------------------------------------
# AsciiCanvas
# ---------------------------------------------------------------------------
class AsciiCanvas:
    """
    A truecolor ASCII cell buffer with per-cell foreground, background, and
    additive emissive glow layers.
    """

    def __init__(
        self,
        cols: int = 104,
        rows: int = 38,
        bg: RGB = (6, 4, 14),
        fg: RGB = (220, 230, 250),
        aspect: float = 1.9,
    ) -> None:
        self.cols = cols
        self.rows = rows
        self.aspect = aspect
        self.chars = np.full((rows, cols), 32, dtype=np.uint8)
        self.fg = np.empty((rows, cols, 3), dtype=np.uint8)
        self.fg[:, :] = fg
        self.bg = np.empty((rows, cols, 3), dtype=np.uint8)
        self.bg[:, :] = bg
        self.glow = np.zeros((rows, cols, 3), dtype=np.float32)

    def copy(self) -> "AsciiCanvas":
        c = AsciiCanvas(self.cols, self.rows, aspect=self.aspect)
        c.chars = self.chars.copy()
        c.fg = self.fg.copy()
        c.bg = self.bg.copy()
        c.glow = self.glow.copy()
        return c

    def clear(self, bg: RGB | None = None) -> None:
        self.chars.fill(32)
        if bg is not None:
            self.bg[:, :] = bg
        self.glow.fill(0.0)

    def in_bounds(self, x: int, y: int) -> bool:
        return 0 <= x < self.cols and 0 <= y < self.rows

    def set_cell(
        self,
        x: int,
        y: int,
        ch: str,
        fg: RGB | None = None,
        bg: RGB | None = None,
        glow: float = 0.0,
        glow_color: RGB | None = None,
        skip_space: bool = False,
    ) -> None:
        if not (0 <= x < self.cols and 0 <= y < self.rows):
            return
        if skip_space and (not ch or ch == " "):
            if bg is not None:
                self.bg[y, x] = bg
            return
        self.chars[y, x] = sanitize_char(ch)
        if fg is not None:
            self.fg[y, x] = fg
        if bg is not None:
            self.bg[y, x] = bg
        if glow > 0.0:
            gc = glow_color if glow_color is not None else (
                tuple(int(v) for v in self.fg[y, x]) if fg is None else fg
            )
            self.glow[y, x, 0] = min(255.0, self.glow[y, x, 0] + gc[0] * glow)
            self.glow[y, x, 1] = min(255.0, self.glow[y, x, 1] + gc[1] * glow)
            self.glow[y, x, 2] = min(255.0, self.glow[y, x, 2] + gc[2] * glow)

    def add_glow(self, x: int, y: int, color: RGB, strength: float = 0.5) -> None:
        if 0 <= x < self.cols and 0 <= y < self.rows and strength > 0:
            self.glow[y, x, 0] = min(255.0, self.glow[y, x, 0] + color[0] * strength)
            self.glow[y, x, 1] = min(255.0, self.glow[y, x, 1] + color[1] * strength)
            self.glow[y, x, 2] = min(255.0, self.glow[y, x, 2] + color[2] * strength)

    def blend_bg(self, x: int, y: int, color: RGB, alpha: float) -> None:
        if 0 <= x < self.cols and 0 <= y < self.rows:
            a = clamp01(alpha)
            cur = self.bg[y, x]
            self.bg[y, x, 0] = int(cur[0] * (1 - a) + color[0] * a)
            self.bg[y, x, 1] = int(cur[1] * (1 - a) + color[1] * a)
            self.bg[y, x, 2] = int(cur[2] * (1 - a) + color[2] * a)

    def fill_gradient_v(self, c_top: RGB, c_bot: RGB, y0: int = 0, y1: int | None = None) -> None:
        if y1 is None:
            y1 = self.rows
        y0 = max(0, y0)
        y1 = min(self.rows, y1)
        h = max(1, y1 - y0 - 1)
        for y in range(y0, y1):
            t = (y - y0) / h
            self.bg[y, :] = lerp_rgb(c_top, c_bot, t)

    def fill_gradient_h(self, c_left: RGB, c_right: RGB, x0: int = 0, x1: int | None = None) -> None:
        if x1 is None:
            x1 = self.cols
        x0 = max(0, x0)
        x1 = min(self.cols, x1)
        w = max(1, x1 - x0 - 1)
        for x in range(x0, x1):
            t = (x - x0) / w
            self.bg[:, x] = lerp_rgb(c_left, c_right, t)

    def fill_rect(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        ch: str | None = " ",
        fg: RGB | None = None,
        bg: RGB | None = None,
        glow: float = 0.0,
    ) -> None:
        ax, bx = max(0, int(x0)), min(self.cols - 1, int(x1))
        ay, by = max(0, int(y0)), min(self.rows - 1, int(y1))
        if ax > bx or ay > by:
            return
        if bg is not None:
            self.bg[ay : by + 1, ax : bx + 1] = bg
        if ch is not None:
            self.chars[ay : by + 1, ax : bx + 1] = sanitize_char(ch)
        if fg is not None:
            self.fg[ay : by + 1, ax : bx + 1] = fg
        if glow > 0 and fg is not None:
            self.glow[ay : by + 1, ax : bx + 1, 0] = np.minimum(255.0, self.glow[ay : by + 1, ax : bx + 1, 0] + fg[0] * glow)
            self.glow[ay : by + 1, ax : bx + 1, 1] = np.minimum(255.0, self.glow[ay : by + 1, ax : bx + 1, 1] + fg[1] * glow)
            self.glow[ay : by + 1, ax : bx + 1, 2] = np.minimum(255.0, self.glow[ay : by + 1, ax : bx + 1, 2] + fg[2] * glow)

    def draw_box(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        fg: RGB,
        bg: RGB | None = None,
        glow: float = 0.25,
        h_ch: str = "-",
        v_ch: str = "|",
        c_ch: str = "+",
    ) -> None:
        if bg is not None:
            self.fill_rect(x0, y0, x1, y1, " ", fg, bg)
        for x in range(x0, x1 + 1):
            self.set_cell(x, y0, c_ch if x in (x0, x1) else h_ch, fg, glow=glow)
            self.set_cell(x, y1, c_ch if x in (x0, x1) else h_ch, fg, glow=glow)
        for y in range(y0 + 1, y1):
            self.set_cell(x0, y, v_ch, fg, glow=glow)
            self.set_cell(x1, y, v_ch, fg, glow=glow)

    def put_text(
        self,
        x: int,
        y: int,
        text: str,
        fg: RGB,
        bg: RGB | None = None,
        glow: float = 0.2,
        transparent_space: bool = False,
    ) -> None:
        for i, ch in enumerate(text):
            if transparent_space and ch == " ":
                continue
            self.set_cell(int(x) + i, int(y), ch, fg, bg, glow=glow)

    def put_text_center(
        self,
        y: int,
        text: str,
        fg: RGB,
        bg: RGB | None = None,
        glow: float = 0.2,
        cx: int | None = None,
        transparent_space: bool = False,
    ) -> None:
        center = self.cols // 2 if cx is None else cx
        x = center - len(text) // 2
        self.put_text(x, y, text, fg, bg, glow=glow, transparent_space=transparent_space)

    def put_art(
        self,
        x: int,
        y: int,
        art: str | Sequence[str],
        fg: RGB,
        bg: RGB | None = None,
        glow: float = 0.15,
        flip_x: bool = False,
        transparent: str = " ",
    ) -> None:
        """Stamp multiline ASCII art block onto canvas with optional flip & transparency."""
        lines = art.strip("\n").splitlines() if isinstance(art, str) else list(art)
        flip_map = str.maketrans("/\\<>()[]{}", "\\/><)(][}{")
        for dy, line in enumerate(lines):
            if flip_x:
                line = line[::-1].translate(flip_map)
            for dx, ch in enumerate(line):
                if ch in transparent:
                    continue
                self.set_cell(int(x) + dx, int(y) + dy, ch, fg, bg, glow=glow)

    def draw_big_text(
        self,
        text: str,
        cx: int,
        y0: int,
        fill_ch: str = "#",
        fg: RGB = (255, 255, 255),
        fg_bottom: RGB | None = None,
        shadow_fg: RGB | None = None,
        glow: float = 0.55,
        scale_x: int = 1,
        scale_y: int = 1,
        spacing: int = 1,
        edge_ch: str | None = None,
    ) -> tuple[int, int, int, int]:
        """Render bold 5x5 bitmap ASCII banner text centered at cx."""
        text = text.upper()
        gw = 5 * scale_x
        total_w = len(text) * (gw + spacing) - spacing
        start_x = cx - total_w // 2
        gh = 5 * scale_y

        if shadow_fg is not None:
            cur_x = start_x
            for ch in text:
                glyph = BIG_FONT_5X5.get(ch, BIG_FONT_5X5[" "])
                for r, row in enumerate(glyph):
                    for c, px in enumerate(row):
                        if px == "#":
                            for sy in range(scale_y):
                                for sx in range(scale_x):
                                    self.set_cell(
                                        cur_x + c * scale_x + sx + 1,
                                        y0 + r * scale_y + sy + 1,
                                        "." if edge_ch is None else edge_ch,
                                        shadow_fg,
                                        glow=glow * 0.35,
                                    )
                cur_x += gw + spacing

        cur_x = start_x
        for ch in text:
            glyph = BIG_FONT_5X5.get(ch, BIG_FONT_5X5[" "])
            for r, row in enumerate(glyph):
                for c, px in enumerate(row):
                    if px == "#":
                        t = r / 4.0
                        col = lerp_rgb(fg, fg_bottom, t) if fg_bottom is not None else fg
                        for sy in range(scale_y):
                            for sx in range(scale_x):
                                self.set_cell(
                                    cur_x + c * scale_x + sx,
                                    y0 + r * scale_y + sy,
                                    fill_ch,
                                    col,
                                    glow=glow,
                                )
            cur_x += gw + spacing
        return (start_x, y0, start_x + total_w, y0 + gh)

    def draw_line(
        self,
        x0: float,
        y0: float,
        x1: float,
        y1: float,
        fg: RGB,
        ch: str | None = None,
        glow: float = 0.25,
        c_end: RGB | None = None,
        thickness: int = 1,
    ) -> None:
        dx, dy = x1 - x0, y1 - y0
        steps = max(1, int(max(abs(dx), abs(dy) * 1.6) * 1.5))
        auto_ch = _angle_char(dx, dy) if ch is None else ch
        for i in range(steps + 1):
            t = i / steps
            x = int(round(x0 + dx * t))
            y = int(round(y0 + dy * t))
            col = lerp_rgb(fg, c_end, t) if c_end is not None else fg
            if thickness <= 1:
                self.set_cell(x, y, auto_ch, col, glow=glow)
            else:
                rad = thickness // 2
                for oy in range(-rad, rad + 1):
                    for ox in range(-rad, rad + 1):
                        if ox * ox + (oy * 1.8) ** 2 <= (rad + 0.5) ** 2:
                            self.set_cell(x + ox, y + oy, auto_ch, col, glow=glow)

    def draw_circle(
        self,
        cx: float,
        cy: float,
        r: float,
        fg: RGB,
        ch: str = "*",
        fill: bool = False,
        glow: float = 0.2,
        ring_width: float = 0.9,
        bg_tint: RGB | None = None,
        bg_alpha: float = 0.0,
    ) -> None:
        rx = max(0.5, r)
        ry = max(0.5, r / self.aspect)
        x0 = max(0, int(cx - rx - 2))
        x1 = min(self.cols - 1, int(cx + rx + 2))
        y0 = max(0, int(cy - ry - 2))
        y1 = min(self.rows - 1, int(cy + ry + 2))
        for y in range(y0, y1 + 1):
            dy = (y - cy) * self.aspect
            for x in range(x0, x1 + 1):
                dx = x - cx
                d = math.hypot(dx, dy)
                if fill and d <= r:
                    if bg_tint is not None and bg_alpha > 0:
                        self.blend_bg(x, y, bg_tint, bg_alpha * (1.0 - 0.5 * d / max(r, 1e-4)))
                    self.set_cell(x, y, ch, fg, glow=glow)
                elif not fill and abs(d - r) <= ring_width:
                    self.set_cell(x, y, ch, fg, glow=glow)

    def add_glow_radial(
        self,
        cx: float,
        cy: float,
        radius: float,
        color: RGB,
        strength: float = 0.7,
        tint_bg: float = 0.0,
        falloff: float = 2.0,
    ) -> None:
        """Vectorized radial phosphor bloom halo in cell space (aspect-corrected)."""
        if radius <= 0.1 or strength <= 0.0:
            return
        yy, xx = np.ogrid[0 : self.rows, 0 : self.cols]
        dy = (yy - cy) * self.aspect
        dx = xx - cx
        dist = np.sqrt(dx * dx + dy * dy)
        mask = dist < radius
        if not np.any(mask):
            return
        w = np.zeros_like(dist, dtype=np.float32)
        w[mask] = np.power(1.0 - dist[mask] / radius, falloff) * strength
        self.glow[:, :, 0] = np.minimum(255.0, self.glow[:, :, 0] + color[0] * w)
        self.glow[:, :, 1] = np.minimum(255.0, self.glow[:, :, 1] + color[1] * w)
        self.glow[:, :, 2] = np.minimum(255.0, self.glow[:, :, 2] + color[2] * w)
        if tint_bg > 0.0:
            a = np.clip(w * tint_bg, 0.0, 0.92)[:, :, None]
            col_arr = np.array(color, dtype=np.float32)[None, None, :]
            self.bg = np.clip(self.bg.astype(np.float32) * (1.0 - a) + col_arr * a, 0, 255).astype(np.uint8)

    def add_glow_segment(
        self,
        x0: float,
        y0: float,
        x1: float,
        y1: float,
        radius: float,
        color: RGB,
        strength: float = 0.8,
        tint_bg: float = 0.18,
    ) -> None:
        """Vectorized glowing laser/slash/beam segment."""
        yy, xx = np.mgrid[0 : self.rows, 0 : self.cols].astype(np.float32)
        px, py = xx, yy * self.aspect
        ax, ay = float(x0), float(y0) * self.aspect
        bx, by = float(x1), float(y1) * self.aspect
        abx, aby = bx - ax, by - ay
        denom = abx * abx + aby * aby
        if denom < 1e-6:
            self.add_glow_radial(x0, y0, radius, color, strength, tint_bg)
            return
        t = np.clip(((px - ax) * abx + (py - ay) * aby) / denom, 0.0, 1.0)
        dist = np.sqrt((px - (ax + t * abx)) ** 2 + (py - (ay + t * aby)) ** 2)
        w = np.clip(1.0 - dist / radius, 0.0, 1.0) ** 2.0 * strength
        self.glow[:, :, 0] = np.minimum(255.0, self.glow[:, :, 0] + color[0] * w)
        self.glow[:, :, 1] = np.minimum(255.0, self.glow[:, :, 1] + color[1] * w)
        self.glow[:, :, 2] = np.minimum(255.0, self.glow[:, :, 2] + color[2] * w)
        if tint_bg > 0.0:
            a = np.clip(w * tint_bg, 0.0, 0.85)[:, :, None]
            col_arr = np.array(color, dtype=np.float32)[None, None, :]
            self.bg = np.clip(self.bg.astype(np.float32) * (1.0 - a) + col_arr * a, 0, 255).astype(np.uint8)

    def draw_bezier_slash(
        self,
        p0: tuple[float, float],
        p1: tuple[float, float],
        p2: tuple[float, float],
        color_outer: RGB,
        color_core: RGB = (255, 255, 255),
        max_width: float = 2.4,
        progress: float = 1.0,
        tail: float = 0.0,
        glow: float = 0.85,
        samples: int = 180,
    ) -> None:
        """Signature curved tapered Katana ZERO slash arc with glowing white core."""
        t0, t1 = clamp01(tail), clamp01(progress)
        if t1 <= t0 + 0.01:
            return
        for i in range(samples + 1):
            u = i / samples
            t = lerp(t0, t1, u)
            omt = 1.0 - t
            x = omt * omt * p0[0] + 2 * omt * t * p1[0] + t * t * p2[0]
            y = omt * omt * p0[1] + 2 * omt * t * p1[1] + t * t * p2[1]
            # Tangent for directional ASCII stroke
            tx = 2 * omt * (p1[0] - p0[0]) + 2 * t * (p2[0] - p1[0])
            ty = 2 * omt * (p1[1] - p0[1]) + 2 * t * (p2[1] - p1[1])
            ch = _angle_char(tx, ty)
            # Tapered blade width peaking around u=0.6
            w = max_width * (math.sin(u * math.pi) ** 0.7)
            if w > 0.4:
                rad_x = int(math.ceil(w))
                rad_y = int(math.ceil(w / self.aspect))
                for oy in range(-rad_y, rad_y + 1):
                    for ox in range(-rad_x, rad_x + 1):
                        d = math.hypot(ox, oy * self.aspect)
                        if d <= w:
                            core = 1.0 - d / max(w, 1e-4)
                            col = lerp_rgb(color_outer, color_core, core ** 1.25)
                            sc = "#" if core > 0.62 else ("*" if core > 0.35 else ch)
                            self.set_cell(int(round(x)) + ox, int(round(y)) + oy, sc, col, glow=glow * (0.35 + 0.65 * core))
            else:
                self.set_cell(int(round(x)), int(round(y)), ch, lerp_rgb(color_outer, color_core, 0.55), glow=glow * 0.55)

    def draw_capsule(
        self,
        x0: float,
        y0: float,
        x1: float,
        y1: float,
        radius: float,
        fg: RGB,
        ch: str = "#",
        shade_fg: RGB | None = None,
        glow: float = 0.0,
    ) -> None:
        """Draw a solid aspect-corrected capsule (great for limbs, coats, weapons)."""
        min_x = max(0, int(min(x0, x1) - radius - 2))
        max_x = min(self.cols - 1, int(max(x0, x1) + radius + 2))
        min_y = max(0, int(min(y0, y1) - radius / self.aspect - 2))
        max_y = min(self.rows - 1, int(max(y0, y1) + radius / self.aspect + 2))
        ax, ay = x0, y0 * self.aspect
        bx, by = x1, y1 * self.aspect
        abx, aby = bx - ax, by - ay
        denom = abx * abx + aby * aby
        for y in range(min_y, max_y + 1):
            py = y * self.aspect
            for x in range(min_x, max_x + 1):
                if denom < 1e-6:
                    t = 0.0
                else:
                    t = clamp01(((x - ax) * abx + (py - ay) * aby) / denom)
                d = math.hypot(x - (ax + t * abx), py - (ay + t * aby))
                if d <= radius:
                    edge = d / max(radius, 1e-4)
                    col = lerp_rgb(fg, shade_fg, edge) if shade_fg is not None else fg
                    c = ch if edge < 0.72 else (_angle_char(abx, aby / self.aspect) if len(ch) == 1 else ch[0])
                    self.set_cell(x, y, c, col, glow=glow * (1.0 - 0.5 * edge))

    def composite_raster_ascii(
        self,
        img: Image.Image,
        ramp: str = RAMP_SIMPLE,
        edge_chars: bool = True,
        edge_thresh: float = 0.24,
        alpha_thresh: float = 0.12,
        lum_floor: float = 0.03,
        glow_thresh: float = 0.55,
        glow_scale: float = 0.65,
        bg_mix: float = 0.28,
        x_off: int = 0,
        y_off: int = 0,
        target_w: int | None = None,
        target_h: int | None = None,
    ) -> None:
        """
        Convert a PIL RGB/RGBA raster illustration into sharp directional ASCII art
        and composite it directly onto this canvas.
        Great for animating crisp high-silhouette Katana ZERO characters & props
        while keeping 100% pure printable ASCII aesthetic!
        """
        tw = self.cols if target_w is None else target_w
        th = self.rows if target_h is None else target_h
        rgba = img.convert("RGBA").resize((tw, th), Image.Resampling.BILINEAR)
        arr = np.asarray(rgba, dtype=np.float32) / 255.0
        rgb = arr[:, :, :3]
        alpha = arr[:, :, 3]
        lum = 0.2126 * rgb[:, :, 0] + 0.7152 * rgb[:, :, 1] + 0.0722 * rgb[:, :, 2]

        # Precompute simple Sobel gradients for crisp directional edge strokes
        if edge_chars:
            padded = np.pad(lum * alpha, 1, mode="edge")
            gx = (
                (padded[:-2, 2:] + 2 * padded[1:-1, 2:] + padded[2:, 2:])
                - (padded[:-2, :-2] + 2 * padded[1:-1, :-2] + padded[2:, :-2])
            )
            gy = (
                (padded[2:, :-2] + 2 * padded[2:, 1:-1] + padded[2:, 2:])
                - (padded[:-2, :-2] + 2 * padded[:-2, 1:-1] + padded[:-2, 2:])
            )
            gmag = np.sqrt(gx * gx + gy * gy)

        r_len = len(ramp) - 1
        for y in range(th):
            cy = y + y_off
            if not (0 <= cy < self.rows):
                continue
            for x in range(tw):
                cx = x + x_off
                if not (0 <= cx < self.cols):
                    continue
                a = float(alpha[y, x])
                if a < alpha_thresh:
                    continue
                lv = float(lum[y, x])
                if lv < lum_floor:
                    continue
                fg_c = (
                    int(min(255, rgb[y, x, 0] * 255.0)),
                    int(min(255, rgb[y, x, 1] * 255.0)),
                    int(min(255, rgb[y, x, 2] * 255.0)),
                )
                if bg_mix > 0.0:
                    self.blend_bg(cx, cy, fg_c, bg_mix * a * min(1.0, lv + 0.25))

                ch = None
                if edge_chars and float(gmag[y, x]) > edge_thresh:
                    # Edge tangent is perpendicular to gradient
                    ang = math.degrees(math.atan2(float(gx[y, x]) * self.aspect, -float(gy[y, x]))) % 180.0
                    if ang < 22.5 or ang >= 157.5:
                        ch = "-"
                    elif ang < 67.5:
                        ch = "\\"
                    elif ang < 112.5:
                        ch = "|"
                    else:
                        ch = "/"
                if ch is None:
                    idx = max(1, min(r_len, int(round(lv * r_len))))
                    ch = ramp[idx]

                gl = max(0.0, (lv - glow_thresh) / max(1e-4, 1.0 - glow_thresh)) * glow_scale * a
                self.set_cell(cx, cy, ch, fg_c, glow=gl)

    def fill_polygon(
        self,
        pts: Sequence[tuple[float, float]],
        ch: str,
        fg: RGB,
        bg: RGB | None = None,
        glow: float = 0.0,
    ) -> None:
        if len(pts) < 3:
            return
        ys = [p[1] for p in pts]
        y_min = max(0, int(math.floor(min(ys))))
        y_max = min(self.rows - 1, int(math.ceil(max(ys))))
        n = len(pts)
        for y in range(y_min, y_max + 1):
            yf = y + 0.01
            xs = []
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 <= yf < y2) or (y2 <= yf < y1):
                    x_int = x1 + (yf - y1) * (x2 - x1) / (y2 - y1)
                    xs.append(x_int)
            xs.sort()
            for j in range(0, len(xs) - 1, 2):
                xa = max(0, int(math.ceil(xs[j])))
                xb = min(self.cols - 1, int(math.floor(xs[j + 1])))
                for x in range(xa, xb + 1):
                    self.set_cell(x, y, ch, fg, bg, glow=glow)

    def add_rain(
        self,
        frame_idx: int,
        count: int = 90,
        color: RGB = (108, 198, 255),
        wind: float = 0.35,
        speed: float = 2.4,
        ch: str = "/",
        seed: int = 42,
        glow: float = 0.16,
        alpha_bg: float = 0.0,
        clip_rect: tuple[int, int, int, int] | None = None,
    ) -> None:
        rng = random.Random(seed)
        x0, y0, x1, y1 = clip_rect if clip_rect else (0, 0, self.cols - 1, self.rows - 1)
        w = max(1, x1 - x0 + 1)
        h = max(1, y1 - y0 + 1)
        for i in range(count):
            bx = rng.uniform(0, w)
            by = rng.uniform(0, h)
            sp = speed * rng.uniform(0.65, 1.35)
            bright = rng.uniform(0.35, 1.0)
            y = int(y0 + (by + frame_idx * sp) % h)
            x = int(x0 + (bx - frame_idx * sp * wind) % w)
            col = scale_rgb(color, bright)
            if x0 <= x <= x1 and y0 <= y <= y1:
                self.set_cell(x, y, ch, col, glow=glow * bright)
                if alpha_bg > 0:
                    self.blend_bg(x, y, col, alpha_bg * bright)
                if bright > 0.8 and y - 1 >= y0:
                    tx = x + (1 if wind > 0.15 else 0)
                    if x0 <= tx <= x1:
                        self.set_cell(tx, y - 1, "`" if wind > 0.15 else "|", scale_rgb(color, bright * 0.45), glow=glow * 0.3)

    def add_stars(
        self,
        frame_idx: int,
        count: int = 45,
        color: RGB = (160, 200, 255),
        max_y: int | None = None,
        seed: int = 7,
    ) -> None:
        rng = random.Random(seed)
        my = self.rows // 2 if max_y is None else max_y
        for _ in range(count):
            x = rng.randint(0, self.cols - 1)
            y = rng.randint(0, max(0, my - 1))
            phase = rng.uniform(0, 6.28)
            tw = 0.45 + 0.55 * (0.5 + 0.5 * math.sin(frame_idx * 0.35 + phase))
            ch = "+" if tw > 0.88 else ("*" if tw > 0.65 else ".")
            if self.chars[y, x] == 32:
                self.set_cell(x, y, ch, scale_rgb(color, tw), glow=0.18 * tw)

    def add_vhs_hud(
        self,
        frame_idx: int,
        mode: str = "PLAY",
        tape_label: str = "NEW MECCA // 00:01:42",
        accent: RGB = (255, 255, 255),
        rec_color: RGB = (255, 42, 72),
        border: bool = True,
    ) -> None:
        if border:
            bc = scale_rgb(accent, 0.35)
            # Subtle VCR corner brackets
            for dx in range(4):
                self.set_cell(1 + dx, 1, "=" if dx > 0 else "+", bc, glow=0.1)
                self.set_cell(self.cols - 2 - dx, 1, "=" if dx > 0 else "+", bc, glow=0.1)
                self.set_cell(1 + dx, self.rows - 2, "=" if dx > 0 else "+", bc, glow=0.1)
                self.set_cell(self.cols - 2 - dx, self.rows - 2, "=" if dx > 0 else "+", bc, glow=0.1)
            self.set_cell(1, 2, "|", bc, glow=0.1)
            self.set_cell(self.cols - 2, 2, "|", bc, glow=0.1)
            self.set_cell(1, self.rows - 3, "|", bc, glow=0.1)
            self.set_cell(self.cols - 2, self.rows - 3, "|", bc, glow=0.1)

        blink = (frame_idx // 4) % 2 == 0
        icon = {
            "PLAY": "> PLAY",
            "REW": "<< REW",
            "FF": ">> FF",
            "PAUSE": "|| PAUSE",
            "REC": "o REC",
            "STOP": "[] STOP",
        }.get(mode, mode)
        self.put_text(3, 1, f" {icon} ", accent, bg=(12, 6, 22), glow=0.35)
        if blink or mode != "REC":
            self.put_text(self.cols - 9, 1, " REC ", rec_color if blink else scale_rgb(rec_color, 0.4), bg=(18, 6, 16), glow=0.45 if blink else 0.1)
            self.set_cell(self.cols - 4, 1, "*", rec_color if blink else scale_rgb(rec_color, 0.3), bg=(18, 6, 16), glow=0.6 if blink else 0.0)
        secs = (frame_idx * 3) % 60
        mins = 14 + ((frame_idx * 3) // 60)
        stamp = f"SP {mins:02d}:{secs:02d}:{(frame_idx * 17) % 99:02d}"
        self.put_text(3, self.rows - 2, f" {tape_label} ", scale_rgb(accent, 0.8), bg=(10, 6, 18), glow=0.2)
        self.put_text(self.cols - len(stamp) - 5, self.rows - 2, f" {stamp} ", scale_rgb(accent, 0.8), bg=(10, 6, 18), glow=0.2)

    def to_plain_text(self) -> str:
        return "\n".join("".join(chr(int(c)) for c in row) for row in self.chars)


# ---------------------------------------------------------------------------
# Glyph-cached CRT Renderer
# ---------------------------------------------------------------------------
_FONT_CACHE: dict[tuple[str, int], tuple[ImageFont.FreeTypeFont, int, int, dict[int, np.ndarray]]] = {}


def _find_mono_font() -> str:
    candidates = [
        r"C:\Windows\Fonts\consolab.ttf",
        r"C:\Windows\Fonts\consola.ttf",
        r"C:\Windows\Fonts\lucon.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf",
    ]
    for path in candidates:
        if os.path.exists(path):
            return path
    return ""


def _get_font_pack(font_size: int = 15, bold: bool = True):
    path = _find_mono_font() if bold else r"C:\Windows\Fonts\consola.ttf"
    if not path or not os.path.exists(path):
        path = _find_mono_font()
    key = (path, font_size)
    if key in _FONT_CACHE:
        return _FONT_CACHE[key]
    font = ImageFont.truetype(path, font_size) if path else ImageFont.load_default()
    ascent, descent = font.getmetrics()
    cw = max(6, int(round(font.getlength("M"))))
    # Tight arcade monospace pitch (no vertical gaps between ASCII block rows)
    ch = max(10, int(round(font_size * 1.02)))
    # Pre-bake printable ASCII 32..126 alpha masks
    glyphs: dict[int, np.ndarray] = {}
    y_off = int(round((ch - (ascent + descent * 0.45)) * 0.5)) - 1
    for code in range(32, 127):
        img = Image.new("L", (cw, ch), 0)
        dr = ImageDraw.Draw(img)
        dr.text((0, y_off), chr(code), fill=255, font=font)
        glyphs[code] = np.asarray(img, dtype=np.float32) / 255.0
    _FONT_CACHE[key] = (font, cw, ch, glyphs)
    return _FONT_CACHE[key]


def cell_aspect(font_size: int = 15, bold: bool = True) -> float:
    """Return actual pixel height / pixel width ratio of a rendered ASCII cell."""
    _, cw, ch, _ = _get_font_pack(font_size, bold=bold)
    return ch / cw


def render_canvas(
    canvas: AsciiCanvas,
    font_size: int = 15,
    scanlines: float = 0.14,
    bloom_strength: float = 0.65,
    bloom_radius: float = 8.0,
    chromatic: int = 0,
    vignette: float = 0.28,
    vhs_tear: float = 0.0,
    grain: float = 0.0,
    frame_seed: int = 0,
    tint_rgb: RGB | None = None,
    tint_alpha: float = 0.0,
    bold: bool = True,
) -> Image.Image:
    """
    Render an AsciiCanvas into a crisp CRT-styled RGB PIL Image.
    """
    _, cw, ch, glyphs = _get_font_pack(font_size, bold=bold)
    rows, cols = canvas.rows, canvas.cols
    w, h = cols * cw, rows * ch

    # 1. Background raster (nearest upsample from cell grid)
    bg_img = np.repeat(np.repeat(canvas.bg, ch, axis=0), cw, axis=1).astype(np.float32)

    # 2. Text foreground & alpha mask raster
    fg_img = np.zeros((h, w, 3), dtype=np.float32)
    alpha_mask = np.zeros((h, w), dtype=np.float32)
    chars = canvas.chars
    fg = canvas.fg
    for r in range(rows):
        y0 = r * ch
        row_chars = chars[r]
        row_fg = fg[r]
        for c in range(cols):
            code = int(row_chars[c])
            if code == 32:
                continue
            g = glyphs.get(code)
            if g is None:
                continue
            x0 = c * cw
            alpha_mask[y0 : y0 + ch, x0 : x0 + cw] = g
            fg_img[y0 : y0 + ch, x0 : x0 + cw] = row_fg[c]

    # 3. Phosphor bloom layer (from per-cell glow map + faint glyph bleed)
    if bloom_strength > 0.0:
        # Downscale glow slightly for ultra-fast smooth wide Gaussian bloom
        glow_small = Image.fromarray(np.clip(canvas.glow, 0, 255).astype(np.uint8), mode="RGB")
        bloom_w = max(8, w // 3)
        bloom_h = max(8, h // 3)
        glow_wide = glow_small.resize((bloom_w, bloom_h), Image.Resampling.BILINEAR).filter(
            ImageFilter.GaussianBlur(radius=max(1.5, bloom_radius / 3.0))
        )
        glow_tight = glow_small.resize((bloom_w, bloom_h), Image.Resampling.BILINEAR).filter(
            ImageFilter.GaussianBlur(radius=max(0.8, bloom_radius / 6.5))
        )
        gw_arr = np.asarray(glow_wide.resize((w, h), Image.Resampling.BILINEAR), dtype=np.float32)
        gt_arr = np.asarray(glow_tight.resize((w, h), Image.Resampling.BILINEAR), dtype=np.float32)
        bloom = (gw_arr * 0.65 + gt_arr * 0.55) * bloom_strength
    else:
        bloom = 0.0

    # Composite crisp glyphs over bg + bloom
    a3 = alpha_mask[:, :, None]
    out = bg_img + bloom * (1.0 - 0.35 * a3)
    out = out * (1.0 - a3) + fg_img * a3 + bloom * 0.22 * a3

    # 4. Chromatic aberration (horizontal R/B channel shift — great for VHS/glitches!)
    if chromatic > 0:
        sh = int(chromatic)
        r_ch = np.roll(out[:, :, 0], -sh, axis=1)
        b_ch = np.roll(out[:, :, 2], sh, axis=1)
        out[:, :, 0] = out[:, :, 0] * 0.38 + r_ch * 0.62
        out[:, :, 2] = out[:, :, 2] * 0.38 + b_ch * 0.62

    # 5. VHS horizontal tracking tear bands
    if vhs_tear > 0.0:
        rng = random.Random(frame_seed * 997 + 13)
        num_bands = max(1, int(vhs_tear * 8))
        for _ in range(num_bands):
            by = rng.randint(0, h - 10)
            bh = rng.randint(2, max(4, int(14 * vhs_tear)))
            shift = rng.randint(-int(18 * vhs_tear) - 2, int(18 * vhs_tear) + 2)
            out[by : by + bh] = np.roll(out[by : by + bh], shift, axis=1)
            # Subtle white static line edge
            if rng.random() < 0.65:
                out[by : min(h, by + 1)] += rng.uniform(35, 95)

    # 6. Optional color wash tint (e.g. Chronos cyan or Rewind crimson)
    if tint_rgb is not None and tint_alpha > 0.0:
        t = np.array(tint_rgb, dtype=np.float32)[None, None, :]
        out = out * (1.0 - tint_alpha) + t * tint_alpha

    # 7. CRT scanlines (subtle crisp horizontal phosphor rows)
    if scanlines > 0.0:
        mask = np.ones((h, 1, 1), dtype=np.float32)
        mask[1::2, 0, 0] = 1.0 - scanlines
        out *= mask

    # 8. Soft vignette
    if vignette > 0.0:
        yy = np.linspace(-1.0, 1.0, h, dtype=np.float32)[:, None]
        xx = np.linspace(-1.0, 1.0, w, dtype=np.float32)[None, :]
        rad2 = xx * xx + yy * yy
        v_mask = np.clip(1.0 - vignette * np.maximum(0.0, rad2 - 0.35) / 1.45, 0.38, 1.0)
        out *= v_mask[:, :, None]

    # 9. Optional subtle film/CRT grain
    if grain > 0.0:
        rng_np = np.random.default_rng(frame_seed * 131 + 17)
        noise = rng_np.normal(0.0, grain * 255.0, size=(h, w, 1)).astype(np.float32)
        out += noise

    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), mode="RGB")


def save_gif(
    frames: Sequence[Image.Image],
    out_path: str,
    durations_ms: int | Sequence[int] = 80,
    loop: int = 0,
    colors: int = 192,
) -> dict:
    """
    Quantize frames cleanly using a shared global palette (when fast/consistent)
    so monospace ASCII edges stay razor-sharp with zero muddy dithering.
    """
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    if isinstance(durations_ms, int):
        durs = [durations_ms] * len(frames)
    else:
        durs = list(durations_ms)

    # Quantize per-frame with zero dithering & MAXCOVERAGE/MEDIANCUT so small sharp
    # text colors never wash out across wildly different scenes (like flashes!)
    q_frames: list[Image.Image] = []
    for im in frames:
        q = im.convert("RGB").quantize(
            colors=colors,
            method=Image.Quantize.FASTOCTREE,
            dither=Image.Dither.NONE,
        )
        q_frames.append(q)

    q_frames[0].save(
        out_path,
        save_all=True,
        append_images=q_frames[1:],
        duration=durs,
        loop=loop,
        optimize=True,
        disposal=2,
    )
    size_kb = os.path.getsize(out_path) / 1024.0
    return {
        "path": out_path,
        "frames": len(frames),
        "width": frames[0].width,
        "height": frames[0].height,
        "duration_total_ms": sum(durs),
        "size_kb": round(size_kb, 1),
    }


def export_piece(
    root_dir: str,
    piece_id: str,
    title: str,
    category: str,
    description: str,
    frames: Sequence[Image.Image],
    ascii_keyframe: AsciiCanvas,
    durations_ms: int | Sequence[int] = 80,
    colors: int = 192,
    tags: Sequence[str] = (),
) -> dict:
    """Save GIF, plain ASCII .txt keyframe, and metadata JSON for one piece."""
    gif_path = os.path.join(root_dir, "gifs", f"{piece_id}.gif")
    txt_path = os.path.join(root_dir, "ascii", f"{piece_id}.txt")
    meta_path = os.path.join(root_dir, "meta", f"{piece_id}.json")
    os.makedirs(os.path.dirname(txt_path), exist_ok=True)
    os.makedirs(os.path.dirname(meta_path), exist_ok=True)

    info = save_gif(frames, gif_path, durations_ms=durations_ms, colors=colors)
    with open(txt_path, "w", encoding="utf-8") as f:
        f.write(ascii_keyframe.to_plain_text() + "\n")

    meta = {
        "id": piece_id,
        "title": title,
        "category": category,
        "description": description,
        "tags": list(tags),
        "cols": ascii_keyframe.cols,
        "rows": ascii_keyframe.rows,
        "gif": f"gifs/{piece_id}.gif",
        "ascii": f"ascii/{piece_id}.txt",
        **{k: v for k, v in info.items() if k != "path"},
    }
    with open(meta_path, "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=2)
    return meta
