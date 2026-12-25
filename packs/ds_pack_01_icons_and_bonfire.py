"""
Dark Souls ASCII Pack 1: Icons & Bonfires
-----------------------------------------
Four museum-grade animated ASCII GIFs rendered with engine.py:
  01_dark_souls_title  - DARK SOULS Title Screen (cathedral arch, embers, serif title)
  02_bonfire_lit       - BONFIRE LIT (coiled sword, ash mound, skulls, roaring fire, ribbon)
  03_you_died          - YOU DIED (collapsing fluted knight, fading ember, crimson banner)
  04_praise_the_sun    - Solaire of Astora (lore-accurate Y-pose, Undead Parish, colossal Sun)
"""
from __future__ import annotations

import math
import os
import random
import sys
from typing import Sequence

from PIL import Image, ImageDraw, ImageFont

ROOT = r"d:\New\dark_souls_ascii"
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

import engine as E

# ---------------------------------------------------------------------------
# Canvas / Render Constants
# ---------------------------------------------------------------------------
COLS, ROWS = 104, 38
FONT_SIZE = 15
ASP = E.cell_aspect(FONT_SIZE, True)
W_PX = COLS * 4
H_PX = int(round(ROWS * 4 * ASP))  # 416 x 285 square-pixel illustration buffer
CATEGORY = "Icons & Bonfires"
COLORS = 160

# Dark Souls Palette (warm ash, ember gold, lordran slate, sun radiance)
DS_PAL = {
    "void": (6, 5, 6),
    "charcoal": (14, 11, 10),
    "ash_dark": (42, 38, 36),
    "ash_mid": (88, 82, 76),
    "ash_light": (148, 138, 126),
    "bone": (222, 210, 186),
    "bone_shade": (128, 118, 102),
    "ivory": (255, 246, 222),
    "pale_gold": (244, 206, 128),
    "gold": (255, 198, 68),
    "amber": (255, 136, 30),
    "orange": (236, 82, 18),
    "ember_red": (196, 34, 18),
    "crimson": (218, 28, 34),
    "crimson_deep": (122, 10, 18),
    "crimson_shadow": (62, 6, 12),
    "bronze_dark": (66, 44, 24),
    "bronze_mid": (132, 88, 42),
    "iron_dark": (34, 36, 44),
    "iron_mid": (82, 88, 102),
    "iron_light": (162, 174, 192),
    "moon_dark": (10, 12, 20),
    "moon_mid": (28, 34, 48),
    "moon_mist": (58, 66, 84),
    "moon_rim": (192, 208, 232),
    "sol_white": (255, 250, 224),
    "sol_gold": (255, 214, 96),
    "sol_amber": (244, 152, 46),
    "sol_red": (220, 48, 28),
    "sol_orange": (244, 96, 28),
    "astora_white": (238, 232, 216),
    "astora_shade": (152, 146, 132),
    "astora_green": (58, 126, 68),
    "astora_green_hi": (128, 188, 92),
    "astora_green_dk": (28, 62, 34),
    "leather": (118, 72, 40),
    "leather_dk": (62, 36, 20),
    "stone_dk": (30, 28, 26),
    "stone_mid": (68, 64, 58),
    "stone_hi": (128, 118, 96),
}

# ---------------------------------------------------------------------------
# Hand-tuned Regal Roman Serif ASCII Fonts (9-row for Title, 7-row for Banner)
# ---------------------------------------------------------------------------
SERIF_9: dict[str, list[str]] = {
    "D": [
        "######..",
        ".##..##.",
        ".##...##",
        ".##...##",
        ".##...##",
        ".##...##",
        ".##...##",
        ".##..##.",
        "######..",
    ],
    "A": [
        "...##...",
        "..####..",
        "..#..#..",
        ".##..##.",
        ".#....#.",
        ".######.",
        "##....##",
        "##....##",
        "###..###",
    ],
    "R": [
        "######..",
        ".##..##.",
        ".##...##",
        ".##..##.",
        ".#####..",
        ".##.##..",
        ".##..##.",
        ".##..###",
        "###..###",
    ],
    "K": [
        "###..###",
        ".##..##.",
        ".##.##..",
        ".####...",
        ".####...",
        ".##.##..",
        ".##..##.",
        ".##..###",
        "###..###",
    ],
    "S": [
        ".######.",
        "##....##",
        "##....#.",
        ".###....",
        "..####..",
        "....###.",
        "#....##.",
        "##...##.",
        ".######.",
    ],
    "O": [
        "..####..",
        ".##..##.",
        "##....##",
        "##....##",
        "##....##",
        "##....##",
        "##....##",
        ".##..##.",
        "..####..",
    ],
    "U": [
        "###..###",
        ".##..##.",
        ".##..##.",
        ".##..##.",
        ".##..##.",
        ".##..##.",
        ".##..##.",
        ".##..##.",
        "..####..",
    ],
    "L": [
        "###.....",
        ".##.....",
        ".##.....",
        ".##.....",
        ".##.....",
        ".##.....",
        ".##...#.",
        ".##..##.",
        "#######.",
    ],
    " ": [
        ".....",
        ".....",
        ".....",
        ".....",
        ".....",
        ".....",
        ".....",
        ".....",
        ".....",
    ],
}

SERIF_7: dict[str, list[str]] = {
    "B": [
        "#####..",
        ".#..##.",
        ".#..##.",
        ".#####.",
        ".#...##",
        ".#...##",
        "######.",
    ],
    "O": [
        "..###..",
        ".##.##.",
        "##...##",
        "##...##",
        "##...##",
        ".##.##.",
        "..###..",
    ],
    "N": [
        "###..##",
        ".###..#",
        ".#.##.#",
        ".#..###",
        ".#...##",
        ".#...##",
        "###..##",
    ],
    "F": [
        "######.",
        ".#...#.",
        ".#.....",
        ".####..",
        ".#.....",
        ".#.....",
        "###....",
    ],
    "I": [
        "#####",
        "..#..",
        "..#..",
        "..#..",
        "..#..",
        "..#..",
        "#####",
    ],
    "R": [
        "#####..",
        ".#..##.",
        ".#..##.",
        ".#####.",
        ".#.##..",
        ".#..##.",
        "###.###",
    ],
    "E": [
        "######.",
        ".#...#.",
        ".#.....",
        ".####..",
        ".#.....",
        ".#...#.",
        "######.",
    ],
    "L": [
        "###...",
        ".#....",
        ".#....",
        ".#....",
        ".#...#",
        ".#..##",
        "######",
    ],
    "T": [
        "#######",
        "#..#..#",
        "...#...",
        "...#...",
        "...#...",
        "...#...",
        "..###..",
    ],
    " ": [
        "....",
        "....",
        "....",
        "....",
        "....",
        "....",
        "....",
    ],
}


# ---------------------------------------------------------------------------
# Shared Helpers
# ---------------------------------------------------------------------------
def ease_in_out(t: float) -> float:
    t = E.clamp01(t)
    return t * t * (3.0 - 2.0 * t)


def draw_serif_text(
    cv: E.AsciiCanvas,
    font: dict[str, list[str]],
    text: str,
    cx: int,
    y0: int,
    c_top: E.RGB,
    c_bot: E.RGB,
    shadow_col: E.RGB | None = None,
    glow: float = 0.55,
    spacing: int = 1,
    alpha: float = 1.0,
    shimmer_x: float | None = None,
    shimmer_w: float = 9.0,
    shimmer_col: E.RGB = (255, 255, 240),
    shimmer_strength: float = 0.85,
    fill_ch: str = "#",
    edge_ch: str = "=",
    shadow_ch: str = ".",
) -> tuple[int, int, int, int]:
    """Render crisp Trajan-inspired ASCII serif text with gradient, drop shadow & shimmer."""
    if alpha <= 0.01:
        return (cx, y0, cx, y0)
    glyphs = [font[ch] for ch in text.upper()]
    gh = len(glyphs[0])
    total_w = sum(len(g[0]) for g in glyphs) + spacing * (len(glyphs) - 1)
    start_x = cx - total_w // 2

    # Soft shadow pass
    if shadow_col is not None and alpha > 0.15:
        cur_x = start_x
        for g in glyphs:
            gw = len(g[0])
            for r, row in enumerate(g):
                for c, px in enumerate(row):
                    if px == "#":
                        sx, sy = cur_x + c + 1, y0 + r + 1
                        if cv.in_bounds(sx, sy):
                            bg_c = tuple(int(v) for v in cv.bg[sy, sx])
                            sc = E.lerp_rgb(bg_c, shadow_col, alpha * 0.85)
                            cv.set_cell(sx, sy, shadow_ch, sc, glow=glow * 0.25 * alpha)
            cur_x += gw + spacing

    # Main glyph pass
    cur_x = start_x
    for g in glyphs:
        gw = len(g[0])
        for r, row in enumerate(g):
            v = r / max(1, gh - 1)
            base_col = E.lerp_rgb(c_top, c_bot, v)
            for c, px in enumerate(row):
                if px != "#":
                    continue
                gx, gy = cur_x + c, y0 + r
                if not cv.in_bounds(gx, gy):
                    continue
                # Determine inner serif bevel vs thick stem
                has_up = r > 0 and g[r - 1][c] == "#"
                has_dn = r < gh - 1 and g[r + 1][c] == "#"
                has_lt = c > 0 and row[c - 1] == "#"
                has_rt = c < gw - 1 and row[c + 1] == "#"
                is_core = (has_up and has_dn) or (has_lt and has_rt)
                ch = fill_ch if is_core else edge_ch
                # Give horizontal thin serifs crisp '=' or '-' look
                if not has_up and not has_dn and (has_lt or has_rt):
                    ch = "="

                col = base_col
                gl = glow * alpha
                if shimmer_x is not None:
                    dx = abs(gx - shimmer_x)
                    if dx < shimmer_w:
                        sh = (1.0 - dx / shimmer_w) ** 2.0 * shimmer_strength
                        col = E.lerp_rgb(col, shimmer_col, sh)
                        gl += sh * 0.75 * alpha
                        if sh > 0.55:
                            ch = "#" if is_core else "*"

                bg_c = tuple(int(vv) for vv in cv.bg[gy, gx])
                final_col = E.lerp_rgb(bg_c, col, alpha)
                cv.set_cell(gx, gy, ch, final_col, glow=gl)
        cur_x += gw + spacing
    return (start_x, y0, start_x + total_w, y0 + gh)


def add_gothic_border(
    cv: E.AsciiCanvas,
    accent: E.RGB,
    dim: E.RGB,
    glow: float = 0.16,
    bottom_left: str | None = None,
    bottom_right: str | None = None,
    top_center: str | None = None,
    bottom_center: str | None = None,
    label_alpha: float = 0.85,
) -> None:
    """Minimal Lordran-style Gothic corner ornaments & hairline flourishes (no VHS HUD)."""
    w, h = cv.cols, cv.rows
    # Corner brackets with tiny diamond finials
    corners = [
        (1, 1, 1, 1),
        (w - 2, 1, -1, 1),
        (1, h - 2, 1, -1),
        (w - 2, h - 2, -1, -1),
    ]
    for cx, cy, sx, sy in corners:
        cv.set_cell(cx, cy, "+", accent, glow=glow * 1.4)
        for i in range(1, 7):
            ch = "=" if i < 3 else ("-" if i < 6 else ".")
            col = accent if i < 3 else dim
            cv.set_cell(cx + sx * i, cy, ch, col, glow=glow * (1.0 - i * 0.12))
        cv.set_cell(cx, cy + sy, "|", accent, glow=glow)
        cv.set_cell(cx, cy + sy * 2, ":", dim, glow=glow * 0.5)
        cv.set_cell(cx, cy + sy * 3, ".", dim, glow=0.0)
        cv.set_cell(cx + sx * 2, cy + sy, ".", dim, glow=0.0)

    # Subtle mid-edge hairline rules
    mid = w // 2
    if top_center:
        s = f" {top_center} "
        tx = mid - len(s) // 2
        cv.set_cell(tx - 2, 1, "-", dim, glow=glow * 0.4)
        cv.set_cell(tx - 1, 1, "+", accent, glow=glow * 0.7)
        cv.put_text(tx, 1, s, E.scale_rgb(accent, label_alpha), glow=glow * 0.8, transparent_space=False)
        cv.set_cell(tx + len(s), 1, "+", accent, glow=glow * 0.7)
        cv.set_cell(tx + len(s) + 1, 1, "-", dim, glow=glow * 0.4)
    else:
        cv.set_cell(mid - 3, 1, "-", dim, glow=glow * 0.3)
        cv.set_cell(mid - 2, 1, "-", dim, glow=glow * 0.4)
        cv.set_cell(mid - 1, 1, "<", dim, glow=glow * 0.6)
        cv.set_cell(mid, 1, "+", accent, glow=glow * 1.1)
        cv.set_cell(mid + 1, 1, ">", dim, glow=glow * 0.6)
        cv.set_cell(mid + 2, 1, "-", dim, glow=glow * 0.4)
        cv.set_cell(mid + 3, 1, "-", dim, glow=glow * 0.3)

    if bottom_center:
        s = f" {bottom_center} "
        bx = mid - len(s) // 2
        cv.set_cell(bx - 2, h - 2, "-", dim, glow=glow * 0.4)
        cv.set_cell(bx - 1, h - 2, "+", accent, glow=glow * 0.6)
        cv.put_text(bx, h - 2, s, E.scale_rgb(accent, label_alpha), glow=glow * 0.6, transparent_space=False)
        cv.set_cell(bx + len(s), h - 2, "+", accent, glow=glow * 0.6)
        cv.set_cell(bx + len(s) + 1, h - 2, "-", dim, glow=glow * 0.4)
    else:
        cv.set_cell(mid - 2, h - 2, "-", dim, glow=glow * 0.3)
        cv.set_cell(mid, h - 2, "+", accent, glow=glow * 0.9)
        cv.set_cell(mid + 2, h - 2, "-", dim, glow=glow * 0.3)

    if bottom_left:
        cv.put_text(10, h - 2, bottom_left, E.scale_rgb(dim, 1.15), glow=glow * 0.4)
    if bottom_right:
        cv.put_text(w - 10 - len(bottom_right), h - 2, bottom_right, E.scale_rgb(dim, 1.15), glow=glow * 0.4)


def composite_bg_layer(
    cv: E.AsciiCanvas,
    img: Image.Image,
    alpha_scale: float = 1.0,
    glow_thresh: float = 0.72,
    glow_scale: float = 0.22,
    sparse_ramp: str = "   ..:;",
    char_prob_lum: float = 0.28,
) -> None:
    """
    Composite a smooth atmospheric raster layer (god-rays, distant mist, soft stone)
    mostly into the cell background + ultra-subtle sparse ASCII texture glyphs.
    Keeps foreground heroes razor-sharp and drastically reduces noisy Sobel edges!
    """
    import numpy as np

    rgba = img.convert("RGBA").resize((cv.cols, cv.rows), Image.Resampling.BILINEAR)
    arr = np.asarray(rgba, dtype=np.float32) / 255.0
    rgb = arr[:, :, :3]
    alpha = arr[:, :, 3] * alpha_scale
    lum = 0.2126 * rgb[:, :, 0] + 0.7152 * rgb[:, :, 1] + 0.0722 * rgb[:, :, 2]

    rlen = len(sparse_ramp) - 1
    for y in range(cv.rows):
        for x in range(cv.cols):
            a = float(alpha[y, x])
            if a < 0.04:
                continue
            c = (
                int(min(255, rgb[y, x, 0] * 255.0)),
                int(min(255, rgb[y, x, 1] * 255.0)),
                int(min(255, rgb[y, x, 2] * 255.0)),
            )
            cv.blend_bg(x, y, c, a)
            lv = float(lum[y, x])
            if lv > glow_thresh:
                g = (lv - glow_thresh) / max(1e-4, 1.0 - glow_thresh) * glow_scale * a
                cv.add_glow(x, y, c, g)
            if rlen > 0 and lv > char_prob_lum and ((x * 7 + y * 13) % 3 == 0):
                idx = min(rlen, int(round((lv - char_prob_lum) / max(1e-4, 1.0 - char_prob_lum) * rlen)))
                ch = sparse_ramp[idx]
                if ch != " ":
                    fc = E.scale_rgb(c, 1.12)
                    cv.set_cell(x, y, ch, fc, glow=0.06 * a)


def draw_translucent_band(
    cv: E.AsciiCanvas,
    y_top: int,
    y_bot: int,
    alpha: float,
    band_col: E.RGB = (8, 5, 6),
    rule_col: E.RGB | None = None,
    rule_glow: float = 0.25,
    dim_fg: float = 0.82,
    core_alpha: float = 0.92,
) -> None:
    """Dark atmospheric horizontal ribbon with feathered top/bottom edges."""
    if alpha <= 0.01:
        return
    for y in range(y_top, y_bot + 1):
        if not (0 <= y < cv.rows):
            continue
        dist_edge = min(y - y_top, y_bot - y)
        if dist_edge == 0:
            row_a = alpha * 0.42
        elif dist_edge == 1:
            row_a = alpha * 0.78
        elif dist_edge == 2:
            row_a = alpha * min(0.96, core_alpha)
        else:
            row_a = alpha * core_alpha
        for x in range(cv.cols):
            cv.blend_bg(x, y, band_col, row_a)
            # Softly dim existing characters & glow underneath so banner pops cleanly
            if cv.chars[y, x] != 32:
                dim_factor = max(0.06, 1.0 - row_a * dim_fg)
                cv.fg[y, x] = (
                    int(cv.fg[y, x, 0] * dim_factor),
                    int(cv.fg[y, x, 1] * dim_factor),
                    int(cv.fg[y, x, 2] * dim_factor),
                )
            cv.glow[y, x] *= max(0.03, 1.0 - row_a * 0.92)
    if rule_col is not None and alpha > 0.2:
        rc = E.scale_rgb(rule_col, alpha * 0.78)
        for ry in (y_top + 1, y_bot - 1):
            if 0 <= ry < cv.rows:
                for x in range(10, cv.cols - 10):
                    edge_fade = min(1.0, (x - 10) / 14.0, (cv.cols - 11 - x) / 14.0)
                    if edge_fade > 0.25:
                        ch = "=" if edge_fade > 0.75 else ("-" if edge_fade > 0.45 else ".")
                        cv.set_cell(x, ry, ch, E.scale_rgb(rc, edge_fade), glow=rule_glow * alpha * edge_fade)


def add_rising_embers(
    cv: E.AsciiCanvas,
    t: float,
    seed: int,
    count: int,
    x_span: tuple[float, float],
    y_span: tuple[float, float],
    sway: float = 2.6,
    layer: str = "front",
) -> None:
    """Seamlessly looping rising embers with organic horizontal curl & heat gradient."""
    rng = random.Random(seed)
    y0, y1 = y_span
    h = max(1.0, y1 - y0)
    for i in range(count):
        bx = rng.uniform(*x_span)
        phase0 = rng.uniform(0.0, 1.0)
        cycles = rng.choice([1, 1, 2])
        freq = rng.choice([1, 2])
        sw_amp = sway * rng.uniform(0.45, 1.45)
        sw_ph = rng.uniform(0.0, math.tau)
        size_bias = rng.random()

        u = (phase0 + t * cycles) % 1.0
        y = y1 - u * h
        x = bx + math.sin(math.tau * (u * freq) + sw_ph) * sw_amp

        fade = math.sin(u * math.pi) ** 0.55
        if fade < 0.08:
            continue
        # Color cools from white-gold -> amber -> deep ember crimson -> ash
        if u < 0.28:
            col = E.lerp_rgb((255, 244, 180), DS_PAL["amber"], u / 0.28)
        elif u < 0.72:
            col = E.lerp_rgb(DS_PAL["amber"], DS_PAL["ember_red"], (u - 0.28) / 0.44)
        else:
            col = E.lerp_rgb(DS_PAL["ember_red"], (88, 36, 22), (u - 0.72) / 0.28)
        col = E.scale_rgb(col, 0.45 + 0.55 * fade)

        if layer == "back":
            ch = "." if size_bias < 0.6 else ("'" if u > 0.5 else ":")
            gl = 0.22 * fade
        else:
            ch = "*" if (size_bias > 0.78 and u < 0.55) else ("," if math.cos(u * 12) > 0 else "'")
            if size_bias > 0.90 and u < 0.40:
                ch = "+"
            gl = 0.62 * fade
        cv.set_cell(int(round(x)), int(round(y)), ch, col, glow=gl)


# ---------------------------------------------------------------------------
# PIECE 1: DARK SOULS — Title Screen
# ---------------------------------------------------------------------------
def _draw_cathedral_arch(fire_pulse: float) -> Image.Image:
    """Paint a subtle regal Gothic pointed cathedral arch & rose-window silhouette."""
    img = Image.new("RGBA", (W_PX, H_PX), (0, 0, 0, 0))
    dr = ImageDraw.Draw(img)

    cx = W_PX // 2
    rim_warm = (
        int(115 + 32 * fire_pulse),
        int(74 + 20 * fire_pulse),
        int(42 + 10 * fire_pulse),
        230,
    )
    stone_dk = (32, 26, 24, 240)
    stone_mid = (56, 44, 36, 235)

    # Outer ribbed pointed arch vault
    def pointed_arch_pts(half_w: float, spring_y: float, peak_y: float, n: int = 36):
        pts = []
        for i in range(n + 1):
            u = i / n
            y = spring_y - (spring_y - peak_y) * math.sin(u * math.pi * 0.5)
            x = cx - half_w * ((1.0 - u) ** 0.78)
            pts.append((x, y))
        for i in range(n, -1, -1):
            u = i / n
            y = spring_y - (spring_y - peak_y) * math.sin(u * math.pi * 0.5)
            x = cx + half_w * ((1.0 - u) ** 0.78)
            pts.append((x, y))
        return pts

    # Recessed outer stone spandrels framing left/right arch
    outer_pts = pointed_arch_pts(158, 128, 18)
    inner_pts = pointed_arch_pts(136, 132, 34)
    inner2_pts = pointed_arch_pts(118, 136, 48)

    # Left & right clustered Gothic columns
    for side in (-1, 1):
        px = cx + side * 144
        dr.rectangle([px - 14, 126, px + 14, 264], fill=stone_dk)
        dr.rectangle([px - 6, 126, px + 6, 264], fill=stone_mid)
        # Inner column facing firelight
        rx = px - side * 13
        dr.line([(rx, 128), (rx, 264)], fill=rim_warm, width=3)
        # Outer thin shaft
        dr.line([(px + side * 12, 130), (px + side * 12, 262)], fill=(70, 54, 42, 175), width=2)
        # Capital & plinth
        dr.polygon(
            [(px - 20, 122), (px + 20, 122), (px + 15, 134), (px - 15, 134)],
            fill=stone_mid,
        )
        dr.line([(px - 20, 122), (px + 20, 122)], fill=rim_warm, width=2)
        dr.rectangle([px - 20, 254, px + 20, 266], fill=stone_mid)
        dr.line([(px - 20, 254), (px + 20, 254)], fill=rim_warm, width=2)

        # Flanking narrow distant lancet arches
        lx = cx + side * 184
        dr.line([(lx - 14, 160), (lx - 14, 260)], fill=(48, 36, 30, 150), width=2)
        dr.line([(lx + 14, 160), (lx + 14, 260)], fill=(48, 36, 30, 150), width=2)
        dr.arc([lx - 14, 134, lx + 14, 186], start=180, end=360, fill=(68, 48, 36, 165), width=2)

    # Vault ribs
    dr.line(outer_pts, fill=stone_mid, width=8)
    dr.line(outer_pts, fill=(84, 62, 44, 180), width=2)
    dr.line(inner_pts, fill=stone_dk, width=7)
    dr.line(inner_pts, fill=rim_warm, width=3)
    dr.line(inner2_pts, fill=(86, 56, 34, 155), width=2)

    # Subtle Gothic rose-window wheel high inside the pointed arch (above DARK SOULS)
    ry = 56
    rr = 23
    dr.ellipse([cx - rr, ry - rr, cx + rr, ry + rr], outline=(146 + int(28 * fire_pulse), 96 + int(18 * fire_pulse), 52, 235), width=3)
    dr.ellipse([cx - rr + 6, ry - rr + 6, cx + rr - 6, ry + rr - 6], outline=(112, 74, 44, 195), width=2)
    for k in range(8):
        ang = k * math.pi / 4.0
        x1, y1 = cx + math.cos(ang) * 7, ry + math.sin(ang) * 7
        x2, y2 = cx + math.cos(ang) * (rr - 2), ry + math.sin(ang) * (rr - 2)
        dr.line([(x1, y1), (x2, y2)], fill=(116, 74, 42, 190), width=2)
    dr.ellipse([cx - 7, ry - 7, cx + 7, ry + 7], outline=(198, 134, 62, 230), width=2)

    # Vertical delicate pointed spire/finial above peak
    dr.line([(cx, 4), (cx, 32)], fill=rim_warm, width=2)
    dr.line([(cx - 8, 12), (cx + 8, 12)], fill=rim_warm, width=2)

    # Subtle floor horizon line with dim reflected fire glow
    dr.rectangle([28, 263, W_PX - 28, 268], fill=(38, 28, 22, 185))
    dr.line([(68, 263), (W_PX - 68, 263)], fill=rim_warm, width=2)

    # Distant dark eclipse / Lordran sigil faint ring just behind the center arch
    for drad, da in [(84, 52), (76, 36)]:
        dr.ellipse([cx - drad, 122 - drad, cx + drad, 122 + drad], outline=(130, 68, 26, da), width=2)

    return img


def build_01_dark_souls_title() -> tuple[list[Image.Image], list[int], E.AsciiCanvas]:
    n_frames = 30
    durs = [100] * n_frames  # 3.0s seamless loop
    frames: list[Image.Image] = []
    keyframe: E.AsciiCanvas | None = None

    for i in range(n_frames):
        t = i / n_frames
        fire_pulse = 0.5 + 0.5 * math.sin(math.tau * t)
        fire_flick = 0.5 + 0.5 * math.sin(math.tau * t * 3.0 + 0.7)

        cv = E.AsciiCanvas(COLS, ROWS, bg=DS_PAL["void"], aspect=ASP)
        cv.fill_gradient_v((6, 5, 6), (20, 11, 8))

        # Molten amber ember hearth halo rising softly behind the title
        cv.add_glow_radial(52, 18.5, 40.0, DS_PAL["ember_red"], strength=0.34 + 0.10 * fire_pulse, tint_bg=0.22, falloff=1.8)
        cv.add_glow_radial(52, 16.5, 28.0, DS_PAL["orange"], strength=0.36 + 0.12 * fire_flick, tint_bg=0.24, falloff=2.1)
        cv.add_glow_radial(52, 15.8, 17.0, DS_PAL["amber"], strength=0.28 + 0.10 * fire_pulse, tint_bg=0.18, falloff=2.4)
        cv.add_glow_radial(52, 9.5, 11.0, DS_PAL["amber"], strength=0.22 + 0.08 * fire_pulse, tint_bg=0.14, falloff=2.0)
        # Warm hearth reflection along lower floor
        cv.add_glow_radial(52, 35.0, 26.0, DS_PAL["orange"], strength=0.18 + 0.06 * fire_pulse, tint_bg=0.16, falloff=2.2)

        # Cathedral arch raster layer (softened so title stays razor-dominant)
        arch_img = _draw_cathedral_arch(0.55 * fire_pulse + 0.45 * fire_flick)
        cv.composite_raster_ascii(
            arch_img,
            ramp=" .:-=+*",
            edge_chars=True,
            edge_thresh=0.25,
            alpha_thresh=0.14,
            lum_floor=0.05,
            glow_thresh=0.40,
            glow_scale=0.30,
            bg_mix=0.20,
        )

        # Back-layer subtle drifting embers behind the letters
        add_rising_embers(cv, t, seed=101, count=42, x_span=(12, 92), y_span=(2, 35), sway=3.2, layer="back")

        # Gentle dark translucent cushion directly behind letters so ivory serif pops sharply
        for ry in range(11, 21):
            w_a = 0.46 if 12 <= ry <= 19 else 0.24
            for rx in range(9, 95):
                dist_x = abs(rx - 52) / 43.0
                cv.blend_bg(rx, ry, (10, 6, 5), w_a * max(0.0, 1.0 - dist_x * dist_x * 0.65))

        # Huge regal custom serif "DARK SOULS" with molten amber glow & slow sweeping shimmer
        shimmer_x = -8.0 + t * 122.0  # sweeps smoothly off-left -> off-right
        draw_serif_text(
            cv,
            SERIF_9,
            "DARK SOULS",
            cx=COLS // 2,
            y0=11,
            c_top=DS_PAL["ivory"],
            c_bot=(196, 132, 58),
            shadow_col=(92, 22, 10),
            glow=0.66 + 0.14 * fire_pulse,
            spacing=1,
            alpha=1.0,
            shimmer_x=shimmer_x,
            shimmer_w=10.5,
            shimmer_col=(255, 255, 248),
            shimmer_strength=0.92,
            fill_ch="#",
            edge_ch="=",
            shadow_ch=":",
        )

        # Ornate sword/filigree divider rule right below DARK SOULS
        ry = 22
        for x in range(18, 86):
            dx = abs(x - 52)
            col = E.lerp_rgb(DS_PAL["pale_gold"], DS_PAL["bronze_dark"], dx / 35.0)
            gl = max(0.05, 0.42 * (1.0 - dx / 35.0))
            if dx == 0:
                cv.set_cell(x, ry, "+", DS_PAL["ivory"], glow=0.85)
            elif dx in (1, 2):
                cv.set_cell(x, ry, "=", DS_PAL["pale_gold"], glow=0.55)
            elif dx == 3:
                cv.set_cell(x, ry, ">" if x > 52 else "<", DS_PAL["amber"], glow=0.5)
            elif dx < 24:
                cv.set_cell(x, ry, "-", col, glow=gl)
            else:
                cv.set_cell(x, ry, "." if dx % 2 == 0 else "-", col, glow=gl * 0.5)

        # Subtle blinking [ PRESS ANY BUTTON ] prompt (smooth breathing blink, never harsh)
        blink = 0.25 + 0.75 * (0.5 + 0.5 * math.cos(math.tau * t))
        prompt_col = E.lerp_rgb((58, 42, 28), DS_PAL["ivory"], blink)
        cv.put_text_center(27, "[ PRESS ANY BUTTON ]", prompt_col, glow=0.38 * blink)

        # Subtle ambient tag
        cv.put_text_center(31, "LORDRAN  //  AGE OF FIRE", E.scale_rgb(DS_PAL["pale_gold"], 0.78), glow=0.18)

        # Front glowing embers curling past the arch and lettering
        add_rising_embers(cv, t, seed=202, count=26, x_span=(16, 88), y_span=(1, 36), sway=2.8, layer="front")

        # Minimal Gothic corner ornaments
        add_gothic_border(
            cv,
            accent=E.scale_rgb(DS_PAL["pale_gold"], 0.72),
            dim=DS_PAL["bronze_dark"],
            glow=0.18,
            bottom_left="EST. 2011",
            bottom_right="PREPARE TO DIE",
        )

        # Peak shimmer keyframe for .txt
        if i == 13:
            keyframe = cv.copy()

        im = E.render_canvas(
            cv,
            font_size=FONT_SIZE,
            scanlines=0.07,
            bloom_strength=0.72,
            bloom_radius=9.5,
            chromatic=0,
            vignette=0.40,
            grain=0.0,
            frame_seed=i,
        )
        frames.append(im)

    assert keyframe is not None
    return frames, durs, keyframe


# ---------------------------------------------------------------------------
# PIECE 2: BONFIRE LIT
# ---------------------------------------------------------------------------
def _draw_bonfire_layers(fire_pwr: float) -> tuple[Image.Image, Image.Image]:
    """
    Split bonfire scene into two clean layers:
      1. soft_bg: cavern arch, stone floor, ash mound & pale skulls (smooth shading, minimal Sobel noise)
      2. sword:   twisted coiled iron sword plunged diagonally right into the ash mound (crisp edges!)
    """
    bg_img = Image.new("RGBA", (W_PX, H_PX), (0, 0, 0, 0))
    dr = ImageDraw.Draw(bg_img)
    cx = W_PX // 2

    fl = 0.80 + 0.30 * fire_pwr
    warm_hi = (min(255, int(242 * fl)), min(255, int(174 * fl)), min(255, int(88 * fl)), 255)
    warm_mid = (min(255, int(162 * fl)), min(255, int(92 * fl)), min(255, int(44 * fl)), 255)
    warm_dk = (min(255, int(88 * fl)), min(255, int(52 * fl)), min(255, int(34 * fl)), 255)

    # 1. Rough dark stone cavern arch framing left, top, right
    left_wall = [
        (0, 0), (140, 0), (118, 26), (86, 54), (62, 92), (50, 138),
        (44, 182), (40, 224), (0, 232),
    ]
    right_wall = [
        (W_PX, 0), (276, 0), (298, 26), (330, 54), (354, 92), (366, 138),
        (372, 182), (376, 224), (W_PX, 232),
    ]
    top_arch = [
        (110, 0), (306, 0), (288, 20), (242, 32), (208, 26), (172, 34), (126, 20),
    ]
    dr.polygon(left_wall, fill=(24, 20, 22, 245))
    dr.polygon(right_wall, fill=(24, 20, 22, 245))
    dr.polygon(top_arch, fill=(22, 18, 20, 240))

    l_edge = [(140, 0), (118, 26), (86, 54), (62, 92), (50, 138), (44, 182), (40, 224)]
    r_edge = [(276, 0), (298, 26), (330, 54), (354, 92), (366, 138), (372, 182), (376, 224)]
    dr.line(l_edge, fill=warm_mid, width=7)
    dr.line(l_edge, fill=warm_hi, width=2)
    dr.line(r_edge, fill=warm_mid, width=7)
    dr.line(r_edge, fill=warm_hi, width=2)

    rng = random.Random(77)
    for side in (-1, 1):
        for y in range(28, 215, 26):
            x_base = 8 if side < 0 else 376
            for bx in range(0, 36, 18):
                x0 = x_base + bx + rng.randint(-2, 2)
                dr.rectangle([x0, y, x0 + 16, y + 19], outline=(48, 38, 34, 150), width=1)
        for k in range(2):
            sx = cx + side * (66 + k * 34)
            sy = 16 + k * 14
            dr.polygon([(sx - 9, sy - 10), (sx + 9, sy - 10), (sx, sy + 18 - k * 3)], fill=(36, 28, 26, 235))
            dr.line([(sx, sy + 18 - k * 3), (sx - side * 8, sy - 8)], fill=warm_dk, width=2)

    # 2. Stone cavern floor illuminated radially by the bonfire
    dr.rectangle([0, 222, W_PX, H_PX], fill=(22, 18, 20, 255))
    for rx, ry, col in [
        (188, 36, (44, 30, 24, 245)),
        (144, 30, (84, 50, 28, 245)),
        (104, 22, (144, 78, 32, 245)),
        (72, 16, (198, 112, 38, 240)),
    ]:
        dr.ellipse([cx - rx, 244 - ry, cx + rx, 244 + ry], fill=col)
    for fy in (234, 252, 268):
        dr.line([(16, fy), (W_PX - 16, fy)], fill=(14, 12, 14, 190), width=2)
    for fx in range(34, W_PX - 30, 48):
        dr.line([(fx, 222), (fx + (fx - cx) // 8, H_PX)], fill=(14, 12, 14, 150), width=2)

    # 3. Ash Mound (broad layered heap with lit amber crest)
    dr.polygon(
        [
            (108, 252), (132, 226), (166, 202), (208, 192),
            (250, 202), (284, 226), (308, 252), (272, 262), (144, 262),
        ],
        fill=(46, 42, 42, 255),
    )
    dr.polygon(
        [
            (126, 246), (154, 214), (190, 198), (208, 194),
            (228, 198), (262, 216), (290, 246), (246, 256), (170, 256),
        ],
        fill=(84, 74, 66, 255),
    )
    dr.ellipse([160, 192, 256, 224], fill=(min(255, int(196 * fl)), min(255, int(98 * fl)), 32, 255))
    dr.ellipse([178, 195, 238, 218], fill=(min(255, int(248 * fl)), min(255, int(162 * fl)), 66, 255))

    # 4. Crisp unmistakable pale Skulls & Bones nestled inside the ash mound
    bones = [
        ((122, 246), (166, 232)),
        ((250, 232), (294, 248)),
        ((158, 256), (204, 253)),
        ((212, 253), (260, 257)),
    ]
    for (x0, y0), (x1, y1) in bones:
        dr.line([(x0, y0), (x1, y1)], fill=(198, 184, 158, 255), width=7)
        dr.line([(x0, y0 - 2), (x1, y1 - 2)], fill=warm_hi, width=2)
        for bx, by in ((x0, y0), (x1, y1)):
            dr.ellipse([bx - 5, by - 5, bx + 5, by + 5], fill=(224, 212, 186, 255))

    def draw_skull(sx: int, sy: int, rad: int, lit_side: int):
        # Dark ash shadow rim so skull silhouette pops instantly
        dr.ellipse([sx - rad - 2, sy - rad - 2, sx + rad + 2, sy + int(rad * 0.92) + 2], fill=(26, 18, 16, 255))
        dr.ellipse([sx - rad, sy - rad, sx + rad, sy + int(rad * 0.88)], fill=(214, 200, 174, 255))
        dr.rectangle([sx - int(rad * 0.54), sy + int(rad * 0.34), sx + int(rad * 0.54), sy + int(rad * 0.96)], fill=(188, 174, 148, 255))
        dr.arc([sx - rad + 1, sy - rad + 1, sx + rad - 1, sy + int(rad * 0.84)], start=190 if lit_side < 0 else -45, end=330 if lit_side < 0 else 85, fill=warm_hi, width=3)
        # Bold dark eye sockets (kept large so ASCII cells show them sharply!)
        er = max(4, int(rad * 0.32))
        dr.ellipse([sx - int(rad * 0.62), sy - int(rad * 0.20), sx - int(rad * 0.62) + er * 2, sy - int(rad * 0.20) + er * 2], fill=(16, 10, 10, 255))
        dr.ellipse([sx + int(rad * 0.06), sy - int(rad * 0.20), sx + int(rad * 0.06) + er * 2, sy - int(rad * 0.20) + er * 2], fill=(16, 10, 10, 255))
        dr.polygon([(sx - 3, sy + int(rad * 0.44)), (sx + 3, sy + int(rad * 0.44)), (sx, sy + int(rad * 0.20))], fill=(18, 12, 10, 255))

    draw_skull(158, 236, 15, +1)
    draw_skull(258, 236, 15, -1)

    # 5. Separate crisp layer for the iconic Twisted Coiled Iron Sword!
    sw_img = Image.new("RGBA", (W_PX, H_PX), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sw_img)
    bx0, by0 = 196.0, 212.0
    bx1, by1 = 238.0, 96.0   # crossguard center
    px1, py1 = 256.0, 44.0   # pommel center
    dx, dy = bx1 - bx0, by1 - by0
    blen = math.hypot(dx, dy)
    nx, ny = -dy / blen, dx / blen

    n_seg = 48
    pts_l, pts_r, coil_l, coil_r = [], [], [], []
    for k in range(n_seg + 1):
        u = k / n_seg
        cx_s = bx0 + dx * u
        cy_s = by0 + dy * u
        curve = math.sin(u * math.pi * 1.35) * 3.6
        half_w = 5.4 + 3.6 * u
        twist = math.sin(u * math.pi * 5.0) * (half_w * 0.85)
        pts_l.append((cx_s + nx * (curve + half_w), cy_s + ny * (curve + half_w)))
        pts_r.append((cx_s + nx * (curve - half_w), cy_s + ny * (curve - half_w)))
        coil_l.append((cx_s + nx * (curve + twist), cy_s + ny * (curve + twist)))
        coil_r.append((cx_s + nx * (curve - twist * 0.72), cy_s + ny * (curve - twist * 0.72)))

    sd.polygon(pts_l + pts_r[::-1], fill=(46, 46, 54, 255))
    sd.line(coil_l, fill=warm_hi, width=4)
    sd.line(coil_r, fill=(92, 86, 92, 255), width=2)
    sd.line(pts_l, fill=warm_hi, width=3)
    sd.line(pts_r, fill=(148, 108, 66, 240), width=2)

    gx, gy = bx1, by1
    guard_l = [(gx - 32, gy - 2), (gx - 12, gy - 10), (gx + 2, gy - 5), (gx - 18, gy + 7)]
    guard_r = [(gx + 2, gy - 5), (gx + 20, gy - 14), (gx + 36, gy + 1), (gx + 16, gy + 9)]
    sd.polygon(guard_l, fill=(56, 56, 64, 255))
    sd.polygon(guard_r, fill=(48, 48, 56, 255))
    sd.line([(gx - 32, gy - 2), (gx - 18, gy + 7), (gx + 16, gy + 9), (gx + 36, gy + 1)], fill=warm_hi, width=3)
    sd.line([(gx - 32, gy - 2), (gx - 12, gy - 10), (gx + 20, gy - 14), (gx + 36, gy + 1)], fill=(196, 156, 110, 245), width=2)

    sd.line([(gx, gy - 4), (px1, py1 + 9)], fill=(62, 54, 54, 255), width=9)
    sd.line([(gx - 3, gy - 4), (px1 - 3, py1 + 9)], fill=warm_hi, width=2)
    for k in range(1, 6):
        u = k / 6.0
        wx = gx + (px1 - gx) * u
        wy = (gy - 4) + (py1 + 9 - (gy - 4)) * u
        sd.line([(wx - 6, wy - 2), (wx + 6, wy + 2)], fill=(172, 124, 72, 235), width=2)
    sd.ellipse([px1 - 10, py1 - 10, px1 + 10, py1 + 10], outline=warm_hi, width=4)
    sd.ellipse([px1 - 5, py1 - 5, px1 + 5, py1 + 5], fill=(16, 14, 16, 255))

    return bg_img, sw_img


def _draw_ascii_flames(cv: E.AsciiCanvas, t: float, base_x: float = 51.5, base_y: float = 26.8) -> None:
    """Lush multi-layered roaring organic ASCII bonfire flames dancing around the coiled sword."""
    pulse = 0.88 + 0.16 * math.sin(math.tau * t * 3.0) + 0.08 * math.cos(math.tau * t * 5.0)
    cv.add_glow_radial(base_x, base_y - 4.0, 22.0 * pulse, DS_PAL["ember_red"], strength=0.45, tint_bg=0.22, falloff=1.9)
    cv.add_glow_radial(base_x, base_y - 3.0, 14.5 * pulse, DS_PAL["amber"], strength=0.58, tint_bg=0.26, falloff=2.1)
    cv.add_glow_radial(base_x, base_y - 1.5, 8.5 * pulse, DS_PAL["gold"], strength=0.68, tint_bg=0.25, falloff=2.3)

    height = 14.8 * pulse
    for dy in range(-17, 2):
        y = int(round(base_y + dy))
        if not (0 <= y < cv.rows):
            continue
        v = (-dy) / height
        if v < -0.1 or v > 1.25:
            continue
        sway = (
            math.sin(math.tau * (t * 2.0 - v * 0.65)) * 2.0 * (0.3 + v)
            + math.sin(math.tau * (t * 3.0 - v * 1.15) + 1.2) * 1.1 * v
        )
        cx_row = base_x + sway
        half_w = 9.8 * ((1.0 - min(0.95, max(0.0, v))) ** 0.72) + 1.0 * math.sin(math.tau * (t * 4.0 - v * 1.8))
        if half_w < 0.35:
            continue
        for dx in range(-13, 14):
            x = int(round(cx_row + dx))
            if not (0 <= x < cv.cols):
                continue
            nd = abs(dx) / max(0.5, half_w)
            wisp = 0.24 * math.sin(math.tau * (t * 3.0 - v * 1.4 + dx * 0.22))
            wisp += 0.16 * math.cos(math.tau * (t * 5.0 + v * 2.1 - dx * 0.35))
            heat = (1.0 - nd * 0.92) * (1.05 - v * 0.80) + wisp
            if heat < 0.14:
                continue

            # Carve clean narrow glimpse of diagonal coiled sword blade through mid/upper flame!
            sword_cx = 49.2 + (26.8 - y) * 0.72
            if 12 <= y <= 23 and abs(x - sword_cx) < 1.25 and heat < 0.82:
                continue

            if heat > 0.78:
                col = E.lerp_rgb((255, 240, 152), (255, 252, 232), min(1.0, (heat - 0.78) / 0.28))
                ch = "@" if heat > 0.92 else ("#" if (x + y) % 2 == 0 else "W")
                gl = 0.92
            elif heat > 0.55:
                col = E.lerp_rgb(DS_PAL["gold"], (255, 240, 152), (heat - 0.55) / 0.23)
                ch = "W" if heat > 0.66 else ("*" if (x + y) % 2 == 0 else "S")
                gl = 0.72
            elif heat > 0.34:
                col = E.lerp_rgb(DS_PAL["orange"], DS_PAL["gold"], (heat - 0.34) / 0.21)
                ch = "s" if dx < 0 else (")" if math.sin(y + t * 12) > 0 else "(")
                if heat > 0.45:
                    ch = "^" if v > 0.55 else "*"
                gl = 0.50
            else:
                col = E.lerp_rgb(DS_PAL["ember_red"], DS_PAL["orange"], (heat - 0.14) / 0.20)
                ch = "^" if (v > 0.65 and heat > 0.22) else (":" if (x + y) % 2 == 0 else ".")
                gl = 0.28

            cv.set_cell(x, y, ch, col, glow=gl)
            cv.blend_bg(x, y, col, min(0.42, heat * 0.40))


def build_02_bonfire_lit() -> tuple[list[Image.Image], list[int], E.AsciiCanvas]:
    n_frames = 32
    durs = [94] * n_frames  # ~3.01s seamless loop
    frames: list[Image.Image] = []
    keyframe: E.AsciiCanvas | None = None

    for i in range(n_frames):
        t = i / n_frames
        fire_pwr = 0.5 + 0.35 * math.sin(math.tau * t * 3.0) + 0.15 * math.cos(math.tau * t * 5.0)

        cv = E.AsciiCanvas(COLS, ROWS, bg=(6, 6, 10), aspect=ASP)
        cv.fill_gradient_v((8, 9, 16), (20, 14, 14))
        cv.add_glow_radial(52, 22, 34.0, (148, 66, 22), strength=0.28 + 0.08 * fire_pwr, tint_bg=0.22, falloff=1.9)

        bg_img, sw_img = _draw_bonfire_layers(fire_pwr)
        # Soft atmospheric cavern/floor/ash/skulls (no Sobel wireframe clutter!)
        cv.composite_raster_ascii(
            bg_img,
            ramp=" .:-=+*#%@",
            edge_chars=False,
            alpha_thresh=0.14,
            lum_floor=0.04,
            glow_thresh=0.58,
            glow_scale=0.45,
            bg_mix=0.38,
        )
        # Crisp coiled iron sword layer
        cv.composite_raster_ascii(
            sw_img,
            ramp=" .:-=+*#%@",
            edge_chars=True,
            edge_thresh=0.26,
            alpha_thresh=0.16,
            lum_floor=0.03,
            glow_thresh=0.52,
            glow_scale=0.60,
            bg_mix=0.42,
        )

        # Roaring multi-layered ASCII flames
        _draw_ascii_flames(cv, t, base_x=51.5, base_y=26.8)

        # Re-stamp faint dark-rimmed skull eyes cleanly so skulls ALWAYS read sharply!
        for sx_c, sy_c in ((39, 31), (64, 31)):
            cv.set_cell(sx_c - 1, sy_c, "o", (18, 10, 8), bg=(18, 10, 8), glow=0.0)
            cv.set_cell(sx_c + 1, sy_c, "o", (18, 10, 8), bg=(18, 10, 8), glow=0.0)

        # Curling rising sparks & embers from bonfire crest
        add_rising_embers(cv, t, seed=303, count=34, x_span=(34, 70), y_span=(2, 26), sway=3.8, layer="front")
        add_rising_embers(cv, t, seed=304, count=18, x_span=(18, 86), y_span=(3, 29), sway=2.8, layer="back")

        # Mid-loop dramatic BONFIRE LIT translucent horizontal ribbon! (shifted slightly up so lower fire & skulls shine!)
        if 0.22 <= t < 0.36:
            ba = ease_in_out((t - 0.22) / 0.14)
        elif 0.36 <= t < 0.68:
            ba = 1.0
        elif 0.68 <= t < 0.84:
            ba = 1.0 - ease_in_out((t - 0.68) / 0.16)
        else:
            ba = 0.0

        if ba > 0.02:
            draw_translucent_band(
                cv,
                y_top=12,
                y_bot=22,
                alpha=ba * 0.96,
                band_col=(8, 5, 4),
                rule_col=DS_PAL["amber"],
                rule_glow=0.38,
                dim_fg=0.88,
                core_alpha=0.95,
            )
            shimmer_x = 12.0 + ((t - 0.22) / 0.62) * 80.0
            cv.add_glow_segment(18, 17, 86, 17, 5.8, DS_PAL["amber"], strength=0.30 * ba, tint_bg=0.14 * ba)
            draw_serif_text(
                cv,
                SERIF_7,
                "BONFIRE LIT",
                cx=COLS // 2,
                y0=14,
                c_top=(255, 240, 152),
                c_bot=(232, 128, 28),
                shadow_col=(72, 24, 6),
                glow=0.72,
                spacing=1,
                alpha=ba,
                shimmer_x=shimmer_x,
                shimmer_w=9.0,
                shimmer_col=(255, 255, 238),
                shimmer_strength=0.75,
                fill_ch="#",
                edge_ch="=",
                shadow_ch=":",
            )

        add_gothic_border(
            cv,
            accent=E.scale_rgb(DS_PAL["amber"], 0.78),
            dim=DS_PAL["bronze_dark"],
            glow=0.16,
            bottom_center="FIRELINK SHRINE",
        )

        if i == 17:
            keyframe = cv.copy()

        im = E.render_canvas(
            cv,
            font_size=FONT_SIZE,
            scanlines=0.07,
            bloom_strength=0.72,
            bloom_radius=8.5,
            chromatic=0,
            vignette=0.38,
            grain=0.0,
            frame_seed=i,
        )
        frames.append(im)

    assert keyframe is not None
    return frames, durs, keyframe


# ---------------------------------------------------------------------------
# PIECE 3: YOU DIED
# ---------------------------------------------------------------------------
def _draw_kneeling_knight_layers(collapse: float, sway: float, ember_life: float) -> tuple[Image.Image, Image.Image]:
    """
    Split into smooth atmospheric background (moon, distant ruins, ground, ember)
    and solid volumetric fluted knight silhouette with sword slipping forward!
    """
    bg_img = Image.new("RGBA", (W_PX, H_PX), (0, 0, 0, 0))
    bd = ImageDraw.Draw(bg_img)

    # Soft pale crescent moon break in upper-left mist
    bd.ellipse([48, 16, 102, 70], fill=(166, 182, 212, 160))
    bd.ellipse([62, 12, 118, 68], fill=(10, 12, 20, 235))

    # Distant ruined Gothic arches fading quietly into slate fog
    for px, top_y, pw in [(44, 76, 26), (112, 108, 22), (324, 88, 26), (382, 60, 30)]:
        bd.polygon(
            [(px - pw // 2, 240), (px - pw // 2, top_y + 12), (px, top_y), (px + pw // 2, top_y + 18), (px + pw // 2, 240)],
            fill=(28, 34, 48, 195),
        )
    bd.line([(322, 94), (380, 74)], fill=(44, 52, 68, 160), width=6)

    # Cold desolate ash/stone ground
    bd.rectangle([0, 232, W_PX, H_PX], fill=(24, 28, 38, 255))
    bd.ellipse([36, 234, 290, 272], fill=(42, 48, 66, 155))
    bd.line([(0, 232), (W_PX, 232)], fill=(76, 86, 110, 200), width=2)

    # Fading ember coal pile on ground right of knight
    ex, ey = 296, 242
    em_r = int(14 + 18 * ember_life)
    if ember_life > 0.04:
        bd.ellipse([ex - em_r - 14, ey - 12, ex + em_r + 14, ey + 14], fill=(int(116 * ember_life), int(32 * ember_life), 16, 175))
        bd.ellipse([ex - em_r, ey - 8, ex + em_r, ey + 10], fill=(int(210 * ember_life), int(68 * ember_life), 22, 230))
    bd.polygon([(ex - 20, ey + 8), (ex - 9, ey - 5), (ex + 9, ey - 4), (ex + 22, ey + 8)], fill=(48, 38, 40, 245))
    if ember_life > 0.08:
        bd.ellipse([ex - 6, ey - 4, ex + 6, ey + 4], fill=(int(255 * ember_life), int(162 * ember_life), int(58 * ember_life), 255))

    # --- SOLID VOLUMETRIC FLUTED KNIGHT ---
    kn_img = Image.new("RGBA", (W_PX, H_PX), (0, 0, 0, 0))
    dr = ImageDraw.Draw(kn_img)
    c = E.clamp01(collapse)
    hip_x, hip_y = 156 - c * 4, 198 + c * 14
    tor_x, tor_y = 176 + c * 12, 144 + c * 22
    hd_x, hd_y = 192 + c * 18, 102 + c * 34

    rim = (214, 228, 248, 255)
    armor_hi = (142, 156, 182, 255)
    armor_mid = (84, 96, 120, 255)
    armor_dk = (44, 50, 66, 255)
    cloth_dk = (48, 52, 68, 245)
    cloth_hi = (78, 86, 108, 245)

    # Flowing tattered cloak trailing left
    cloak = [
        (tor_x - 20, tor_y - 6),
        (tor_x - 46, tor_y + 28 + sway * 4),
        (tor_x - 78, 226 + sway * 6),
        (tor_x - 94, 248 + sway * 4),
        (hip_x - 8, 250),
        (hip_x + 6, hip_y + 8),
    ]
    dr.polygon(cloak, fill=cloth_dk)
    dr.polygon([cloak[0], cloak[1], (tor_x - 58, 210 + sway * 4), (tor_x - 22, 196)], fill=cloth_hi)
    dr.line(cloak[:4], fill=rim, width=2)

    # Back kneeling leg
    dr.polygon(
        [(hip_x - 16, hip_y + 2), (hip_x - 24, 242), (hip_x - 2, 250), (hip_x + 12, hip_y + 6)],
        fill=armor_dk,
    )
    dr.polygon([(hip_x - 24, 238), (hip_x - 58, 244), (hip_x - 54, 254), (hip_x - 18, 250)], fill=armor_mid)

    # Forward bent leg (thigh catching cool moonlight!)
    f_knee_x, f_knee_y = 208 + c * 4, 194 + c * 10
    f_foot_x, f_foot_y = 202 + c * 2, 250
    dr.polygon(
        [(hip_x, hip_y - 8), (f_knee_x + 8, f_knee_y - 12), (f_knee_x + 4, f_knee_y + 14), (hip_x - 4, hip_y + 16)],
        fill=armor_mid,
    )
    dr.polygon(
        [(hip_x + 2, hip_y - 8), (f_knee_x + 8, f_knee_y - 12), (f_knee_x + 4, f_knee_y), (hip_x, hip_y + 2)],
        fill=armor_hi,
    )
    dr.polygon(
        [(f_knee_x - 8, f_knee_y + 2), (f_knee_x + 12, f_knee_y + 2), (f_foot_x + 10, f_foot_y), (f_foot_x - 10, f_foot_y)],
        fill=armor_mid,
    )
    dr.line([(f_knee_x + 11, f_knee_y + 2), (f_foot_x + 9, f_foot_y)], fill=armor_hi, width=3)
    dr.polygon([(f_foot_x - 10, f_foot_y - 4), (f_foot_x + 22, f_foot_y - 3), (f_foot_x + 28, f_foot_y + 6), (f_foot_x - 10, f_foot_y + 6)], fill=armor_hi)

    # Solid fluted cuirass torso & moonlit back plate
    torso = [
        (tor_x - 24, tor_y - 14),
        (tor_x + 24, tor_y - 10),
        (hip_x + 26, hip_y + 4),
        (hip_x - 20, hip_y + 8),
    ]
    dr.polygon(torso, fill=armor_mid)
    dr.polygon([(tor_x - 24, tor_y - 14), (tor_x - 2, tor_y - 12), (hip_x + 2, hip_y + 6), (hip_x - 20, hip_y + 8)], fill=armor_hi)
    dr.line([(tor_x - 24, tor_y - 14), (hip_x - 20, hip_y + 8)], fill=rim, width=3)
    dr.line([(hip_x - 18, hip_y - 3), (hip_x + 24, hip_y - 6)], fill=(128, 92, 62, 230), width=4)

    # Layered shoulder pauldron (solid moonlit dome)
    dr.ellipse([tor_x - 28, tor_y - 24, tor_x + 16, tor_y + 14], fill=armor_hi)
    dr.pieslice([tor_x - 28, tor_y - 24, tor_x + 16, tor_y + 14], start=10, end=170, fill=armor_mid)
    dr.arc([tor_x - 28, tor_y - 24, tor_x + 16, tor_y + 14], start=185, end=335, fill=rim, width=4)

    # Fluted knight armet helm (bowed downward in defeat)
    dr.ellipse([hd_x - 18, hd_y - 20, hd_x + 20, hd_y + 18], fill=armor_mid)
    dr.pieslice([hd_x - 18, hd_y - 20, hd_x + 20, hd_y + 18], start=180, end=360, fill=armor_hi)
    dr.polygon([(hd_x + 4, hd_y - 8), (hd_x + 24, hd_y + 2 + c * 4), (hd_x + 6, hd_y + 16)], fill=armor_hi)
    dr.arc([hd_x - 18, hd_y - 20, hd_x + 20, hd_y + 18], start=185, end=340, fill=rim, width=3)
    dr.line([(hd_x + 2, hd_y + 2 + c * 2), (hd_x + 20, hd_y + 5 + c * 4)], fill=(8, 10, 16, 255), width=4)

    # Broad longsword slipping forward diagonally into the ash!
    sw_tilt = c * 0.56
    hilt_x = tor_x + 28 + c * 22
    hilt_y = tor_y + 8 + c * 46
    blade_len = 88
    tip_x = hilt_x + math.sin(sw_tilt + 0.14) * blade_len
    tip_y = min(254.0, hilt_y + math.cos(sw_tilt + 0.14) * blade_len)
    dr.line([(hilt_x, hilt_y), (tip_x, tip_y)], fill=armor_hi, width=7)
    dr.line([(hilt_x - 1, hilt_y), (tip_x - 1, tip_y)], fill=rim, width=3)
    ang = math.atan2(tip_y - hilt_y, tip_x - hilt_x)
    gx, gy = -math.sin(ang) * 18, math.cos(ang) * 18
    dr.line([(hilt_x - gx, hilt_y - gy), (hilt_x + gx, hilt_y + gy)], fill=rim, width=5)
    grip_x = hilt_x - math.cos(ang) * 20
    grip_y = hilt_y - math.sin(ang) * 20
    dr.line([(hilt_x, hilt_y), (grip_x, grip_y)], fill=(96, 68, 52, 255), width=5)
    dr.ellipse([grip_x - 4, grip_y - 4, grip_x + 4, grip_y + 4], fill=rim)

    # Gauntleted arm braced onto knee / releasing hilt
    hand_x = f_knee_x + 12 + c * 10
    hand_y = f_knee_y + 2 + c * 18
    dr.line([(tor_x - 4, tor_y + 2), (hand_x - 6, hand_y - 16), (hand_x, hand_y)], fill=armor_hi, width=11)
    dr.ellipse([hand_x - 6, hand_y - 5, hand_x + 6, hand_y + 5], fill=rim)

    return bg_img, kn_img


def _add_drifting_ash(cv: E.AsciiCanvas, t: float, seed: int, count: int) -> None:
    """Slow drifting pale grey ash & dust specks falling diagonally across ruins."""
    rng = random.Random(seed)
    for _ in range(count):
        bx = rng.uniform(0, cv.cols)
        by = rng.uniform(0, cv.rows)
        cyc = rng.choice([1, 1, 2])
        bright = rng.uniform(0.32, 0.90)
        sw = rng.uniform(1.0, 3.0)
        ph = rng.uniform(0, math.tau)
        u = (t * cyc + rng.uniform(0, 1)) % 1.0
        y = int((by + u * cv.rows) % cv.rows)
        x = int((bx - u * 16.0 + math.sin(math.tau * t + ph) * sw) % cv.cols)
        ch = "." if bright < 0.6 else ("," if bright < 0.8 else "*")
        col = E.scale_rgb((168, 174, 188), bright)
        cv.set_cell(x, y, ch, col, glow=0.10 * bright)


def build_03_you_died() -> tuple[list[Image.Image], list[int], E.AsciiCanvas]:
    n_frames = 32
    durs = [100] * n_frames  # 3.2s seamless cycle of Death & Respawn mist
    frames: list[Image.Image] = []
    keyframe: E.AsciiCanvas | None = None

    for i in range(n_frames):
        t = i / n_frames
        sway = math.sin(math.tau * t)

        if t < 0.34:
            collapse = ease_in_out(t / 0.34)
            ember_life = 1.0 - 0.72 * collapse
            knight_vis = 1.0
        elif t < 0.82:
            collapse = 1.0
            ember_life = 0.28 + 0.08 * math.sin(math.tau * t * 4.0)
            knight_vis = 1.0
        else:
            u = ease_in_out((t - 0.82) / 0.18)
            collapse = 1.0 - u
            ember_life = 0.28 + 0.72 * u
            knight_vis = 0.62 + 0.38 * abs(u * 2.0 - 1.0)

        cv = E.AsciiCanvas(COLS, ROWS, bg=DS_PAL["moon_dark"], aspect=ASP)
        cv.fill_gradient_v((7, 9, 15), (20, 22, 32))
        cv.add_glow_radial(19, 5.5, 18.0, (124, 146, 182), strength=0.24, tint_bg=0.18, falloff=2.0)
        if ember_life > 0.05:
            cv.add_glow_radial(74, 32.0, 13.0, DS_PAL["ember_red"], strength=0.42 * ember_life, tint_bg=0.22, falloff=2.1)
            cv.add_glow_radial(74, 32.0, 6.5, DS_PAL["amber"], strength=0.30 * ember_life, tint_bg=0.16, falloff=2.4)

        bg_img, kn_img = _draw_kneeling_knight_layers(collapse, sway, ember_life)
        # Smooth misty moon & ruins (no boxy wireframe pillars!)
        composite_bg_layer(cv, bg_img, alpha_scale=0.92, glow_thresh=0.62, glow_scale=0.24, sparse_ramp="   ..:", char_prob_lum=0.30)
        # Solid volumetric knight silhouette (no Sobel wireframe clutter!)
        cv.composite_raster_ascii(
            kn_img,
            ramp=" .:-=+*#%@",
            edge_chars=False,
            alpha_thresh=0.16,
            lum_floor=0.05,
            glow_thresh=0.68,
            glow_scale=0.36 * knight_vis,
            bg_mix=0.42 * knight_vis,
        )

        if ember_life > 0.12:
            em_ch = "*" if math.sin(math.tau * t * 6.0) > 0 else "+"
            cv.set_cell(74, 32, em_ch, E.lerp_rgb(DS_PAL["ember_red"], DS_PAL["amber"], ember_life), glow=0.78 * ember_life)

        _add_drifting_ash(cv, t, seed=404, count=48)

        # Cleanly finishes fading out by t=0.80 so late frames show silent lingering ash!
        if 0.18 <= t < 0.34:
            ba = ease_in_out((t - 0.18) / 0.16)
        elif 0.34 <= t < 0.66:
            ba = 1.0
        elif 0.66 <= t < 0.80:
            ba = 1.0 - ease_in_out((t - 0.66) / 0.14)
        else:
            ba = 0.0

        tint_a = 0.0
        if ba > 0.02:
            pulse = 0.5 + 0.5 * math.sin(math.tau * t * 3.0)
            draw_translucent_band(
                cv,
                y_top=10,
                y_bot=24,
                alpha=ba * 0.82,
                band_col=(8, 4, 6),
                rule_col=DS_PAL["crimson_deep"],
                rule_glow=0.28,
                dim_fg=0.72,
                core_alpha=0.84,
            )
            cv.add_glow_segment(12, 17.5, 92, 17.5, 7.0, DS_PAL["crimson_deep"], strength=(0.45 + 0.16 * pulse) * ba, tint_bg=0.14 * ba)
            cv.add_glow_radial(52, 17.5, 25.0, DS_PAL["crimson"], strength=(0.24 + 0.10 * pulse) * ba, tint_bg=0.08 * ba, falloff=2.2)

            band_bg = (8, 4, 6)
            fg_top = E.lerp_rgb(band_bg, (232, 34, 40), ba)
            fg_bot = E.lerp_rgb(band_bg, (124, 10, 18), ba)
            sh_col = E.lerp_rgb(band_bg, (68, 6, 12), ba)
            cv.draw_big_text(
                "YOU DIED",
                cx=COLS // 2,
                y0=12,
                fill_ch="#",
                fg=fg_top,
                fg_bottom=fg_bot,
                shadow_fg=sh_col,
                glow=(0.56 + 0.16 * pulse) * ba,
                scale_x=2,
                scale_y=2,
                spacing=1,
                edge_ch=":",
            )
            tint_a = 0.08 * ba

        add_gothic_border(
            cv,
            accent=E.scale_rgb(DS_PAL["moon_rim"], 0.42) if ba < 0.35 else E.lerp_rgb(E.scale_rgb(DS_PAL["moon_rim"], 0.42), DS_PAL["crimson"], ba * 0.55),
            dim=(42, 42, 54),
            glow=0.14,
        )

        if i == 17:
            keyframe = cv.copy()

        im = E.render_canvas(
            cv,
            font_size=FONT_SIZE,
            scanlines=0.07,
            bloom_strength=0.64,
            bloom_radius=9.0,
            chromatic=0,
            vignette=0.44,
            tint_rgb=(120, 8, 16) if tint_a > 0 else None,
            tint_alpha=tint_a,
            grain=0.0,
            frame_seed=i,
        )
        frames.append(im)

    assert keyframe is not None
    return frames, durs, keyframe


# ---------------------------------------------------------------------------
# PIECE 4: Solaire of Astora — Praise the Sun
# ---------------------------------------------------------------------------
def _draw_solaire_layers(t: float) -> tuple[Image.Image, Image.Image]:
    """
    Split Solaire into TWO cleanly separated layers:
      1. bg_img: Colossal radiant golden Sun + smooth rotating god-ray wedges + Parish balcony
                 (rendered softly to cell bg + sparse dust glyphs -> ZERO Sobel slash clutter!)
      2. fg_img: LORE-ACCURATE Solaire of Astora with dark ink contour outlines so his
                 bucket greathelm, T-visor, red feather plume, white surcoat, red-orange
                 Sun emblem, green pauldrons, and wide \\[T]/ Y-pose POP with razor clarity!
    """
    bg_img = Image.new("RGBA", (W_PX, H_PX), (0, 0, 0, 0))
    bd = ImageDraw.Draw(bg_img)
    cx = W_PX // 2
    sun_y = 98
    breath = math.sin(math.tau * t)
    breeze = math.sin(math.tau * t * 2.0 + 0.4)

    # 1. Soft rotating golden god-ray wedges (calm translucent wedges!)
    n_rays = 12
    base_ang = t * (math.tau / n_rays)  # seamless rotation
    ray_len = 290
    for k in range(n_rays):
        ang = base_ang + k * (math.tau / n_rays)
        half_ang = 0.088 if k % 2 == 0 else 0.048
        p1 = (cx + math.cos(ang - half_ang) * ray_len, sun_y + math.sin(ang - half_ang) * ray_len)
        p2 = (cx + math.cos(ang + half_ang) * ray_len, sun_y + math.sin(ang + half_ang) * ray_len)
        col = (224, 166, 62, 108) if k % 2 == 0 else (188, 122, 42, 68)
        bd.polygon([(cx, sun_y), p1, p2], fill=col)

    # 2. Colossal radiant golden Sun disc (rich warm amber -> pale gold -> bright ring, NOT nuclear white!)
    for rad, col in [
        (92 + 3 * breath, (186, 118, 34, 92)),
        (72 + 2 * breath, (218, 152, 48, 155)),
        (56 + 1 * breath, (242, 192, 78, 210)),
        (42, (255, 224, 128, 232)),
    ]:
        bd.ellipse([cx - rad, sun_y - rad, cx + rad, sun_y + rad], fill=col)

    # 3. Undead Parish weathered stone balcony parapet & side pillars
    bd.rectangle([0, 210, W_PX, 248], fill=(64, 58, 52, 255))
    bd.rectangle([0, 206, W_PX, 214], fill=(122, 108, 82, 255))
    bd.line([(0, 206), (W_PX, 206)], fill=(224, 188, 104, 255), width=3)
    for bx in range(20, W_PX - 14, 34):
        if 152 < bx < 264:
            continue
        bd.rounded_rectangle([bx, 220, bx + 16, 244], radius=6, fill=(26, 24, 30, 245), outline=(96, 86, 70, 210), width=1)
    for side in (-1, 1):
        px = cx + side * 176
        bd.rectangle([px - 22, 144, px + 22, 254], fill=(52, 46, 44, 255))
        bd.rectangle([px - 26, 138, px + 26, 150], fill=(86, 76, 64, 255))
        in_x = px - side * 22
        bd.line([(in_x, 144), (in_x, 250)], fill=(228, 184, 98, 245), width=3)
        bd.line([(px - 26, 138), (px + 26, 138)], fill=(224, 184, 102, 235), width=2)

    bd.rectangle([0, 248, W_PX, H_PX], fill=(44, 38, 36, 255))
    bd.line([(0, 248), (W_PX, 248)], fill=(186, 152, 88, 240), width=2)
    for fx in range(28, W_PX, 46):
        bd.line([(fx, 248), (fx + (fx - cx) // 6, H_PX)], fill=(22, 18, 20, 180), width=2)
    bd.ellipse([cx - 56, 252, cx + 56, 266], fill=(16, 12, 14, 220))

    # -----------------------------------------------------------------------
    # 4. FOREGROUND HERO: SOLAIRE OF ASTORA — \[T]/ WIDE Y-POSE!
    # -----------------------------------------------------------------------
    fg_img = Image.new("RGBA", (W_PX, H_PX), (0, 0, 0, 0))
    dr = ImageDraw.Draw(fg_img)
    lift = -breath * 2.0

    ink = (22, 18, 18, 255)
    chain_mid = (102, 110, 124, 255)
    chain_dk = (52, 56, 68, 255)
    sur_white = (242, 236, 220, 255)
    sur_shade = (158, 150, 134, 255)
    green_mid = (46, 128, 62, 255)
    green_hi = (104, 182, 88, 255)
    green_dk = (24, 68, 34, 255)
    leather = (126, 76, 42, 255)
    leather_dk = (66, 38, 20, 255)
    helm_mid = (132, 140, 154, 255)
    helm_dk = (66, 72, 84, 255)
    helm_hi = (212, 218, 228, 255)
    plume_red = (226, 34, 30, 255)
    plume_hi = (255, 102, 62, 255)
    plume_dk = (126, 18, 18, 255)

    # Legs (wide heroic planted stance)
    for side in (-1, 1):
        hip_x = cx + side * 15
        knee_x = cx + side * 24
        foot_x = cx + side * 34
        dr.polygon(
            [(hip_x - 13, 184 + lift), (hip_x + 13, 184 + lift), (knee_x + 12, 224), (knee_x - 12, 224)],
            fill=ink,
        )
        dr.polygon(
            [(hip_x - 10, 184 + lift), (hip_x + 10, 184 + lift), (knee_x + 9, 224), (knee_x - 9, 224)],
            fill=chain_dk,
        )
        dr.polygon(
            [(knee_x - 12, 220), (knee_x + 12, 220), (foot_x + 11, 256), (foot_x - 11, 256)],
            fill=ink,
        )
        dr.polygon(
            [(knee_x - 9, 220), (knee_x + 9, 220), (foot_x + 8, 254), (foot_x - 8, 254)],
            fill=chain_mid,
        )
        dr.rounded_rectangle([foot_x - 12, 248, foot_x + 12, 261], radius=4, fill=leather_dk, outline=ink, width=2)

    # Scabbard hanging at hip
    dr.line([(cx + 22, 174 + lift), (cx + 52, 242)], fill=ink, width=10)
    dr.line([(cx + 22, 174 + lift), (cx + 52, 242)], fill=leather, width=5)

    # BOTH ARMS RAISED WIDE & STRAIGHT IN ICONIC \[T]/ Y-POSE!
    for side in (-1, 1):
        sh_x, sh_y = cx + side * 30, 118 + lift
        el_x, el_y = cx + side * 62, 84 + lift * 1.1
        wr_x, wr_y = cx + side * 90, 48 + lift * 1.25
        # Crisp dark outer contour so arms cut cleanly through the golden sun rays!
        dr.line([(sh_x, sh_y), (el_x, el_y)], fill=ink, width=24)
        dr.line([(el_x, el_y), (wr_x, wr_y)], fill=ink, width=20)
        # Chainmail upper arm
        dr.line([(sh_x, sh_y), (el_x, el_y)], fill=chain_mid, width=16)
        dr.line([(sh_x, sh_y + 5), (el_x, el_y + 5)], fill=chain_dk, width=5)
        # Brown leather bracer/gauntlet forearm
        dr.line([(el_x, el_y), (wr_x, wr_y)], fill=leather, width=13)
        dr.line([(el_x + side * 2, el_y + 4), (wr_x + side * 2, wr_y + 4)], fill=leather_dk, width=4)
        # Open raised hand with crisp splayed fingers
        hx, hy = wr_x + side * 6, wr_y - 6
        dr.ellipse([hx - 9, hy - 9, hx + 9, hy + 9], fill=ink)
        dr.ellipse([hx - 6, hy - 6, hx + 6, hy + 6], fill=(184, 174, 158, 255))
        for fi in range(-2, 3):
            fa = math.radians(-90 + side * 34 + fi * 14)
            fx1, fy1 = hx + math.cos(fa) * 16, hy + math.sin(fa) * 16
            dr.line([(hx + math.cos(fa) * 4, hy + math.sin(fa) * 4), (fx1, fy1)], fill=ink, width=6)
            dr.line([(hx + math.cos(fa) * 4, hy + math.sin(fa) * 4), (fx1, fy1)], fill=(214, 204, 186, 255), width=2)

    # Crisp White Surcoat with dark outline so red Sun emblem shines cleanly!
    hem_sway = breeze * 3.5
    sur_outer = [
        (cx - 32, 112 + lift),
        (cx + 32, 112 + lift),
        (cx + 30, 170 + lift),
        (cx + 39 + hem_sway, 218 + lift * 0.5),
        (cx + 7 + hem_sway, 210 + lift * 0.5),
        (cx + hem_sway, 222 + lift * 0.5),
        (cx - 8 + hem_sway, 210 + lift * 0.5),
        (cx - 39 + hem_sway, 218 + lift * 0.5),
        (cx - 30, 170 + lift),
    ]
    dr.polygon(sur_outer, fill=ink)
    sur_inner = [
        (cx - 28, 115 + lift),
        (cx + 28, 115 + lift),
        (cx + 26, 170 + lift),
        (cx + 34 + hem_sway, 214 + lift * 0.5),
        (cx + 7 + hem_sway, 206 + lift * 0.5),
        (cx + hem_sway, 218 + lift * 0.5),
        (cx - 7 + hem_sway, 206 + lift * 0.5),
        (cx - 34 + hem_sway, 214 + lift * 0.5),
        (cx - 26, 170 + lift),
    ]
    dr.polygon(sur_inner, fill=sur_white)
    dr.polygon([(cx - 28, 116 + lift), (cx - 19, 116 + lift), (cx - 24 + hem_sway * 0.6, 208), (cx - 33 + hem_sway, 212)], fill=sur_shade)
    dr.polygon([(cx + 19, 116 + lift), (cx + 28, 116 + lift), (cx + 33 + hem_sway, 212), (cx + 24 + hem_sway * 0.6, 208)], fill=sur_shade)

    # BOLD PAINTED RED/ORANGE ASTORA SUN EMBLEM ON CHEST!
    em_y = 146 + lift
    for k in range(12):
        ang = k * (math.tau / 12) - math.pi / 2
        r_out = 23 if k % 2 == 0 else 18
        p0 = (cx + math.cos(ang - 0.22) * 10, em_y + math.sin(ang - 0.22) * 10)
        p1 = (cx + math.cos(ang + 0.22) * 10, em_y + math.sin(ang + 0.22) * 10)
        pt = (cx + math.cos(ang) * r_out, em_y + math.sin(ang) * r_out)
        r_col = (218, 36, 24, 255) if k % 2 == 0 else (246, 98, 28, 255)
        dr.polygon([p0, pt, p1], fill=r_col)
    dr.ellipse([cx - 12, em_y - 12, cx + 12, em_y + 12], fill=(246, 102, 28, 255), outline=(188, 28, 20, 255), width=2)
    dr.ellipse([cx - 8, em_y - 8, cx + 8, em_y + 8], fill=(252, 134, 42, 255))

    # Leather Waist Belt + brass buckle
    dr.rectangle([cx - 29, 171 + lift, cx + 29, 182 + lift], fill=leather, outline=ink, width=2)
    dr.rectangle([cx - 8, 170 + lift, cx + 8, 183 + lift], fill=(238, 198, 86, 255), outline=ink, width=2)

    # LORE-ACCURATE FOREST-GREEN SHOULDER PAULDRONS
    for side in (-1, 1):
        px0 = cx + side * 14
        px1 = cx + side * 46
        lo, hi = min(px0, px1), max(px0, px1)
        dr.pieslice([lo - 3, 98 + lift, hi + 3, 146 + lift], start=180, end=360, fill=ink)
        dr.rectangle([lo - 2, 120 + lift, hi + 2, 136 + lift], fill=ink)
        dr.pieslice([lo, 101 + lift, hi, 144 + lift], start=180, end=360, fill=green_mid)
        dr.rectangle([lo + 1, 120 + lift, hi - 1, 133 + lift], fill=green_dk)
        dr.arc([lo, 101 + lift, hi, 144 + lift], start=190, end=350, fill=green_hi, width=3)

    # Chainmail neck collar
    dr.rectangle([cx - 16, 100 + lift, cx + 16, 115 + lift], fill=chain_mid, outline=ink, width=2)

    # Bright Red Feather Plume billowing dramatically from the greathelm crown!
    pl_sw = breeze * 6.0
    plume_pts = [
        (cx - 2, 62 + lift),
        (cx - 10, 38 + lift),
        (cx + 12 + pl_sw * 0.6, 22 + lift),
        (cx + 38 + pl_sw, 28 + lift),
        (cx + 48 + pl_sw * 1.1, 48 + lift),
        (cx + 26 + pl_sw * 0.6, 48 + lift),
        (cx + 8, 60 + lift),
    ]
    dr.polygon(plume_pts, fill=plume_red, outline=plume_dk)
    dr.line([(cx - 3, 52 + lift), (cx + 14 + pl_sw * 0.6, 28 + lift), (cx + 39 + pl_sw, 34 + lift)], fill=plume_hi, width=4)

    # Flat-Topped Iron Bucket Greathelm + RAZOR-SHARP T-Visor [T]!
    hx0, hx1 = cx - 22, cx + 22
    hy0, hy1 = 58 + lift, 106 + lift
    dr.rounded_rectangle([hx0 - 3, hy0 - 3, hx1 + 3, hy1 + 3], radius=3, fill=ink)
    dr.rounded_rectangle([hx0, hy0, hx1, hy1], radius=2, fill=helm_mid)
    dr.rectangle([hx0, hy0, cx - 12, hy1], fill=helm_dk)
    dr.rectangle([cx + 12, hy0, hx1, hy1], fill=helm_dk)
    dr.line([(hx0, hy0), (hx1, hy0)], fill=helm_hi, width=4)
    # Crisp unmistakable black T-visor (painted solid dark so ASCII renders `[T]` starkly!)
    dr.rectangle([cx - 14, int(hy0 + 16), cx + 14, int(hy0 + 23)], fill=(12, 10, 12, 255))
    dr.rectangle([cx - 4, int(hy0 + 16), cx + 4, int(hy1 - 4)], fill=(12, 10, 12, 255))

    return bg_img, fg_img


def _add_golden_dust_motes(cv: E.AsciiCanvas, t: float, seed: int, count: int) -> None:
    """Warm drifting golden dust motes & sunbeams across Undead Parish sky."""
    rng = random.Random(seed)
    for _ in range(count):
        bx = rng.uniform(2, cv.cols - 3)
        by = rng.uniform(2, cv.rows - 6)
        cyc = rng.choice([1, 2])
        ph = rng.uniform(0, math.tau)
        u = (rng.uniform(0, 1) + t * cyc) % 1.0
        x = (bx + math.sin(math.tau * t + ph) * 2.2 + u * 5.0) % (cv.cols - 2)
        y = (by - u * 9.0) % (cv.rows - 6)
        fade = 0.45 + 0.55 * (0.5 + 0.5 * math.sin(math.tau * (t * 2.0) + ph))
        ch = "+" if fade > 0.88 else ("*" if fade > 0.68 else ".")
        col = E.lerp_rgb(DS_PAL["sol_amber"], DS_PAL["sol_white"], fade * 0.65)
        cv.set_cell(int(x), int(y), ch, col, glow=0.35 * fade)


def build_04_praise_the_sun() -> tuple[list[Image.Image], list[int], E.AsciiCanvas]:
    n_frames = 30
    durs = [93] * n_frames  # ~2.79s seamless loop
    frames: list[Image.Image] = []
    keyframe: E.AsciiCanvas | None = None

    for i in range(n_frames):
        t = i / n_frames
        sun_pulse = 0.5 + 0.5 * math.sin(math.tau * t)

        cv = E.AsciiCanvas(COLS, ROWS, bg=(20, 26, 44), aspect=ASP)
        # Serene twilight-blue upper sky grading softly to warm bronze Parish horizon
        cv.fill_gradient_v((18, 24, 44), (66, 46, 26), 0, 28)
        cv.fill_gradient_v((42, 32, 24), (16, 14, 16), 28, ROWS)

        # Gentle warm Sun corona glow (contained behind Solaire, NOT blinding!)
        cv.add_glow_radial(52, 13.0, 38.0, DS_PAL["sol_amber"], strength=0.22 + 0.06 * sun_pulse, tint_bg=0.28, falloff=1.8)
        cv.add_glow_radial(52, 13.0, 21.0, DS_PAL["sol_gold"], strength=0.26 + 0.06 * sun_pulse, tint_bg=0.28, falloff=2.0)

        bg_img, fg_img = _draw_solaire_layers(t)
        # Smooth rotating god-rays + Sun disc + Undead Parish balcony in background!
        composite_bg_layer(
            cv,
            bg_img,
            alpha_scale=0.88,
            glow_thresh=0.72,
            glow_scale=0.18,
            sparse_ramp="   .:;",
            char_prob_lum=0.32,
        )

        # Drifting golden dust motes behind/around Solaire
        _add_golden_dust_motes(cv, t, seed=505, count=30)

        # Clear glow directly behind Solaire's white chest/helm so T-visor & red Sun POP!
        cv.composite_raster_ascii(
            fg_img,
            ramp=" .:-=+*#%@",
            edge_chars=False,
            alpha_thresh=0.20,
            lum_floor=0.01,
            glow_thresh=1.0,  # zero self-bloom washing out white surcoat / red emblem / T-visor!
            glow_scale=0.0,
            bg_mix=0.68,
        )

        # Subtle hero polish: crisp ASCII `[T]` visor & red-orange Sun emblem centerpiece!
        vy = 11 if math.sin(math.tau * t) > -0.3 else 10
        cv.put_text(50, vy, "###", (14, 10, 12), bg=(14, 10, 12), glow=0.0)
        for ry in range(vy, vy + 3):
            cv.set_cell(51, ry, "|", (14, 10, 12), bg=(14, 10, 12), glow=0.0)
        # Reinforce crisp Solaire chest Sun emblem with subtle bright vermilion ASCII
        cv.put_text(50, 19, "*@*", (242, 72, 26), bg=(236, 228, 210), glow=0.08)

        # Zero stray glow leaking over Solaire's torso/helm
        cv.glow[7:25, 44:60] *= 0.14

        cv.put_text_center(
            35,
            "  \\[T]/  PRAISE THE SUN  -  SOLAIRE OF ASTORA  ",
            DS_PAL["pale_gold"],
            bg=(18, 14, 14),
            glow=0.26,
        )

        add_gothic_border(
            cv,
            accent=DS_PAL["sol_gold"],
            dim=(108, 76, 36),
            glow=0.16,
            top_center="UNDEAD PARISH  //  WARRIOR OF SUNLIGHT",
        )

        if i == 7:
            keyframe = cv.copy()

        im = E.render_canvas(
            cv,
            font_size=FONT_SIZE,
            scanlines=0.06,
            bloom_strength=0.42,
            bloom_radius=7.5,
            chromatic=0,
            vignette=0.30,
            grain=0.0,
            frame_seed=i,
        )
        frames.append(im)

    assert keyframe is not None
    return frames, durs, keyframe


# ---------------------------------------------------------------------------
# QA Strip Generator (4 rows x 3 keyframes per piece)
# ---------------------------------------------------------------------------
def build_qa_strip(
    entries: Sequence[tuple[str, Sequence[Image.Image], Sequence[int]]],
    out_path: str,
) -> None:
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    tw, th = 416, 285  # half-res crisp preview
    pad = 12
    hdr = 22
    cw = tw * 3 + pad * 4
    ch = (th + hdr) * len(entries) + pad * (len(entries) + 1)
    sheet = Image.new("RGB", (cw, ch), (12, 10, 12))
    dr = ImageDraw.Draw(sheet)
    try:
        font = ImageFont.truetype(r"C:\Windows\Fonts\consolab.ttf", 14)
    except OSError:
        font = ImageFont.load_default()

    for row, (label, frames, pick) in enumerate(entries):
        y0 = pad + row * (th + hdr + pad)
        for col, fi in enumerate(pick):
            x0 = pad + col * (tw + pad)
            thumb = frames[fi].resize((tw, th), Image.Resampling.LANCZOS)
            sheet.paste(thumb, (x0, y0 + hdr))
            dr.rectangle([x0 - 1, y0 + hdr - 1, x0 + tw, y0 + hdr + th], outline=(84, 68, 52), width=1)
            dr.text((x0 + 4, y0 + 3), f"{label}  [f{fi:02d}/{len(frames)}]", fill=(238, 212, 148), font=font)

    sheet.save(out_path)
    print(f"Saved QA strip: {out_path} ({cw}x{ch})")


def main() -> None:
    os.makedirs(os.path.join(ROOT, "gifs"), exist_ok=True)
    os.makedirs(os.path.join(ROOT, "ascii"), exist_ok=True)
    os.makedirs(os.path.join(ROOT, "meta"), exist_ok=True)

    specs = [
        (
            "01_dark_souls_title",
            "DARK SOULS — Title Screen",
            "Regal warm-charcoal Gothic cathedral arch framing custom serif DARK SOULS lettering with molten ember glow, sweeping shimmer, rising embers, and a gently blinking prompt.",
            ["title", "lordran", "gothic", "embers", "age-of-fire"],
            build_01_dark_souls_title,
            [2, 13, 24],
        ),
        (
            "02_bonfire_lit",
            "BONFIRE LIT",
            "Twisted coiled iron sword plunged diagonally into a skull-and-ash mound inside a stone cavern arch, wrapped in multi-layered ASCII flames as a translucent golden BONFIRE LIT ribbon sweeps across.",
            ["bonfire", "coiled-sword", "firelink", "flames", "banner"],
            build_02_bonfire_lit,
            [3, 17, 27],
        ),
        (
            "03_you_died",
            "YOU DIED",
            "Moonlight-slate silhouette of a fluted knight collapsing onto one knee beside a fading ember as his sword slips forward under drifting ash and a massive crimson YOU DIED banner.",
            ["you-died", "knight", "death", "ash", "crimson"],
            build_03_you_died,
            [2, 17, 27],
        ),
        (
            "04_praise_the_sun",
            "Solaire of Astora — Praise the Sun",
            "Lore-accurate Solaire of Astora on a weathered Undead Parish balcony in his iconic Y-pose before a colossal radiant Sun and rotating diagonal god-ray wedges.",
            ["solaire", "praise-the-sun", "astora", "undead-parish", "sunlight"],
            build_04_praise_the_sun,
            [0, 10, 22],
        ),
    ]

    qa_entries = []
    results = []
    for pid, title, desc, tags, builder, picks in specs:
        frames, durs, kf = builder()
        meta = E.export_piece(
            ROOT,
            pid,
            title,
            CATEGORY,
            desc,
            frames,
            kf,
            durations_ms=durs,
            colors=COLORS,
            tags=tags,
        )
        results.append(meta)
        qa_entries.append((pid, frames, picks))
        print(
            f"Exported {pid}: {meta['frames']}f, {meta['duration_total_ms']}ms, "
            f"{meta['width']}x{meta['height']}, {meta['size_kb']} KB"
        )

    qa_path = os.path.join(ROOT, "_qa", "ds_pack_01.png")
    build_qa_strip(qa_entries, qa_path)


if __name__ == "__main__":
    main()
