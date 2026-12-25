"""
Dark Souls ASCII Pack 3 — World & Relics
----------------------------------------
Generates 4 museum-grade Dark Souls CRT ASCII GIFs:
  09_elite_knight_estus  — Elite Knight — Estus Flask (32 frames, ~3.0s)
  10_mimic_chest         — The Mimic Chest            (32 frames, ~2.8s)
  11_anor_londo_sunrise  — Anor Londo — City of the Gods (30 frames, ~3.2s)
  12_darksign_eclipse    — The Darksign               (32 frames, ~3.0s)

Also builds a 4x3 QA keyframe contact sheet at:
  d:\\New\\dark_souls_ascii\\_qa\\ds_pack_03.png
"""
from __future__ import annotations

import math
import os
import random
import sys
from typing import Sequence

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = r"d:\New\dark_souls_ascii"
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

import engine as E

# ---------------------------------------------------------------------------
# Shared Standards
# ---------------------------------------------------------------------------
COLS, ROWS = 104, 38
FONT_SIZE = 15
ASP = E.cell_aspect(FONT_SIZE, True)
W_PX = COLS * 4                       # 416
H_PX = int(round(ROWS * 4 * ASP))     # 285
CATEGORY = "World & Relics"
TAU = math.tau

# Warm Dark Souls auxiliary tones
DS_ASH = (146, 140, 134)
DS_STONE_DARK = (22, 20, 26)
DS_STONE_MID = (52, 48, 56)
DS_STONE_LIT = (138, 102, 72)
DS_STEEL_DARK = (54, 64, 84)
DS_STEEL_MID = (128, 144, 172)
DS_STEEL_LIGHT = (212, 224, 244)
DS_SURCOAT_DARK = (26, 48, 86)
DS_SURCOAT_MID = (58, 96, 152)
DS_SURCOAT_LIGHT = (118, 158, 212)
DS_FIRE_WHITE = (255, 250, 218)
DS_FIRE_GOLD = (255, 206, 72)
DS_FIRE_AMBER = (255, 136, 32)
DS_FIRE_ORANGE = (238, 78, 18)
DS_FIRE_DEEP = (132, 28, 14)


def _new_canvas(bg: E.RGB) -> E.AsciiCanvas:
    return E.AsciiCanvas(COLS, ROWS, bg=bg, fg=(220, 218, 212), aspect=ASP)


def _new_layer() -> tuple[Image.Image, ImageDraw.ImageDraw]:
    img = Image.new("RGBA", (W_PX, H_PX), (0, 0, 0, 0))
    return img, ImageDraw.Draw(img)


def _draw_gothic_border(
    c: E.AsciiCanvas,
    color: E.RGB = (112, 92, 68),
    accent: E.RGB | None = None,
    caption: str = "",
    caption_color: E.RGB | None = None,
    glow: float = 0.14,
    caption_glow: float = 0.24,
) -> None:
    """Subtle austere Dark Souls Gothic minimal border — zero VHS chrome."""
    ac = accent if accent is not None else E.scale_rgb(color, 1.38)
    dim = E.scale_rgb(color, 0.58)
    cc = caption_color if caption_color is not None else ac
    x0, y0, x1, y1 = 1, 1, COLS - 2, ROWS - 2

    # Thin outer hairline (skip caption slot along bottom)
    cap_str = f" {caption} " if caption else ""
    cap_start = (COLS - len(cap_str)) // 2
    cap_end = cap_start + len(cap_str)

    for x in range(x0 + 4, x1 - 3):
        ch_t = "." if x % 2 == 0 else "-"
        c.set_cell(x, y0, ch_t, dim, glow=glow * 0.35)
        if not (caption and cap_start - 2 <= x <= cap_end + 1):
            c.set_cell(x, y1, ch_t, dim, glow=glow * 0.35)

    for y in range(y0 + 3, y1 - 2):
        ch_s = ":" if y % 2 == 0 else "|"
        c.set_cell(x0, y, ch_s, dim, glow=glow * 0.3)
        c.set_cell(x1, y, ch_s, dim, glow=glow * 0.3)

    # Corner Gothic filigree brackets
    corners = [
        (x0, y0, 1, 1),
        (x1, y0, -1, 1),
        (x0, y1, 1, -1),
        (x1, y1, -1, -1),
    ]
    for cx, cy, sx, sy in corners:
        c.set_cell(cx, cy, "+", ac, glow=glow * 1.1)
        c.set_cell(cx + sx, cy, "=", color, glow=glow * 0.7)
        c.set_cell(cx + sx * 2, cy, "-", color, glow=glow * 0.5)
        c.set_cell(cx + sx * 3, cy, ".", ac, glow=glow * 0.6)
        c.set_cell(cx, cy + sy, "|", color, glow=glow * 0.65)
        c.set_cell(cx, cy + sy * 2, ".", ac, glow=glow * 0.5)
        c.set_cell(cx + sx, cy + sy, ".", dim, glow=glow * 0.3)

    # Small center-top cross accent
    mid = COLS // 2
    c.set_cell(mid, y0, "+", ac, glow=glow * 0.9)
    c.set_cell(mid - 1, y0, "-", color, glow=glow * 0.4)
    c.set_cell(mid + 1, y0, "-", color, glow=glow * 0.4)

    # Clean bottom engraving plate
    if caption:
        c.set_cell(cap_start - 1, y1, "-", color, glow=glow * 0.5)
        c.set_cell(cap_end, y1, "-", color, glow=glow * 0.5)
        c.put_text(cap_start, y1, cap_str, cc, glow=caption_glow)


def _smoothstep(edge0: float, edge1: float, x: float) -> float:
    t = E.clamp01((x - edge0) / max(1e-6, edge1 - edge0))
    return t * t * (3.0 - 2.0 * t)


def _lerp_pt(p0: tuple[float, float], p1: tuple[float, float], t: float) -> tuple[float, float]:
    return (E.lerp(p0[0], p1[0], t), E.lerp(p0[1], p1[1], t))


# ---------------------------------------------------------------------------
# PIECE 9: 09_elite_knight_estus — "Elite Knight — Estus Flask"
# ---------------------------------------------------------------------------
def _draw_ruins_bg_estus(d: ImageDraw.ImageDraw, fire_lvl: float, t_norm: float) -> None:
    """Dark weathered stone ruins with archway bathed in warm flickering firelight."""
    # Rear crumbling stone wall piers left & right
    # Left wall ruin
    left_stones = [
        [(0, 0), (118, 0), (112, 40), (96, 60), (74, 82), (62, 118), (58, 224), (0, 224)],
    ]
    d.polygon(left_stones[0], fill=(24, 24, 34, 255))
    # Right wall ruin
    right_stones = [
        [(334, 0), (416, 0), (416, 224), (366, 224), (362, 146), (344, 110), (336, 72), (324, 30)],
    ]
    d.polygon(right_stones[0], fill=(22, 22, 32, 255))

    # Distant ruined Gothic archway silhouette spanning top-center
    d.arc([88, 12, 352, 250], start=190, end=350, fill=(38, 36, 48, 255), width=14)
    d.arc([98, 22, 342, 242], start=196, end=344, fill=(56, 48, 56, 255), width=4)

    # Distant broken pillar mid-left behind knight
    d.rectangle([62, 108, 86, 228], fill=(32, 30, 42, 255))
    d.polygon([(62, 108), (74, 96), (86, 104), (86, 112), (62, 112)], fill=(40, 38, 52, 255))
    # Inner face catching warm bonfire bounce
    glow_p = E.lerp_rgb((50, 40, 44), (118, 72, 42), 0.55 * fire_lvl)
    d.rectangle([82, 114, 86, 226], fill=(*glow_p, 255))

    # Broken pillar mid-right behind bonfire
    d.rectangle([344, 92, 368, 228], fill=(30, 28, 38, 255))
    d.polygon([(344, 92), (355, 82), (368, 96), (344, 98)], fill=(42, 36, 44, 255))
    glow_r = E.lerp_rgb((48, 38, 40), (146, 86, 44), 0.72 * fire_lvl)
    d.rectangle([342, 102, 347, 226], fill=(*glow_r, 255))

    # Stone block mortar lines on left/right ruin walls + warm fire bounce on inner corners
    for row in range(0, 10):
        yy = 18 + row * 22
        x_edge_l = int(max(44, 106 - row * 7)) if row < 4 else 58
        d.line([(0, yy), (x_edge_l, yy)], fill=(12, 12, 18, 255), width=2)
        if row >= 3:
            lx = x_edge_l - 3
            warm = E.lerp_rgb((46, 38, 44), (124, 72, 38), (0.35 + 0.07 * row) * fire_lvl)
            d.line([(lx, yy - 18), (lx, yy - 3)], fill=(*warm, 255), width=3)

        x_edge_r = int(min(370, 326 + row * 4)) if row < 5 else 366
        d.line([(x_edge_r, yy), (416, yy)], fill=(12, 12, 18, 255), width=2)
        if row >= 3:
            warm_r = E.lerp_rgb((46, 36, 40), (138, 82, 42), (0.4 + 0.07 * row) * fire_lvl)
            d.line([(x_edge_r + 2, yy - 18), (x_edge_r + 2, yy - 3)], fill=(*warm_r, 255), width=3)

    # Low cracked background wall across horizon behind knight & bonfire
    d.polygon([
        (0, 198), (94, 196), (112, 206), (222, 202), (242, 208),
        (332, 198), (370, 192), (416, 196), (416, 228), (0, 228),
    ], fill=(28, 26, 34, 255))
    # Subtle warm top rim along wall facing fire
    rim_c = E.lerp_rgb((54, 42, 42), (168, 98, 48), 0.58 * fire_lvl)
    d.line([(215, 202), (332, 198)], fill=(*rim_c, 255), width=2)
    d.line([(125, 204), (215, 202)], fill=(*E.lerp_rgb((48, 40, 46), (128, 76, 42), 0.42 * fire_lvl), 255), width=2)

    # Flagstone floor terrace (y=222..285)
    d.rectangle([0, 222, 416, 285], fill=(22, 20, 26, 255))
    # Concentric warm firelight flagstones near bonfire (cx=302, cy=236)
    fire_cx, fire_cy = 304, 236
    stone_rows = [(222, 235, 38), (236, 254, 52), (255, 285, 68)]
    for r_i, (sy0, sy1, step) in enumerate(stone_rows):
        off = (r_i % 2) * (step // 2)
        for sx in range(-off, 420, step):
            sx0 = sx + 2
            sx1 = sx + step - 2
            mx = (sx0 + sx1) * 0.5
            my = (sy0 + sy1) * 0.5
            dist = math.hypot((mx - fire_cx) * 0.95, (my - fire_cy) * 2.1)
            lit = max(0.0, 1.0 - dist / 245.0) ** 1.5 * fire_lvl
            # Subtle cool stone variation
            v = ((sx * 17 + r_i * 31) % 9) - 4
            base = (30 + v, 28 + v, 36 + v)
            col = E.lerp_rgb(base, (192, 112, 46), lit * 0.78)
            d.rectangle([sx0, sy0, sx1, sy1], fill=(*col, 255))
            # Crisp firelit bevel edge along top of stone
            top_c = E.lerp_rgb((52, 48, 58), (242, 162, 74), lit * 0.9)
            d.line([(sx0, sy0 + 1), (sx1, sy0 + 1)], fill=(*top_c, 255), width=2)


def _draw_bonfire_and_sword(
    d: ImageDraw.ImageDraw,
    cx: float,
    base_y: float,
    t_norm: float,
    fire_lvl: float,
) -> None:
    """Classic coiled sword planted in ash mound with organic crackling amber flame."""
    phase = t_norm * TAU

    # Ash mound & scattered pale bone fragments
    d.polygon([
        (cx - 48, base_y + 10), (cx - 34, base_y - 3), (cx - 14, base_y - 14),
        (cx + 14, base_y - 13), (cx + 36, base_y - 2), (cx + 50, base_y + 11),
    ], fill=(54, 42, 38, 255))
    d.polygon([
        (cx - 32, base_y - 3), (cx - 10, base_y - 13), (cx + 10, base_y - 12),
        (cx + 26, base_y - 3), (cx + 6, base_y + 3), (cx - 18, base_y + 3),
    ], fill=(104, 62, 38, 255))
    # Bleached bones & tiny skull rimming the ash heap
    for b in [
        [(cx - 36, base_y + 5), (cx - 16, base_y + 2)],
        [(cx + 16, base_y + 2), (cx + 36, base_y + 6)],
        [(cx - 12, base_y + 9), (cx + 12, base_y + 8)],
    ]:
        d.line(b, fill=(192, 166, 138, 255), width=4)
    d.ellipse([cx - 29, base_y - 6, cx - 13, base_y + 8], fill=(202, 176, 146, 255))
    d.ellipse([cx - 25, base_y - 1, cx - 21, base_y + 2], fill=(38, 22, 16, 255))
    d.ellipse([cx - 19, base_y - 1, cx - 15, base_y + 2], fill=(38, 22, 16, 255))

    # Glowing molten bed of embers
    d.ellipse([cx - 24, base_y - 12, cx + 24, base_y - 1], fill=(224, 92, 24, 255))
    d.ellipse([cx - 14, base_y - 10, cx + 14, base_y - 3], fill=(255, 198, 72, 255))

    # Multi-layered curling flame tongues behind the coiled sword hilt!
    layers = [
        (34, 64, DS_FIRE_DEEP, 0.0, 1.0),
        (26, 54, DS_FIRE_ORANGE, 0.9, 1.0),
        (18, 42, DS_FIRE_AMBER, 1.8, 0.92),
        (11, 29, DS_FIRE_GOLD, 2.7, 0.85),
        (5, 17, DS_FIRE_WHITE, 3.6, 0.8),
    ]
    for hw, hh, col, ph, scale in layers:
        sway1 = math.sin(phase + ph) * 7.0 * scale
        sway2 = math.sin(phase * 2.0 + ph * 1.4) * 4.5 * scale
        h_cur = hh * (0.86 + 0.14 * fire_lvl)
        pts = [
            (cx - hw, base_y - 6),
            (cx - hw * 0.82 + sway2 * 0.35, base_y - 6 - h_cur * 0.36),
            (cx - hw * 0.34 + sway1 * 0.65, base_y - 6 - h_cur * 0.72),
            (cx + sway1 + sway2 * 0.3, base_y - 6 - h_cur),
            (cx + hw * 0.38 + sway1 * 0.6, base_y - 6 - h_cur * 0.7),
            (cx + hw * 0.85 - sway2 * 0.3, base_y - 6 - h_cur * 0.35),
            (cx + hw, base_y - 6),
        ]
        d.polygon(pts, fill=(*col, 255))

    # Two detached dancing secondary flame wisps
    for side in (-1, 1):
        wx = cx + side * (17 + 3 * math.sin(phase * 2.0 + side))
        wy = base_y - 26 - 12 * (0.5 + 0.5 * math.sin(phase + side * 1.7))
        d.polygon([
            (wx - 5, wy + 15),
            (wx + side * 4 + math.sin(phase * 2.0) * 3, wy - 13),
            (wx + 5, wy + 15),
        ], fill=(*DS_FIRE_AMBER, 255))
        d.polygon([
            (wx - 2, wy + 11),
            (wx + side * 2, wy - 5),
            (wx + 2, wy + 11),
        ], fill=(*DS_FIRE_GOLD, 255))

    # Coiled Sword drawn crisp IN FRONT & soaring well above flame tip!
    tip = (cx - 2, base_y - 4)
    hilt = (cx + 18, base_y - 108)
    blade_pts = []
    for i in range(11):
        u = i / 10.0
        px = E.lerp(tip[0], hilt[0] - 4, u) + math.sin(u * 15.0) * 2.8
        py = E.lerp(tip[1], hilt[1] + 28, u)
        blade_pts.append((px, py))
    # Dark forged iron silhouette core so blade pops sharply against amber fire
    d.line(blade_pts, fill=(46, 40, 44, 255), width=8)
    d.line(blade_pts, fill=(96, 86, 86, 255), width=4)
    # Warm sunlit left edge hugging the flame
    d.line([(p[0] - 2, p[1]) for p in blade_pts], fill=(244, 178, 92, 255), width=2)
    # Iconic notched curved crossguard high above fire
    gx, gy = hilt[0] - 4, hilt[1] + 24
    d.polygon([
        (gx - 19, gy - 5), (gx - 3, gy + 2), (gx + 21, gy - 7),
        (gx + 19, gy + 1), (gx + 3, gy + 8), (gx - 16, gy + 4),
    ], fill=(64, 56, 58, 255))
    d.line([(gx - 18, gy - 4), (gx + 19, gy - 6)], fill=(236, 198, 128, 255), width=2)
    # Twisted grip & ring pommel
    d.line([(gx, gy - 1), (hilt[0] + 3, hilt[1] - 4)], fill=(78, 66, 62, 255), width=6)
    d.line([(gx - 1, gy - 2), (hilt[0] + 1, hilt[1] - 4)], fill=(176, 146, 118, 255), width=2)
    d.ellipse([hilt[0] - 3, hilt[1] - 11, hilt[0] + 8, hilt[1]], fill=(148, 124, 96, 255))
    d.ellipse([hilt[0] - 1, hilt[1] - 9, hilt[0] + 6, hilt[1] - 2], fill=(224, 186, 122, 255))


def _draw_elite_knight(
    d: ImageDraw.ImageDraw,
    t_norm: float,
    drink_amt: float,
    heal_glow: float,
    fire_lvl: float,
) -> tuple[float, float]:
    """
    Iconic Chosen Undead wearing Astora Elite Knight fluted sallet helm & silver-blue
    surcoat with rounded layered pauldron, kneeling right-facing toward the bonfire.
    """
    phase = t_norm * TAU
    bob = math.sin(phase) * 2.0 - drink_amt * 2.0
    head_tilt = -drink_amt * 5.0
    fire_mix = 0.35 + 0.45 * fire_lvl + 0.30 * heal_glow

    hip_x, hip_y = 148, 198 + bob * 0.5
    # Sheathed longsword angled cleanly back-left behind hip
    d.line([(hip_x - 10, hip_y - 2), (hip_x - 74, hip_y + 32)], fill=(58, 42, 38, 255), width=8)
    d.line([(hip_x - 10, hip_y - 4), (hip_x - 74, hip_y + 30)], fill=(142, 134, 140, 255), width=2)
    d.line([(hip_x - 16, hip_y - 14), (hip_x - 6, hip_y + 6)], fill=(184, 168, 138, 255), width=4)
    d.line([(hip_x - 12, hip_y - 5), (hip_x - 28, hip_y - 18)], fill=(116, 84, 58, 255), width=5)
    d.ellipse([hip_x - 34, hip_y - 23, hip_x - 24, hip_y - 13], fill=(214, 184, 124, 255))

    # Back kneeling leg (far side)
    d.polygon([
        (hip_x - 24, hip_y + 8), (hip_x + 4, hip_y + 12),
        (hip_x - 8, 232), (hip_x - 34, 232),
    ], fill=(42, 54, 78, 255))
    d.polygon([
        (hip_x - 34, 224), (hip_x - 58, 226), (hip_x - 60, 237), (hip_x - 30, 237),
    ], fill=(88, 102, 128, 255))

    # Front raised leg (iconic kneeling knight stance)
    d.polygon([
        (hip_x - 2, hip_y + 1), (hip_x + 44, hip_y + 2),
        (hip_x + 36, hip_y + 24), (hip_x - 10, hip_y + 22),
    ], fill=DS_SURCOAT_MID + (255,))
    # Solid steel shin greave
    d.polygon([
        (hip_x + 30, hip_y - 2), (hip_x + 49, hip_y + 6),
        (hip_x + 44, 232), (hip_x + 25, 232),
    ], fill=DS_STEEL_MID + (255,))
    d.polygon([
        (hip_x + 25, hip_y + 2), (hip_x + 35, hip_y + 2),
        (hip_x + 32, 232), (hip_x + 25, 232),
    ], fill=DS_STEEL_DARK + (255,))
    shin_lit = E.lerp_rgb(DS_STEEL_LIGHT, DS_FIRE_GOLD, fire_mix * 0.58)
    d.line([(hip_x + 47, hip_y + 6), (hip_x + 43, 229)], fill=(*shin_lit, 255), width=4)
    # Rounded knee poleyn
    d.ellipse([hip_x + 28, hip_y - 9, hip_x + 53, hip_y + 15], fill=DS_STEEL_MID + (255,))
    d.ellipse([hip_x + 33, hip_y - 5, hip_x + 49, hip_y + 10], fill=(*shin_lit, 255))
    # Armored foot (sabaton)
    d.polygon([
        (hip_x + 25, 225), (hip_x + 45, 225), (hip_x + 68, 233),
        (hip_x + 66, 239), (hip_x + 24, 239),
    ], fill=DS_STEEL_MID + (255,))
    d.line([(hip_x + 45, 226), (hip_x + 66, 233)], fill=(*shin_lit, 255), width=3)

    # Flowing Astora blue cloak tail draped gracefully behind back
    flutter = math.sin(phase - 0.6) * 5.0
    d.polygon([
        (hip_x - 24, 126 + bob),
        (hip_x - 42 + flutter * 0.35, 162 + bob * 0.7),
        (hip_x - 62 + flutter * 0.75, 204 + bob * 0.3),
        (hip_x - 66 + flutter, 222),
        (hip_x - 38 + flutter * 0.5, 214),
        (hip_x - 18, 220),
        (hip_x - 6, 194 + bob * 0.5),
    ], fill=(32, 62, 112, 255))
    d.polygon([
        (hip_x - 24, 126 + bob),
        (hip_x - 42 + flutter * 0.35, 162 + bob * 0.7),
        (hip_x - 34 + flutter * 0.25, 198),
        (hip_x - 12, 188 + bob * 0.5),
    ], fill=DS_SURCOAT_MID + (255,))
    d.line([(hip_x - 24, 126 + bob), (hip_x - 42 + flutter * 0.35, 162 + bob * 0.7),
            (hip_x - 66 + flutter, 222)], fill=DS_SURCOAT_LIGHT + (255,), width=3)

    # Main Torso — Sculpted Silver-Blue Heraldic Surcoat leaning gently forward
    sh_x, sh_y = 158, 118 + bob
    d.polygon([
        (sh_x - 28, sh_y + 4),
        (sh_x + 22, sh_y - 2),
        (sh_x + 36, sh_y + 30),
        (hip_x + 34, hip_y + 4),
        (hip_x - 20, hip_y + 10),
        (sh_x - 32, sh_y + 42),
    ], fill=DS_SURCOAT_MID + (255,))
    # Rich dark shadow side behind shoulder
    d.polygon([
        (sh_x - 28, sh_y + 4), (sh_x - 6, sh_y + 24),
        (hip_x - 4, hip_y + 8), (hip_x - 20, hip_y + 10), (sh_x - 32, sh_y + 42),
    ], fill=DS_SURCOAT_DARK + (255,))
    # Warm sunlit / firelit right breastplate & heraldic surcoat panel
    chest_lit = E.lerp_rgb((96, 146, 212), DS_FIRE_AMBER, fire_mix * 0.34)
    d.polygon([
        (sh_x + 8, sh_y + 2), (sh_x + 22, sh_y - 2),
        (sh_x + 36, sh_y + 30), (sh_x + 24, sh_y + 52), (sh_x + 10, sh_y + 42),
    ], fill=(*chest_lit, 255))
    # Subtle heraldic gold trim stripe
    d.line([(sh_x + 20, sh_y + 16), (hip_x + 22, hip_y + 2)], fill=(230, 224, 212, 255), width=3)
    # Leather belt & brass buckle
    d.line([(hip_x - 22, hip_y - 7), (hip_x + 30, hip_y - 10)], fill=(92, 54, 34, 255), width=7)
    d.rectangle([hip_x + 6, hip_y - 14, hip_x + 18, hip_y - 4], fill=(236, 188, 92, 255))
    # Chainmail skirt peeking below surcoat
    d.polygon([
        (hip_x - 16, hip_y + 6), (hip_x + 28, hip_y + 2),
        (hip_x + 26, hip_y + 16), (hip_x - 18, hip_y + 18),
    ], fill=(104, 114, 134, 255))

    # Gorget & draped blue shoulder mantle scarf
    d.ellipse([sh_x - 22, sh_y - 8, sh_x + 26, sh_y + 18], fill=DS_SURCOAT_LIGHT + (255,))
    d.ellipse([sh_x - 18, sh_y - 4, sh_x + 22, sh_y + 14], fill=DS_STEEL_MID + (255,))

    # Iconic Rounded Sallet / Fluted Astora Elite Knight Helm!
    hx, hy = sh_x + 8, sh_y - 25 + head_tilt * 0.4
    # Swept rounded dome + back sallet tail (seamless silhouette!)
    d.polygon([
        (hx - 28, hy + 18), (hx - 25, hy - 8), (hx - 14, hy - 26),
        (hx + 4, hy - 30), (hx + 18, hy - 22), (hx + 24, hy - 10),
        (hx + 31, hy - 1 + head_tilt),      # iconic sharp visor beak!
        (hx + 23, hy + 13 + head_tilt * 0.8),
        (hx + 4, hy + 20), (hx - 14, hy + 18),
    ], fill=DS_STEEL_DARK + (255,))
    # Solid curved upper steel skull volume
    d.ellipse([hx - 23, hy - 29, hx + 20, hy + 12], fill=DS_STEEL_MID + (255,))
    # Cool moonlight top-back dome rim
    d.arc([hx - 23, hy - 29, hx + 20, hy + 12], start=155, end=335, fill=DS_STEEL_LIGHT + (255,), width=4)
    # Warm fire-kissed front visor face!
    helm_fire = E.lerp_rgb(DS_STEEL_LIGHT, DS_FIRE_GOLD, fire_mix * 0.56)
    d.polygon([
        (hx + 4, hy - 18), (hx + 22, hy - 11),
        (hx + 31, hy - 1 + head_tilt),
        (hx + 23, hy + 13 + head_tilt * 0.8), (hx + 6, hy + 13),
    ], fill=(*helm_fire, 255))
    # Crisp dark horizontal eye slit (no blowout!)
    d.line([(hx + 4, hy - 6 + head_tilt * 0.5), (hx + 27, hy - 2 + head_tilt * 0.9)], fill=(12, 14, 22, 255), width=4)
    if heal_glow > 0.2:
        eye_c = E.lerp_rgb((255, 178, 72), DS_FIRE_WHITE, heal_glow)
        d.line([(hx + 12, hy - 5 + head_tilt * 0.5), (hx + 22, hy - 3 + head_tilt * 0.8)], fill=(*eye_c, 255), width=2)
    # Swept rear sallet neck plate highlight
    d.line([(hx - 24, hy - 4), (hx - 28, hy + 17)], fill=DS_STEEL_LIGHT + (255,), width=3)

    # Prominent Rounded Layered Fluted Pauldron (near shoulder)
    px, py = sh_x - 4, sh_y + 13
    d.ellipse([px - 24, py - 15, px + 20, py + 19], fill=DS_STEEL_MID + (255,))
    d.ellipse([px - 18, py - 11, px + 14, py + 8], fill=DS_STEEL_LIGHT + (255,))
    d.arc([px - 24, py - 14, px + 20, py + 20], start=10, end=170, fill=DS_STEEL_DARK + (255,), width=3)
    d.arc([px - 22, py - 13, px + 19, py + 21], start=280, end=75, fill=(*helm_fire, 255), width=3)

    # Articulated Gauntleted Arm raising the Estus Flask
    sh_pivot = (px - 1, py + 12)
    elbow_rest = (sh_pivot[0] + 24, sh_pivot[1] + 34)
    elbow_drink = (sh_pivot[0] + 36, sh_pivot[1] + 10)
    elbow = _lerp_pt(elbow_rest, elbow_drink, drink_amt)

    hand_rest = (hip_x + 56, hip_y - 16)
    hand_drink = (hx + 44, hy + 8 + head_tilt)
    hand = _lerp_pt(hand_rest, hand_drink, drink_amt)

    d.line([sh_pivot, elbow], fill=DS_SURCOAT_MID + (255,), width=14)
    d.line([(sh_pivot[0] + 3, sh_pivot[1] - 3), (elbow[0] + 3, elbow[1] - 3)], fill=DS_STEEL_LIGHT + (255,), width=4)
    d.ellipse([elbow[0] - 8, elbow[1] - 8, elbow[0] + 8, elbow[1] + 8], fill=DS_STEEL_MID + (255,))
    d.line([elbow, hand], fill=DS_STEEL_DARK + (255,), width=12)
    d.line([(elbow[0], elbow[1] - 3), (hand[0], hand[1] - 3)], fill=(*helm_fire, 255), width=4)

    # Glowing Golden-Orange Estus Flask — crisp glass pear shape + pouring light!
    ang = E.lerp(-0.15, -1.05, drink_amt)
    cos_a, sin_a = math.cos(ang), math.sin(ang)

    def _rot(lx: float, ly: float) -> tuple[float, float]:
        return (hand[0] + lx * cos_a - ly * sin_a, hand[1] + lx * sin_a + ly * cos_a)

    bulb_c = _rot(6, 2)
    neck_top = _rot(6, -15)
    flask_core = E.lerp_rgb(DS_FIRE_GOLD, DS_FIRE_WHITE, 0.25 + 0.55 * heal_glow)
    flask_outer = E.lerp_rgb(DS_FIRE_AMBER, DS_FIRE_GOLD, 0.3 + 0.45 * heal_glow)
    d.ellipse([bulb_c[0] - 11, bulb_c[1] - 11, bulb_c[0] + 11, bulb_c[1] + 11], fill=(*flask_outer, 255))
    d.ellipse([bulb_c[0] - 6, bulb_c[1] - 6, bulb_c[0] + 6, bulb_c[1] + 6], fill=(*flask_core, 255))
    d.line([_rot(6, -6), neck_top], fill=(228, 180, 92, 255), width=6)
    d.line([_rot(3, -15), _rot(9, -15)], fill=(255, 224, 134, 255), width=3)

    if drink_amt > 0.72:
        p_alpha = (drink_amt - 0.72) / 0.28
        d.line([neck_top, (hx + 27, hy + 2 + head_tilt)], fill=(*E.lerp_rgb(DS_FIRE_GOLD, DS_FIRE_WHITE, 0.5 * p_alpha), 255), width=3)

    d.ellipse([hand[0] - 7, hand[1] - 6, hand[0] + 8, hand[1] + 7], fill=DS_STEEL_MID + (255,))
    d.arc([hand[0] - 7, hand[1] - 6, hand[0] + 8, hand[1] + 7], start=270, end=80, fill=(*helm_fire, 255), width=2)

    return bulb_c


def _draw_hp_bar_hud(
    c: E.AsciiCanvas,
    hp_frac: float,
    estus_pulse: float,
    reset_fade: float,
    estus_charges: int,
) -> None:
    """Crisp authentic thin Dark Souls red HP bar at top-left that smoothly refills & pulses gold."""
    x0, y0 = 5, 3
    bar_w = 34
    filled = int(round(E.clamp01(hp_frac) * bar_w))

    # Minimal brass-iron end-caps label
    lbl_col = E.lerp_rgb((176, 152, 118), DS_FIRE_GOLD, estus_pulse * 0.8)
    c.put_text(x0, y0, "HP", lbl_col, glow=0.18 + 0.35 * estus_pulse)

    bx = x0 + 3
    frame_c = E.lerp_rgb((118, 100, 76), DS_FIRE_GOLD, estus_pulse * 0.7)
    c.set_cell(bx - 1, y0, "[", frame_c, glow=0.2)
    c.set_cell(bx + bar_w, y0, "]", frame_c, glow=0.2)

    for i in range(bar_w):
        cx = bx + i
        if i < filled:
            u = i / max(1, bar_w - 1)
            base_r = E.lerp_rgb((148, 22, 34), (218, 38, 44), u * 0.75 + 0.25)
            # Leading refill wave shimmer & golden pulse
            edge_glow = max(0.0, 1.0 - abs(i - filled + 1) / 3.5) * estus_pulse
            col = E.lerp_rgb(base_r, DS_FIRE_GOLD, min(1.0, estus_pulse * 0.58 + edge_glow * 0.6))
            if edge_glow > 0.45:
                col = E.lerp_rgb(col, DS_FIRE_WHITE, 0.55)
            col = E.lerp_rgb(col, (56, 22, 26), reset_fade * 0.65)
            c.set_cell(cx, y0, "=", col, bg=(42, 10, 14), glow=0.28 + 0.6 * estus_pulse + 0.3 * edge_glow)
        else:
            c.set_cell(cx, y0, "-", (46, 24, 28), bg=(14, 10, 14), glow=0.0)

    # Subtle Estus flask charge pip right underneath
    pip_col = E.lerp_rgb((186, 128, 52), DS_FIRE_GOLD, estus_pulse * 0.8)
    c.put_text(x0, y0 + 1, f"ESTUS x{estus_charges}", E.scale_rgb(pip_col, 0.85), glow=0.14 + 0.25 * estus_pulse)

    # Crisp golden '+ESTUS' popup beside bar during healing surge
    if estus_pulse > 0.12:
        pc = E.lerp_rgb(DS_FIRE_AMBER, DS_FIRE_WHITE, min(1.0, estus_pulse * 0.75))
        c.put_text(bx + bar_w + 2, y0, "+ESTUS", pc, glow=0.55 * estus_pulse)


def build_elite_knight_estus() -> tuple[list[Image.Image], E.AsciiCanvas, list[int]]:
    n_frames = 32
    frames: list[Image.Image] = []
    durs: list[int] = []
    keyframe: E.AsciiCanvas | None = None

    # Deterministic swirling healing particle definitions
    rng = random.Random(1009)
    heals = [
        (rng.uniform(0, TAU), rng.uniform(0.65, 1.3), rng.uniform(5.0, 12.0), rng.uniform(0.0, 1.0))
        for _ in range(34)
    ]
    embers = [
        (rng.uniform(-16, 18), rng.uniform(0.0, 1.0), rng.uniform(0.7, 1.4), rng.uniform(0, TAU))
        for _ in range(26)
    ]

    for i in range(n_frames):
        t = i / n_frames
        # Smooth drink envelope: rest (0..4) -> lift (5..10) -> sip/heal (11..19) -> lower (20..26) -> calm (27..31)
        if i <= 4:
            drink = 0.0
        elif i <= 10:
            drink = _smoothstep(4.0, 10.5, float(i))
        elif i <= 19:
            drink = 1.0 - 0.04 * math.sin((i - 10) * 0.7)
        elif i <= 26:
            drink = 1.0 - _smoothstep(19.0, 26.5, float(i))
        else:
            drink = 0.0

        # Golden heal surge curve
        if 10 <= i <= 23:
            heal = math.sin(_smoothstep(10.0, 23.0, float(i)) * math.pi) ** 0.75
        else:
            heal = 0.0

        # HP bar refills 0.44 -> 1.00 during heal, holds bright, gently fades/resets on 28..31
        if i < 11:
            hp = 0.44
            reset_fade = 0.0
            charges = 4
        elif i <= 19:
            hp = E.lerp(0.44, 1.0, _smoothstep(11.0, 19.0, float(i)))
            reset_fade = 0.0
            charges = 3 if i >= 13 else 4
        elif i <= 27:
            hp = 1.0
            reset_fade = 0.0
            charges = 3
        else:
            u = (i - 27) / 4.0
            reset_fade = math.sin(u * math.pi)
            hp = E.lerp(1.0, 0.44, _smoothstep(27.5, 31.0, float(i)))
            charges = 4 if i >= 30 else 3

        # Organic bonfire flicker (seamless loop)
        fire_lvl = 0.78 + 0.14 * math.sin(t * TAU * 3.0) + 0.08 * math.sin(t * TAU * 5.0 + 1.1)

        # Background sky canvas: quiet indigo-slate night outside the ruined archway
        c = _new_canvas((11, 12, 22))
        c.fill_gradient_v((9, 10, 20), (22, 18, 28), 0, 29)
        c.fill_gradient_v((20, 16, 22), (14, 12, 18), 29, ROWS)
        c.add_stars(i, count=22, color=(154, 174, 212), max_y=16, seed=11)

        # Draw ruins, bonfire & coiled sword, and Elite Knight on square-pixel raster
        img, d = _new_layer()
        _draw_ruins_bg_estus(d, fire_lvl, t)
        _draw_bonfire_and_sword(d, cx=304, base_y=236, t_norm=t, fire_lvl=fire_lvl)
        flask_x, flask_y = _draw_elite_knight(d, t_norm=t, drink_amt=drink, heal_glow=heal, fire_lvl=fire_lvl)

        c.composite_raster_ascii(
            img,
            ramp=E.RAMP_SIMPLE,
            edge_chars=True,
            edge_thresh=0.40,
            lum_floor=0.04,
            glow_thresh=0.60,
            glow_scale=0.52,
            bg_mix=0.44,
        )

        # Warm ambient bonfire glow + soft healing aura (restrained so helm & sword stay crisp!)
        bx_cell, by_cell = 304 / 4.0, 212 / (4.0 * ASP)
        c.add_glow_radial(bx_cell, by_cell, 22.0 + 4.0 * fire_lvl, DS_FIRE_AMBER, strength=0.38 * fire_lvl, tint_bg=0.18, falloff=2.0)
        c.add_glow_radial(bx_cell, by_cell - 1.2, 9.5, DS_FIRE_GOLD, strength=0.40 * fire_lvl, tint_bg=0.10, falloff=1.8)

        fx_cell, fy_cell = flask_x / 4.0, flask_y / (4.0 * ASP)
        c.add_glow_radial(fx_cell, fy_cell, 7.5 + 7.5 * heal, DS_FIRE_GOLD, strength=0.28 + 0.30 * heal, tint_bg=0.10 + 0.08 * heal, falloff=2.2)
        if heal > 0.08:
            c.add_glow_radial(40.0, 21.0, 18.0, DS_FIRE_AMBER, strength=0.24 * heal, tint_bg=0.08, falloff=2.2)

        # Gentle drifting bonfire embers rising continuously
        for ex_off, base_u, spd, ph in embers:
            u = (base_u + t * spd) % 1.0
            ey = 30.0 - u * 22.0
            ex = bx_cell + ex_off * 0.45 + math.sin(u * 5.0 + ph + t * TAU) * 2.2
            fade = (1.0 - u) ** 0.75
            col = E.lerp_rgb(DS_FIRE_ORANGE, DS_FIRE_WHITE, (1.0 - u) * 0.65)
            ch = "*" if fade > 0.7 else ("'" if fade > 0.4 else ".")
            if c.in_bounds(int(ex), int(ey)):
                c.set_cell(int(ex), int(ey), ch, E.scale_rgb(col, fade * 0.95), glow=0.42 * fade)

        # Radiant healing golden particles spiraling upward around the Elite Knight!
        if heal > 0.06:
            knight_cx = 39.5
            for ph0, spd, rad_x, start_u in heals:
                u = (start_u + t * 1.8 * spd) % 1.0
                ang = ph0 + u * TAU * 1.4
                px = knight_cx + math.cos(ang) * rad_x
                py = 31.0 - u * 23.5
                vis = math.sin(u * math.pi) * heal
                if vis < 0.18:
                    continue
                depth = 0.5 + 0.5 * math.sin(ang)
                col = E.lerp_rgb(DS_FIRE_AMBER, DS_FIRE_WHITE, 0.35 + 0.6 * depth)
                ch = "+" if vis > 0.72 and depth > 0.5 else ("*" if vis > 0.48 else (":" if depth < 0.35 else "."))
                c.set_cell(int(round(px)), int(round(py)), ch, E.scale_rgb(col, 0.55 + 0.45 * vis), glow=0.58 * vis)

        # Minimal top-left HP bar & subtle Gothic border
        _draw_hp_bar_hud(c, hp, estus_pulse=heal, reset_fade=reset_fade, estus_charges=charges)
        _draw_gothic_border(
            c,
            color=(108, 90, 66),
            accent=(178, 146, 98),
            caption="ASTORA  -  ESTUS FLASK",
            caption_color=E.lerp_rgb((184, 152, 102), DS_FIRE_WHITE, heal * 0.35),
            glow=0.14,
            caption_glow=0.22 + 0.2 * heal,
        )

        # Keep peak Estus healing frame as crisp .txt keyframe
        if i == 16:
            keyframe = c.copy()

        frames.append(E.render_canvas(
            c,
            font_size=FONT_SIZE,
            scanlines=0.09,
            bloom_strength=0.54,
            bloom_radius=8.0,
            chromatic=0,
            vignette=0.28,
            grain=0.0,
            frame_seed=i,
        ))
        # Snappy varied timing totaling ~3000ms
        durs.append(120 if i in (15, 16, 17) else (105 if i in (0, 1, 30, 31) else 88))

    assert keyframe is not None
    return frames, keyframe, durs


# ---------------------------------------------------------------------------
# PIECE 10: 10_mimic_chest — "The Mimic Chest"
# ---------------------------------------------------------------------------
def _draw_dungeon_alcove(d: ImageDraw.ImageDraw, torch_lvl: float, danger_flash: float, t_norm: float) -> None:
    """Dark vaulted stone dungeon alcove with flickering wall torch on the left."""
    # Deep back alcove wall
    d.rectangle([0, 0, 416, 232], fill=(15, 15, 22, 255))
    # Vaulted arch framing recess behind chest
    d.ellipse([66, 10, 352, 340], fill=(22, 20, 28, 255))
    d.arc([58, 4, 360, 348], start=182, end=358, fill=(46, 40, 48, 255), width=16)

    # Stone block ashlar grid with dramatic left-torch vs right-shadow chiaroscuro
    tx, ty = 52, 102
    for row in range(0, 11):
        y0 = row * 22
        off = (row % 2) * 26
        for x0 in range(-off, 420, 52):
            bx0, bx1 = x0 + 2, x0 + 49
            by0, by1 = y0 + 2, y0 + 20
            mx = (bx0 + bx1) * 0.5
            my = (by0 + by1) * 0.5
            # Skip deep rear niche center slightly darker
            in_niche = 78 < mx < 338 and my > 22
            dist = math.hypot((mx - tx) * 0.85, (my - ty) * 1.15)
            lit = max(0.0, 1.0 - dist / 280.0) ** 1.75 * torch_lvl
            shade = 0.72 if in_niche else 1.0
            base = (int(24 * shade), int(24 * shade), int(34 * shade))
            col = E.lerp_rgb(base, (152, 86, 40), lit * 0.82)
            if danger_flash > 0.0:
                col = E.lerp_rgb(col, (124, 24, 28), danger_flash * 0.25 * (0.4 + 0.6 * (1.0 if in_niche else 0.3)))
            d.rectangle([bx0, by0, bx1, by1], fill=(*col, 255))
            if lit > 0.14:
                rim = E.lerp_rgb((54, 46, 54), (228, 138, 56), lit * 0.85)
                d.line([(bx0, by0 + 1), (bx1, by0 + 1)], fill=(*rim, 255), width=2)

    # Dungeon flagstones below (y=220..285)
    d.rectangle([0, 220, 416, 285], fill=(14, 14, 20, 255))
    for r_i, (fy0, fy1, step) in enumerate([(220, 238, 46), (239, 260, 60), (261, 285, 76)]):
        off = (r_i % 2) * (step // 2)
        for sx in range(-off, 420, step):
            mx = sx + step * 0.5
            my = (fy0 + fy1) * 0.5
            dist = math.hypot((mx - tx) * 0.78, (my - ty) * 1.45)
            lit = max(0.0, 1.0 - dist / 335.0) ** 1.65 * torch_lvl
            col = E.lerp_rgb((24, 24, 32), (138, 78, 38), lit * 0.75)
            d.rectangle([sx + 2, fy0 + 1, sx + step - 2, fy1 - 1], fill=(*col, 255))
            if lit > 0.1:
                d.line([(sx + 2, fy0 + 2), (sx + step - 2, fy0 + 2)], fill=(*E.lerp_rgb((50, 42, 48), (218, 138, 62), lit * 0.7), 255), width=2)

    # Wall Torch Sconce mounted on left wall (x=52, y=102)
    ph = t_norm * TAU
    d.rectangle([38, 126, 48, 146], fill=(56, 52, 60, 255))
    d.line([(43, 136), (52, 114)], fill=(78, 62, 54, 255), width=6)
    d.polygon([(46, 116), (58, 116), (55, 102), (49, 102)], fill=(116, 86, 58, 255))
    sw = math.sin(ph * 3.0) * 3.5
    d.polygon([(45, 104), (52 + sw, 72 - 5 * torch_lvl), (59, 104)], fill=(238, 86, 22, 255))
    d.polygon([(48, 103), (52 + sw * 0.7, 81 - 3 * torch_lvl), (56, 103)], fill=(255, 194, 62, 255))
    d.polygon([(50, 102), (52 + sw * 0.4, 90), (54, 102)], fill=(255, 248, 206, 255))


def _draw_mimic_chain_forward(d: ImageDraw.ImageDraw, shake_x: float, torch_lvl: float) -> None:
    """
    ICONIC DARK SOULS TELL: Heavy iron chain attached to the RIGHT side of the chest,
    curving STRAIGHT FORWARD toward the viewer (NOT curled safely backward!).
    """
    anchor = (274 + shake_x, 224)
    d.ellipse([anchor[0] - 6, anchor[1] - 6, anchor[0] + 7, anchor[1] + 7], fill=(162, 168, 184, 255))

    links = [
        (281, 227, 8, 5),
        (290, 232, 9, 5),
        (298, 239, 10, 6),
        (305, 246, 11, 7),
        (311, 255, 13, 8),
        (316, 265, 15, 9),
    ]
    for idx, (lx, ly, rw, rh) in enumerate(links):
        lx += shake_x * 0.25
        d.ellipse([lx - rw, ly - rh + 4, lx + rw, ly + rh + 4], fill=(8, 6, 10, 220))
        bright = 0.65 + 0.07 * idx
        ring_c = E.lerp_rgb((118, 122, 140), (232, 226, 218), bright * (0.72 + 0.28 * torch_lvl))
        d.ellipse([lx - rw, ly - rh, lx + rw, ly + rh], outline=(*ring_c, 255), width=5)
        hi = E.lerp_rgb(ring_c, (255, 242, 210), 0.55)
        d.arc([lx - rw + 1, ly - rh + 1, lx + rw - 1, ly + rh - 1], start=190, end=335, fill=(*hi, 255), width=2)


def _draw_mimic_chest(
    d: ImageDraw.ImageDraw,
    open_amt: float,
    squash_y: float,
    shake_x: float,
    shake_y: float,
    arm_ext: float,
    tongue_ext: float,
    chomp: float,
    torch_lvl: float,
    t_norm: float,
) -> None:
    """Iron-banded wooden treasure chest transforming into the nightmarish Dark Souls Mimic."""
    ph = t_norm * TAU
    cx = 200 + shake_x
    base_y = 248 + shake_y
    box_w = 136
    box_h = 66 * squash_y
    x0, x1 = cx - box_w * 0.5, cx + box_w * 0.5
    by_top = base_y - box_h
    side_dx = 28

    # Ground cast shadow
    d.polygon([
        (x0 - 12, base_y + 4), (x1 + side_dx + 14, base_y + 4),
        (x1 + side_dx + 24, base_y + 15), (x0 - 2, base_y + 15),
    ], fill=(6, 5, 8, 230))

    # --- BACK OPEN LID (flung wide upward revealing cavernous maw!) ---
    if open_amt > 0.04:
        lid_h = E.lerp(46, 98, open_amt)
        ly0 = by_top - lid_h
        lx0, lx1 = x0 - 8 - 6 * open_amt, x1 + 10 + 6 * open_amt
        # Outer curved wooden hood
        d.polygon([
            (lx0, by_top + 6), (lx0 + 10, ly0 + 14), (cx - 24, ly0 - 2),
            (cx, ly0 - 8), (cx + 24, ly0 - 2), (lx1 - 8, ly0 + 14),
            (lx1 + side_dx * 0.55, by_top - 4), (x1 + side_dx, by_top + 2),
        ], fill=(74, 44, 28, 255))
        # Pitch-black cavernous upper maw backdrop so white fangs & eyes SCREAM!
        d.polygon([
            (lx0 + 8, by_top + 6), (lx0 + 16, ly0 + 22), (cx, ly0 + 8),
            (lx1 - 14, ly0 + 22), (lx1 - 6, by_top + 6),
        ], fill=(6, 3, 6, 255))
        # Crisp forged iron lid rim
        d.line([(lx0 + 10, ly0 + 14), (cx, ly0 - 8), (lx1 - 8, ly0 + 14)], fill=(176, 166, 158, 255), width=5)

        # Wide crazed GLOWING EYES peering from upper-inner darkness!
        if open_amt > 0.22:
            eye_a = _smoothstep(0.22, 0.62, open_amt)
            eye_y = ly0 + 34 + chomp * 4
            eye_col = E.lerp_rgb((255, 96, 24), (255, 224, 92), eye_a)
            for sx in (-1, 1):
                ex = cx + sx * 27
                d.ellipse([ex - 13, eye_y - 9, ex + 13, eye_y + 9], fill=(*eye_col, 255))
                d.ellipse([ex - 6, eye_y - 6, ex + 6, eye_y + 6], fill=(255, 252, 226, 255))
                d.ellipse([ex - 2, eye_y - 3, ex + 2, eye_y + 3], fill=(16, 4, 6, 255))

        # UPPER ROW OF JAGGED PURE-WHITE FANGS!
        if open_amt > 0.18:
            num_t = 9
            jaw_drop = chomp * 14
            for k in range(num_t):
                u = k / (num_t - 1)
                tx_f = E.lerp(x0 + 6, x1 - 6, u)
                arch = -math.sin(u * math.pi) * 14
                ty_base = ly0 + 48 + arch * 0.35 + jaw_drop * 0.5
                tlen = 28 + (k % 2) * 10 + 7 * math.sin(u * math.pi)
                w_tooth = 6 if k in (1, 2, 6, 7) else 5
                tc = (252, 248, 238) if k % 2 == 0 else (232, 222, 206)
                d.polygon([
                    (tx_f - w_tooth, ty_base),
                    (tx_f + (u - 0.5) * 4, ty_base + tlen),
                    (tx_f + w_tooth, ty_base),
                ], fill=(*tc, 255))

    # --- GAPING BLACK LOWER MAW & PALE CLAW-ARMS ---
    if open_amt > 0.06:
        d.polygon([
            (x0 + 4, by_top + 4), (x1 - 4, by_top + 4),
            (x1 + side_dx - 6, by_top - 10), (x0 + 18, by_top - 12),
        ], fill=(8, 2, 5, 255))
        d.rectangle([x0 + 10, by_top - 2, x1 - 10, by_top + 10], fill=(116, 16, 30, 255))

        # Spindly PALE BONE-IVORY CLAW-ARMS lunging wide UPWARD!
        if arm_ext > 0.05:
            for side in (-1, 1):
                root = (cx + side * 48, by_top + 6)
                elb = (
                    cx + side * E.lerp(60, 102, arm_ext) + math.sin(ph * 4.0 + side) * 4,
                    by_top - E.lerp(14, 38, arm_ext),
                )
                wrist = (
                    cx + side * E.lerp(72, 118, arm_ext) + math.sin(ph * 5.0 + side) * 5,
                    by_top - E.lerp(42, 108, arm_ext),
                )
                skin_base = (212, 202, 192)
                skin_hi = (248, 244, 236)
                skin_sh = (126, 112, 112)
                d.line([root, elb], fill=(*skin_sh, 255), width=11)
                d.line([(root[0] - side * 2, root[1]), (elb[0] - side * 2, elb[1])], fill=(*skin_base, 255), width=7)
                d.ellipse([elb[0] - 6, elb[1] - 6, elb[0] + 6, elb[1] + 6], fill=(*skin_hi, 255))
                d.line([elb, wrist], fill=(*skin_sh, 255), width=10)
                d.line([(elb[0] - side * 2, elb[1]), (wrist[0] - side * 2, wrist[1])], fill=(*skin_hi, 255), width=6)
                d.ellipse([wrist[0] - 8, wrist[1] - 7, wrist[0] + 8, wrist[1] + 7], fill=(*skin_base, 255))
                finger_angs = [-1.25, -0.55, 0.15, 0.85] if side == -1 else [-0.85, -0.15, 0.55, 1.25]
                for fi, fa in enumerate(finger_angs):
                    flen = 24 + (fi in (1, 2)) * 9
                    base_ang = -math.pi * 0.5 + fa * 0.65
                    kn = (wrist[0] + math.cos(base_ang) * flen * 0.58, wrist[1] + math.sin(base_ang) * flen * 0.58)
                    tip = (kn[0] + math.cos(base_ang + side * 0.45) * flen * 0.56, kn[1] + math.sin(base_ang + side * 0.45) * flen * 0.56)
                    d.line([wrist, kn, tip], fill=(*skin_hi, 255), width=4)
                    d.line([kn, tip], fill=(255, 232, 224, 255), width=2)

        # LOWER ROW OF JAGGED WHITE FANGS rising upward!
        num_b = 8
        for k in range(num_b):
            u = k / (num_b - 1)
            tx_f = E.lerp(x0 + 10, x1 - 10, u)
            ty_base = by_top + 9 - chomp * 8
            tlen = 22 + ((k + 1) % 2) * 9 + 5 * math.sin(u * math.pi)
            d.polygon([
                (tx_f - 5, ty_base),
                (tx_f - (u - 0.5) * 3, ty_base - tlen),
                (tx_f + 5, ty_base),
            ], fill=(250, 246, 234, 255))

    # --- MAIN LOWER WOODEN CHEST BOX ---
    wood_front = E.lerp_rgb((118, 66, 36), (178, 106, 54), 0.35 + 0.45 * torch_lvl)
    wood_dark = (64, 36, 20)
    wood_side = (58, 34, 22)
    iron_c = E.lerp_rgb((96, 98, 110), (186, 178, 170), 0.48 * torch_lvl)
    iron_hi = E.lerp_rgb((148, 144, 148), (242, 212, 168), 0.55 * torch_lvl)

    d.rectangle([x0, by_top, x1, base_y], fill=(*wood_front, 255))
    for py in (by_top + box_h * 0.34, by_top + box_h * 0.67):
        d.line([(x0 + 4, py), (x1 - 4, py)], fill=(*wood_dark, 255), width=3)
    d.polygon([
        (x1, by_top), (x1 + side_dx, by_top - 12),
        (x1 + side_dx, base_y - 12), (x1, base_y),
    ], fill=(*wood_side, 255))
    d.rectangle([x0, by_top, x0 + 13, base_y], fill=(*iron_c, 255))
    d.rectangle([x1 - 13, by_top, x1, base_y], fill=(*iron_c, 255))
    d.rectangle([x0, base_y - 10, x1, base_y], fill=(*iron_c, 255))
    d.rectangle([x0, by_top, x1, by_top + 9], fill=(*iron_c, 255))
    d.line([(x1, by_top + 3), (x1 + side_dx, by_top - 9)], fill=(*iron_c, 255), width=6)
    d.line([(x1, base_y - 5), (x1 + side_dx, base_y - 17)], fill=(*iron_c, 255), width=6)
    d.line([(x1 + side_dx - 3, by_top - 12), (x1 + side_dx - 3, base_y - 12)], fill=(*iron_c, 255), width=6)
    d.line([(x0 + 1, by_top), (x0 + 1, base_y)], fill=(*iron_hi, 255), width=3)
    for ry in (by_top + 18, by_top + box_h * 0.55, base_y - 16):
        d.ellipse([x0 + 4, ry - 2, x0 + 8, ry + 2], fill=(*iron_hi, 255))
        d.ellipse([x1 - 8, ry - 2, x1 - 4, ry + 2], fill=(*iron_hi, 255))
    d.rectangle([cx - 14, by_top + 4, cx + 14, by_top + 28], fill=(156, 140, 122, 255))
    d.rectangle([cx - 12, by_top + 6, cx + 12, by_top + 26], fill=(98, 88, 80, 255))
    d.ellipse([cx - 3, by_top + 11, cx + 3, by_top + 17], fill=(16, 12, 16, 255))
    d.polygon([(cx - 2, by_top + 16), (cx + 2, by_top + 16), (cx + 3, by_top + 23), (cx - 3, by_top + 23)], fill=(16, 12, 16, 255))

    # --- LONG CURLING BRIGHT CRIMSON TONGUE sweeping boldly forward & right! ---
    if tongue_ext > 0.05:
        lash = math.sin(ph * 4.0) * 11.0 * tongue_ext
        pts_t = []
        steps = 20
        for s in range(steps + 1):
            u = s / steps
            px = cx + math.sin(u * 4.5 - 0.5) * 24.0 * u * tongue_ext + lash * (u ** 1.3) + 22.0 * u * tongue_ext
            py = by_top + 4 + u * (84.0 * tongue_ext) - math.sin(u * math.pi) * 20.0 * (1.0 - 0.45 * tongue_ext)
            pts_t.append((px, py))
        for s in range(len(pts_t) - 1):
            u = s / steps
            thick = max(4, int(round(E.lerp(22, 7, u))))
            d.line([pts_t[s], pts_t[s + 1]], fill=(224, 24, 58, 255), width=thick)
            col_hi = E.lerp_rgb((255, 76, 102), (255, 208, 212), 0.4 + 0.45 * (1.0 - u))
            d.line([(pts_t[s][0] - 1, pts_t[s][1] - 2), (pts_t[s + 1][0] - 1, pts_t[s + 1][1] - 2)], fill=(*col_hi, 255), width=max(2, thick // 2))

    # --- CLOSED / CRACKING BARREL-VAULT LID (smoothly arched dome!) ---
    if open_amt <= 0.06:
        crack = open_amt * 28.0
        ly_bot = by_top - crack
        ly_top = ly_bot - 40
        if crack > 0.5:
            d.rectangle([x0 + 6, ly_bot - 2, x1 - 6, by_top + 3], fill=(10, 4, 8, 255))
            d.line([(cx - 22, ly_bot + 1), (cx - 14, ly_bot + 1)], fill=(255, 168, 54, 255), width=2)
            d.line([(cx + 14, ly_bot + 1), (cx + 22, ly_bot + 1)], fill=(255, 168, 54, 255), width=2)
        # Smooth barrel-arch wood lid
        d.chord([x0 - 2, ly_top - 16, x1 + 2, ly_bot + 38], start=180, end=360, fill=(*E.lerp_rgb(wood_front, (194, 118, 62), 0.38 * torch_lvl), 255))
        d.rectangle([x0, ly_top + 14, x1, ly_bot], fill=(*E.lerp_rgb(wood_front, (186, 112, 58), 0.38 * torch_lvl), 255))
        # Curved top barrel ridge depth
        d.polygon([
            (x0 + 18, ly_top - 8), (x0 + 42, ly_top - 16),
            (x1 + side_dx - 10, ly_top - 16), (x1 - 12, ly_top - 6),
        ], fill=(*E.lerp_rgb((96, 56, 32), (178, 112, 60), 0.5 * torch_lvl), 255))
        d.polygon([
            (x1, ly_bot), (x1, ly_top + 12), (x1 + side_dx - 10, ly_top - 16),
            (x1 + side_dx, ly_top + 4), (x1 + side_dx, ly_bot - 12),
        ], fill=(*wood_side, 255))
        # Iron lid straps, rivets & latch
        d.rectangle([x0, ly_top + 8, x0 + 13, ly_bot], fill=(*iron_c, 255))
        d.rectangle([x1 - 13, ly_top + 8, x1, ly_bot], fill=(*iron_c, 255))
        d.line([(x0 + 2, ly_bot - 3), (x1, ly_bot - 3)], fill=(*iron_c, 255), width=6)
        d.arc([x0 - 2, ly_top - 16, x1 + 2, ly_bot + 38], start=192, end=348, fill=(*iron_hi, 255), width=3)
        d.rectangle([cx - 10, ly_bot - 10, cx + 10, ly_bot + 6], fill=(168, 152, 130, 255))

    _draw_mimic_chain_forward(d, shake_x, torch_lvl)


def build_mimic_chest() -> tuple[list[Image.Image], E.AsciiCanvas, list[int]]:
    n_frames = 32
    frames: list[Image.Image] = []
    durs: list[int] = []
    keyframe: E.AsciiCanvas | None = None
    rng = random.Random(2010)
    dust = [(rng.uniform(-80, 90), rng.uniform(0.0, 1.0), rng.uniform(0.6, 1.2)) for _ in range(18)]

    for i in range(n_frames):
        t = i / n_frames
        torch_lvl = 0.80 + 0.14 * math.sin(t * TAU * 4.0) + 0.06 * math.cos(t * TAU * 7.0)

        # Animation timeline:
        # 0..3 quiet | 4..6 eerie breath creak | 7..9 anticipation squash
        # 10..11 VIOLENT SNAP OPEN! | 12..13 HIT-STOP | 14..23 lunge & chomp
        # 24..26 snap shut! | 27..31 uneasy settle
        open_amt = 0.0
        squash_y = 1.0
        arm_ext = 0.0
        tongue_ext = 0.0
        chomp = 0.0
        shake_x, shake_y = 0.0, 0.0
        alert = 0.0
        chrom = 0

        if 4 <= i <= 6:
            open_amt = 0.055 * math.sin((i - 3.5) / 3.0 * math.pi)
            squash_y = 1.03
        elif 7 <= i <= 9:
            u = (i - 6) / 3.0
            squash_y = 1.0 - 0.11 * u
            shake_x = (-1 if i % 2 == 0 else 1) * (1.8 * u)
        elif i == 10:
            open_amt = 0.72
            squash_y = 1.08
            arm_ext = 0.45
            tongue_ext = 0.35
            shake_x, shake_y = -6.0, -4.0
            alert = 1.0
            chrom = 3
        elif i == 11:
            open_amt = 1.0
            squash_y = 1.05
            arm_ext = 0.92
            tongue_ext = 0.88
            shake_x, shake_y = 7.0, -3.0
            alert = 1.0
            chrom = 3
        elif i in (12, 13):  # HIT-STOP freeze!
            open_amt = 1.0
            squash_y = 1.02
            arm_ext = 1.0
            tongue_ext = 1.0
            shake_x = -4.5 if i == 12 else 4.0
            shake_y = -2.0 if i == 12 else 1.5
            alert = 1.0
            chrom = 3
        elif 14 <= i <= 23:
            open_amt = 0.96
            arm_ext = 0.95 + 0.05 * math.sin((i - 14) * 0.9)
            tongue_ext = 0.92 - 0.12 * _smoothstep(19.0, 23.0, float(i))
            chomp = 0.5 + 0.5 * math.sin((i - 14) * 1.15) if 18 <= i <= 22 else 0.12
            shake_x = math.sin(i * 2.4) * 2.2
            alert = max(0.0, 1.0 - (i - 13) * 0.11)
            chrom = 2 if i == 14 else (1 if i in (15, 20) else 0)
        elif i == 24:
            open_amt = 0.62
            arm_ext = 0.42
            tongue_ext = 0.30
            shake_y = 2.0
        elif i == 25:
            open_amt = 0.18
            arm_ext = 0.08
            squash_y = 0.92
            shake_x, shake_y = 2.0, 4.0
        elif i == 26:  # SLAM SHUT thud!
            open_amt = 0.0
            squash_y = 0.90
            shake_x, shake_y = -4.0, 5.0
            chrom = 2
        elif 27 <= i <= 29:
            squash_y = 1.0 + 0.04 * math.sin((i - 26) * 2.0)
            shake_x = (1 if i % 2 else -1) * (30 - i) * 0.9

        c = _new_canvas((10, 10, 15))
        img, d = _new_layer()
        _draw_dungeon_alcove(d, torch_lvl, danger_flash=alert, t_norm=t)
        _draw_mimic_chest(
            d, open_amt, squash_y, shake_x, shake_y,
            arm_ext, tongue_ext, chomp, torch_lvl, t,
        )

        # Dust bursts billowing on slam-open / slam-shut!
        if i in (10, 11, 26, 27):
            p_alpha = 0.9 if i in (10, 26) else 0.45
            dc = E.lerp_rgb((82, 74, 70), (206, 174, 134), p_alpha)
            for dx_s in (-1, 1):
                px = 204 + dx_s * (86 if i in (10, 26) else 108)
                py = 242 - (8 if i in (10, 11) else 2)
                d.ellipse([px - 18, py - 9, px + 18, py + 7], fill=(*dc, 255))

        c.composite_raster_ascii(
            img,
            ramp=E.RAMP_SIMPLE,
            edge_chars=True,
            edge_thresh=0.38,
            lum_floor=0.04,
            glow_thresh=0.62,
            glow_scale=0.50,
            bg_mix=0.45,
        )

        # Warm flickering wall torch glow on left
        c.add_glow_radial(52 / 4.0, 96 / (4.0 * ASP), 24.0, DS_FIRE_AMBER, strength=0.44 * torch_lvl, tint_bg=0.20, falloff=1.9)
        c.add_glow_radial(52 / 4.0, 90 / (4.0 * ASP), 8.5, DS_FIRE_GOLD, strength=0.38 * torch_lvl, tint_bg=0.12, falloff=1.7)

        # Subtle eerie highlight glow along open mimic eyes & bright wet crimson tongue
        if open_amt > 0.35:
            c.add_glow_radial(50.0, 12.2, 10.0, (255, 86, 42), strength=0.28 * open_amt, tint_bg=0.10, falloff=2.0)
            c.add_glow_radial(54.0, 26.5, 11.0, (238, 32, 62), strength=0.32 * tongue_ext, tint_bg=0.10, falloff=2.0)

        # Crisp bold towering amber `!` shock symbol during violent surprise!
        if alert > 0.15:
            bang_c = DS_FIRE_WHITE if i in (10, 12) else DS_FIRE_GOLD
            bx = 85 + (1 if i % 2 == 0 else -1) * (1 if i <= 14 else 0)
            by = 4
            # Clean dark outline backdrop so `!` slices unmistakably over stone blocks
            c.fill_rect(bx - 3, by, bx + 3, by + 7, " ", bg=(18, 6, 6))
            for r_y in range(by, by + 5):
                c.put_text(bx - 1, r_y, "###" if r_y < by + 3 else "## ", E.lerp_rgb(DS_FIRE_AMBER, bang_c, 0.4 + 0.5 * (1.0 - (r_y - by) / 5.0)), glow=0.42 * alert)
            c.put_text(bx - 1, by + 6, "##", DS_FIRE_WHITE, glow=0.52 * alert)
            c.add_glow_radial(bx, by + 3.0, 8.5, DS_FIRE_AMBER, strength=0.32 * alert, tint_bg=0.12, falloff=2.0)

        # Subtle drifting dust motes inside torchlight beam
        for dx0, u0, sp in dust:
            u = (u0 + t * sp * 0.4) % 1.0
            mx = 24.0 + dx0 * 0.25 + math.sin(u * 4.0) * 2.0
            my = 28.0 - u * 18.0
            if 2 < mx < 98 and 3 < my < 34:
                c.set_cell(int(mx), int(my), ".", (158, 126, 88), glow=0.18)

        cap_col = DS_FIRE_AMBER if alert > 0.3 else (164, 134, 98)
        cap_txt = "SYMBOL OF AVARICE" if open_amt > 0.45 else "MIMIC CHEST"
        _draw_gothic_border(
            c,
            color=(104, 82, 62),
            accent=(188, 132, 68) if alert > 0.3 else (152, 124, 88),
            caption=cap_txt,
            caption_color=cap_col,
            glow=0.14,
            caption_glow=0.35 if alert > 0.3 else 0.18,
        )

        # Keyframe: iconic violent lunge peak!
        if i == 12:
            keyframe = c.copy()

        frames.append(E.render_canvas(
            c,
            font_size=FONT_SIZE,
            scanlines=0.10,
            bloom_strength=0.52,
            bloom_radius=7.5,
            chromatic=chrom,
            vignette=0.30,
            grain=0.0,
            frame_seed=i,
        ))

        if i in (12, 13):
            durs.append(135)   # dramatic hit-stop freeze!
        elif i in (10, 11, 26):
            durs.append(62)    # snappy violent impact!
        elif i in (0, 1, 2, 3, 29, 30, 31):
            durs.append(102)   # tense quiet rest
        else:
            durs.append(80)

    assert keyframe is not None
    return frames, keyframe, durs


# ---------------------------------------------------------------------------
# PIECE 11: 11_anor_londo_sunrise — "Anor Londo — City of the Gods"
# ---------------------------------------------------------------------------
def _draw_sky_and_sun_anor(c: E.AsciiCanvas, t_norm: float) -> None:
    """Dusky violet overhead melting into golden-peach & amber sunset behind giant sun."""
    # Multi-stop sunset sky gradient directly in cell background (velvety smooth!)
    stops = [
        (0.00, (32, 22, 54)),
        (0.22, (66, 36, 70)),
        (0.42, (132, 62, 74)),
        (0.62, (206, 112, 68)),
        (0.80, (242, 168, 86)),
        (1.00, (198, 128, 72)),
    ]
    for y in range(ROWS):
        v = y / max(1, ROWS - 1)
        col = stops[-1][1]
        for k in range(len(stops) - 1):
            v0, c0 = stops[k]
            v1, c1 = stops[k + 1]
            if v0 <= v <= v1:
                col = E.lerp_rgb(c0, c1, (v - v0) / max(1e-5, v1 - v0))
                break
        c.bg[y, :] = col

    # Subtle glowing giant low sun slightly right of center (behind main cathedral spires)
    pulse = 0.92 + 0.08 * math.sin(t_norm * TAU)
    sx_c, sy_c = 61.5, 19.2
    c.add_glow_radial(sx_c, sy_c, 36.0 * pulse, (255, 178, 84), strength=0.45, tint_bg=0.52, falloff=1.7)
    c.add_glow_radial(sx_c, sy_c, 19.0 * pulse, (255, 226, 146), strength=0.65, tint_bg=0.72, falloff=1.5)
    c.add_glow_radial(sx_c, sy_c, 9.5, (255, 248, 212), strength=0.75, tint_bg=0.88, falloff=1.2)

    # Gentle diagonal sunbeams fanning softly from the giant sun
    for ang_deg in (-52, -26, 18, 44):
        ang = math.radians(ang_deg)
        c.add_glow_segment(
            sx_c, sy_c,
            sx_c + math.cos(ang) * 44.0, sy_c + math.sin(ang) * 14.0 - 12.0,
            radius=5.2,
            color=(255, 212, 128),
            strength=0.14 * pulse,
            tint_bg=0.12,
        )

    # Subtle drifting ASCII wispy cloud strata across the sky
    cloud_bands = [
        (5, 18, 1.0, (124, 72, 92), (222, 134, 96), "~"),
        (9, 24, 1.0, (176, 98, 88), (252, 186, 114), "-"),
        (13, 30, 1.0, (218, 138, 88), (255, 224, 148), "~"),
        (17, 22, 1.0, (238, 168, 92), (255, 236, 168), "="),
    ]
    for row_y, width, spd, c_top, c_lit, ch in cloud_bands:
        # Seamless wrapped drift
        base_x = (row_y * 13.7 + t_norm * COLS * spd) % COLS
        for offset in (0, COLS * 0.48):
            cx = (base_x + offset) % COLS
            for dx in range(-width // 2, width // 2 + 1):
                x = int(cx + dx) % COLS
                u = abs(dx) / (width * 0.5)
                if u > 1.0:
                    continue
                d_sun = abs(x - sx_c)
                sun_rim = max(0.0, 1.0 - d_sun / 28.0)
                col = E.lerp_rgb(c_top, c_lit, (1.0 - u) * 0.5 + sun_rim * 0.55)
                cc = ch if u < 0.62 else ("-" if u < 0.84 else ".")
                c.set_cell(x, row_y, cc, col, glow=0.14 + 0.22 * sun_rim)
                if u < 0.5 and row_y + 1 < ROWS:
                    c.set_cell(x, row_y + 1, ".", E.lerp_rgb(col, c_lit, 0.4), glow=0.16 * sun_rim)


def _draw_spire(
    d: ImageDraw.ImageDraw,
    cx: float,
    base_y: float,
    top_y: float,
    half_w: float,
    lit_col: E.RGB,
    sh_col: E.RGB,
    rim_col: E.RGB,
) -> None:
    """Pointed Gothic ivory-gold spire with sunlit right facet and shaded left facet."""
    # Left (shaded) triangular slope
    d.polygon([(cx - half_w, base_y), (cx, top_y), (cx, base_y)], fill=(*sh_col, 255))
    # Right (sunlit!) triangular slope
    d.polygon([(cx, top_y), (cx + half_w, base_y), (cx, base_y)], fill=(*lit_col, 255))
    # Razor sunlit pinnacle rim & tiny cross finial
    d.line([(cx, top_y), (cx + half_w, base_y)], fill=(*rim_col, 255), width=2)
    d.line([(cx, top_y - 9), (cx, top_y + 1)], fill=(*rim_col, 255), width=2)
    d.line([(cx - 3, top_y - 5), (cx + 3, top_y - 5)], fill=(*rim_col, 255), width=2)


def _draw_anor_londo_architecture(d: ImageDraw.ImageDraw, rose_pulse: float) -> None:
    """
    Majestic layered Anor Londo grand cathedral inspired by Duomo di Milano:
    towering ivory-gold Gothic spires, flying buttresses, glowing central rose window,
    and sweeping arched viaduct bridges below.
    """
    iv_rim = (255, 232, 166)
    iv_lit = (224, 174, 108)
    iv_mid = (164, 114, 78)
    iv_sh = (98, 66, 68)
    dist_col = (128, 78, 68)
    dist_rim = (212, 146, 94)

    # 1. Distant city silhouette towers fading into warm golden valley mist
    dist_towers = [
        (16, 178, 42, 238), (48, 162, 68, 238), (74, 184, 96, 238),
        (316, 174, 342, 238), (346, 156, 368, 238), (376, 180, 404, 238),
    ]
    for x0, y0, x1, y1 in dist_towers:
        d.rectangle([x0, y0, x1, y1], fill=(*dist_col, 255))
        _draw_spire(d, (x0 + x1) * 0.5, y0, y0 - 24, (x1 - x0) * 0.42, dist_rim, (108, 68, 66), iv_lit)

    # 2. Outer Flanking Flying Buttresses & Lower Aisles
    # Left buttress pier + sweeping flying arches
    d.rectangle([98, 134, 116, 236], fill=(*iv_sh, 255))
    d.rectangle([110, 134, 116, 236], fill=(*iv_lit, 255))
    _draw_spire(d, 107, 134, 92, 9, iv_lit, iv_sh, iv_rim)
    # Left flying arch struts reaching inward to upper nave
    d.arc([104, 118, 178, 198], start=195, end=295, fill=(*iv_mid, 255), width=6)
    d.arc([106, 120, 176, 196], start=198, end=292, fill=(*iv_rim, 255), width=2)
    d.arc([104, 146, 178, 224], start=195, end=295, fill=(*iv_mid, 255), width=6)
    d.arc([106, 148, 176, 222], start=198, end=292, fill=(*iv_lit, 255), width=2)

    # Right buttress pier + sweeping flying arches
    d.rectangle([300, 134, 318, 236], fill=(*iv_mid, 255))
    d.rectangle([310, 134, 318, 236], fill=(*iv_rim, 255))
    _draw_spire(d, 309, 134, 90, 9, iv_rim, iv_mid, (255, 244, 200))
    d.arc([238, 118, 312, 198], start=245, end=345, fill=(*iv_lit, 255), width=6)
    d.arc([240, 120, 310, 196], start=248, end=342, fill=(*iv_rim, 255), width=2)
    d.arc([238, 146, 312, 224], start=245, end=345, fill=(*iv_lit, 255), width=6)
    d.arc([240, 148, 310, 222], start=248, end=342, fill=(*iv_rim, 255), width=2)

    # Lower wide cathedral body wings
    d.rectangle([114, 162, 302, 236], fill=(*iv_sh, 255))
    d.rectangle([208, 162, 302, 236], fill=(*iv_mid, 255))
    d.rectangle([286, 162, 302, 236], fill=(*iv_lit, 255))
    # Roof slope triangle
    d.polygon([(114, 162), (208, 126), (302, 162)], fill=(*iv_mid, 255))
    d.polygon([(208, 126), (302, 162), (208, 162)], fill=(*iv_lit, 255))
    d.line([(208, 126), (302, 162)], fill=(*iv_rim, 255), width=2)

    # 3. Twin Mid-Flanking Gothic Bell Towers
    # Left bell tower
    d.rectangle([144, 96, 174, 236], fill=(*iv_sh, 255))
    d.rectangle([164, 96, 174, 236], fill=(*iv_lit, 255))
    _draw_spire(d, 159, 96, 44, 15, iv_lit, iv_sh, iv_rim)
    # Right bell tower
    d.rectangle([242, 96, 272, 236], fill=(*iv_mid, 255))
    d.rectangle([260, 96, 272, 236], fill=(*iv_rim, 255))
    _draw_spire(d, 257, 96, 42, 15, iv_rim, iv_mid, (255, 244, 200))

    # 4. Grand Central Nave & Towering Peak Spire!
    d.rectangle([176, 86, 240, 236], fill=(*iv_sh, 255))
    d.rectangle([208, 86, 240, 236], fill=(*iv_mid, 255))
    d.rectangle([232, 86, 240, 236], fill=(*iv_lit, 255))
    # Main soaring central steeple!
    _draw_spire(d, 208, 88, 18, 26, iv_rim, iv_mid, (255, 246, 208))

    # Secondary pinnacle spirelets along roof gallery
    for sx, sy, sh_h in [(132, 154, 30), (146, 128, 22), (182, 108, 24), (234, 108, 24), (270, 128, 22), (284, 154, 30)]:
        _draw_spire(d, sx, sy, sy - sh_h, 6, iv_rim, iv_sh, (255, 242, 194))

    # Gothic lancet stained-glass windows (glowing softly warm amber)
    win_c = E.lerp_rgb((228, 134, 62), (255, 212, 112), 0.4 + 0.35 * rose_pulse)
    for wx, wy, ww, wh in [
        (156, 114, 7, 24), (254, 114, 7, 24),
        (128, 178, 8, 28), (154, 178, 9, 30),
        (254, 178, 9, 30), (280, 178, 8, 28),
        (188, 188, 8, 32), (220, 188, 8, 32),
    ]:
        d.rectangle([wx, wy + 5, wx + ww, wy + wh], fill=(*win_c, 255))
        d.polygon([(wx, wy + 5), (wx + ww * 0.5, wy - 2), (wx + ww, wy + 5)], fill=(*win_c, 255))

    # Central Grand Rose Window (glowing warm amber-gold & deep crimson tracery!)
    rx, ry, rr = 208, 148, 18
    d.ellipse([rx - rr - 3, ry - rr - 3, rx + rr + 3, ry + rr + 3], fill=(82, 52, 52, 255))
    rw_outer = E.lerp_rgb((218, 86, 46), (255, 168, 72), 0.45 + 0.45 * rose_pulse)
    rw_inner = E.lerp_rgb((255, 194, 88), (255, 248, 198), 0.5 + 0.45 * rose_pulse)
    d.ellipse([rx - rr, ry - rr, rx + rr, ry + rr], fill=(*rw_outer, 255))
    d.ellipse([rx - 11, ry - 11, rx + 11, ry + 11], fill=(*rw_inner, 255))
    # Radial tracery spokes
    for k in range(8):
        ang = k * math.pi / 4.0
        d.line([(rx, ry), (rx + math.cos(ang) * rr, ry + math.sin(ang) * rr)], fill=(96, 56, 48, 255), width=2)
    d.ellipse([rx - 5, ry - 5, rx + 5, ry + 5], fill=(255, 248, 212, 255))

    # 5. Sweeping Arched Viaduct Bridges below!
    # Lower hazy mist layer behind main viaduct
    d.rectangle([0, 224, 416, 285], fill=(176, 118, 76, 255))
    d.rectangle([0, 242, 416, 285], fill=(116, 74, 62, 255))

    # Foreground grand arched viaduct spanning full canvas width
    deck_y = 226
    d.rectangle([0, deck_y, 416, 285], fill=(142, 92, 66, 255))
    # Sunlit parapet deck top rail
    d.line([(0, deck_y + 1), (416, deck_y + 1)], fill=(*iv_rim, 255), width=4)
    d.line([(0, deck_y + 6), (416, deck_y + 6)], fill=(*iv_lit, 255), width=2)
    # Pier caps & repeating semicircular stone arches cutting through to golden mist
    arch_span = 52
    for ax in range(26, 416, arch_span):
        # Hollow golden haze opening inside each arch
        d.rectangle([ax - 17, deck_y + 28, ax + 17, 285], fill=(92, 56, 52, 255))
        d.ellipse([ax - 17, deck_y + 12, ax + 17, deck_y + 46], fill=(238, 166, 92, 255))
        d.rectangle([ax - 17, deck_y + 28, ax + 17, 270], fill=(214, 142, 84, 255))
        d.rectangle([ax - 17, 260, ax + 17, 285], fill=(154, 96, 68, 255))
        # Crisp sunlit arch voussoir rim
        d.arc([ax - 18, deck_y + 11, ax + 18, deck_y + 47], start=185, end=355, fill=(*iv_rim, 255), width=3)
        # Sunlit right side highlight on each pier
        pier_x = ax + 24
        if pier_x < 414:
            d.line([(pier_x, deck_y + 8), (pier_x, 285)], fill=(*iv_lit, 255), width=3)


def build_anor_londo_sunrise() -> tuple[list[Image.Image], E.AsciiCanvas, list[int]]:
    n_frames = 30
    frames: list[Image.Image] = []
    durs: list[int] = []
    keyframe: E.AsciiCanvas | None = None

    rng = random.Random(3011)
    motes = [
        (rng.uniform(4, 99), rng.uniform(5, 31), rng.uniform(0.3, 0.9), rng.uniform(0, TAU))
        for _ in range(28)
    ]
    birds = [
        (14.0, 9.5, 0.0, 0.8),
        (22.0, 11.2, 1.3, 0.65),
        (28.0, 8.4, 2.1, 0.9),
        (72.0, 10.6, 0.7, 0.72),
        (79.0, 12.0, 2.9, 0.6),
    ]

    for i in range(n_frames):
        t = i / n_frames
        rose_pulse = 0.5 + 0.5 * math.sin(t * TAU * 2.0)

        c = _new_canvas((42, 26, 58))
        _draw_sky_and_sun_anor(c, t)

        img, d = _new_layer()
        _draw_anor_londo_architecture(d, rose_pulse)

        c.composite_raster_ascii(
            img,
            ramp=E.RAMP_SIMPLE,
            edge_chars=True,
            edge_thresh=0.18,
            lum_floor=0.06,
            glow_thresh=0.62,
            glow_scale=0.52,
            bg_mix=0.38,
        )

        # Warm glowing halo centered softly on the grand rose window
        c.add_glow_radial(208 / 4.0, 148 / (4.0 * ASP), 8.5, DS_FIRE_GOLD, strength=0.38 + 0.25 * rose_pulse, tint_bg=0.16, falloff=1.8)

        # Distant gliding birds soaring silently across the sunlit sky!
        for bx0, by0, bph, _bspd in birds:
            bx = (bx0 + t * COLS * 0.5) % (COLS - 6) + 3
            by = by0 + math.sin(t * TAU + bph) * 1.4
            flap = math.sin(t * TAU * 4.0 + bph)
            b_ch = "v" if flap > 0.35 else ("~" if flap > -0.35 else "^")
            b_col = (68, 42, 56)
            if 2 < int(bx) < COLS - 2 and 2 < int(by) < 17:
                c.set_cell(int(bx), int(by), b_ch, b_col, glow=0.0)
                if flap > -0.1:
                    c.set_cell(int(bx) + 1, int(by), "-", b_col, glow=0.0)

        # Tiny floating golden light motes drifting peacefully upward
        for mx0, my0, mspd, mph in motes:
            mx = (mx0 + math.sin(t * TAU + mph) * 2.5) % (COLS - 4) + 2
            my = (my0 - t * 9.0 * mspd) % 30.0 + 3
            tw = 0.5 + 0.5 * math.sin(t * TAU * 2.0 + mph)
            ch = "*" if tw > 0.8 else (":" if tw > 0.45 else ".")
            col = E.lerp_rgb((248, 196, 108), DS_FIRE_WHITE, tw * 0.55)
            c.set_cell(int(mx), int(my), ch, col, glow=0.38 * tw)

        _draw_gothic_border(
            c,
            color=(172, 134, 86),
            accent=(248, 208, 128),
            caption="ANOR LONDO",
            caption_color=(255, 228, 158),
            glow=0.14,
            caption_glow=0.28,
        )

        if i == 10:
            keyframe = c.copy()

        frames.append(E.render_canvas(
            c,
            font_size=FONT_SIZE,
            scanlines=0.08,
            bloom_strength=0.60,
            bloom_radius=9.5,
            chromatic=0,
            vignette=0.22,
            grain=0.0,
            frame_seed=i,
        ))
        durs.append(107)  # ~3210ms smooth majestic loop

    assert keyframe is not None
    return frames, keyframe, durs


# ---------------------------------------------------------------------------
# PIECE 12: 12_darksign_eclipse — "The Darksign"
# ---------------------------------------------------------------------------
def build_darksign_eclipse() -> tuple[list[Image.Image], E.AsciiCanvas, list[int]]:
    """
    Extreme hypnotic macro centerpiece of Dark Souls's iconic Darksign:
    razor-sharp pitch-black circular void ringed in blistering molten fire,
    organic curling flame tongues, dripping molten ember droplets downward,
    and faint crumbling ash drifting upward through dark charcoal mist.
    """
    n_frames = 32
    frames: list[Image.Image] = []
    durs: list[int] = []
    keyframe: E.AsciiCanvas | None = None

    # Precompute pixel coordinates centered at (208, 132) in square 416x285 space
    yy, xx = np.mgrid[0:H_PX, 0:W_PX].astype(np.float32)
    cx_px, cy_px = 208.0, 132.0
    dx = xx - cx_px
    dy = yy - cy_px
    rad = np.sqrt(dx * dx + dy * dy)
    theta = np.arctan2(dy, dx)  # -pi..pi (pi/2 is bottom!)

    # Background mist coordinates in cell space
    cy_grid, cx_grid = np.mgrid[0:ROWS, 0:COLS].astype(np.float32)

    # Upward-drifting pale ash particles
    rng = random.Random(4012)
    ash_particles = [
        (rng.uniform(3, 100), rng.uniform(0.0, 1.0), rng.uniform(0.55, 1.35), rng.uniform(0, TAU), rng.random())
        for _ in range(44)
    ]

    # Iconic downward-dripping fiery ember droplets beneath the Darksign bottom arc!
    drip_specs = [
        (-28, 0.00, 1.0, 1.1),
        (-13, 0.34, 1.2, 0.9),
        (0,   0.18, 1.4, 1.3),
        (11,  0.62, 1.1, 0.85),
        (24,  0.47, 1.0, 1.05),
        (-40, 0.78, 0.85, 0.8),
        (36,  0.86, 0.85, 0.82),
    ]

    for i in range(n_frames):
        t = i / n_frames
        ph = t * TAU
        breath = math.sin(ph)
        r_void = 65.0 + 1.8 * breath          # razor-sharp void radius!
        pulse_i = 0.90 + 0.12 * math.sin(ph) + 0.04 * math.sin(ph * 2.0 + 0.7)

        # --- Vectorized organic curling fire ring field in square pixel space ---
        # Swirl angle twist increases outward so flame tongues curl gracefully!
        dist_out = np.maximum(0.0, rad - r_void)
        swirl = theta + 0.017 * dist_out * np.sin(ph + theta * 2.0)

        # Multi-frequency seamless looping polar flame tongues
        w1 = np.sin(swirl * 5.0 - ph * 1.0)
        w2 = np.sin(swirl * 9.0 + ph * 2.0 + 1.3)
        w3 = np.sin(swirl * 15.0 - ph * 3.0 + 2.5)
        w4 = np.cos(swirl * 7.0 + ph * 1.0 - 0.8)
        flame_wave = 0.38 * w1 + 0.28 * w2 + 0.18 * w3 + 0.16 * w4
        flame_pos = np.clip(flame_wave * 0.5 + 0.5, 0.0, 1.0)

        # Flames lick slightly higher on top (-pi/2) & slightly drip down on bottom (+pi/2)
        top_bias = np.clip(-np.sin(theta), 0.0, 1.0) ** 1.8
        bot_bias = np.clip(np.sin(theta), 0.0, 1.0) ** 2.6

        ring_reach = 18.0 + 26.0 * (flame_pos ** 1.55) + 18.0 * top_bias * (0.4 + 0.6 * flame_pos) + 14.0 * bot_bias * (0.3 + 0.7 * flame_pos)
        ring_reach *= pulse_i

        # Normalized fire intensity inside outer ring (0 outside, 1 right at void rim!)
        fire = np.zeros_like(rad)
        outside = rad >= (r_void - 1.5)
        u_out = dist_out / np.maximum(1.0, ring_reach)
        band = np.clip(1.0 - u_out, 0.0, 1.0) ** 1.38
        # Blistering razor-bright inner solar corona kissing the pitch-black circle!
        corona = np.exp(-((dist_out / 5.2) ** 1.6)) * 1.12 * pulse_i
        # Fiery wispy outer halo tips
        wisps = np.clip(1.0 - dist_out / (ring_reach + 14.0), 0.0, 1.0) ** 2.6 * (0.35 + 0.65 * flame_pos)
        fire[outside] = np.clip(np.maximum(band, wisps) * 0.88 + corona * 0.58, 0.0, 1.0)[outside]

        # Carve tiny organic molten drip tongues hanging right below bottom rim!
        for d_ang_deg, d_phase, d_len_s, _d_spd in drip_specs:
            # Drip anchor along bottom ring edge
            a = math.radians(90.0 + d_ang_deg)
            ax = cx_px + math.cos(a) * (r_void + 3.0)
            ay = cy_px + math.sin(a) * (r_void + 3.0)
            # Slow stretch-and-pinch molten tongue
            u_d = (t + d_phase) % 1.0
            tongue_l = (12.0 + 18.0 * math.sin(min(1.0, u_d * 1.6) * math.pi)) * d_len_s
            tongue_w = 5.5 + 2.5 * (1.0 - u_d)
            if tongue_l > 2.0:
                dy_t = yy - ay
                dx_t = xx - ax
                mask_t = (dy_t >= -2.0) & (dy_t <= tongue_l)
                t_norm_y = np.clip(dy_t / max(1.0, tongue_l), 0.0, 1.0)
                w_cur = tongue_w * (1.0 - 0.72 * t_norm_y)
                d_val = np.clip(1.0 - np.abs(dx_t) / np.maximum(0.6, w_cur), 0.0, 1.0) * (1.0 - 0.55 * t_norm_y)
                fire = np.where(mask_t & outside, np.maximum(fire, d_val * 0.92), fire)

            # Detached dripping glowing ember droplet falling downward!
            drop_u = (t * 1.0 + d_phase) % 1.0
            if drop_u > 0.22:
                du = (drop_u - 0.22) / 0.78
                drop_y = ay + 12.0 + (du ** 1.45) * (58.0 * d_len_s)
                drop_x = ax + math.sin(du * 4.0 + d_phase * TAU) * 2.5
                if drop_y < H_PX - 18:
                    dd = np.sqrt((xx - drop_x) ** 2 + ((yy - drop_y) * 0.72) ** 2)
                    dv = np.clip(1.0 - dd / (4.8 * (1.0 - 0.35 * du)), 0.0, 1.0) * (1.0 - du * 0.65)
                    fire = np.maximum(fire, dv * 0.96)

        # Zero inside pitch-black void circle!
        fire[rad < r_void] = 0.0

        # Map scalar fire intensity [0..1] to blistering Darksign palette:
        # deep ember crimson -> molten orange -> blazing amber -> solar gold -> white-hot core
        r_c = np.interp(fire, [0.0, 0.22, 0.48, 0.72, 0.90, 1.0], [0, 142, 236, 255, 255, 255])
        g_c = np.interp(fire, [0.0, 0.22, 0.48, 0.72, 0.90, 1.0], [0, 24,  76,  164, 224, 252])
        b_c = np.interp(fire, [0.0, 0.22, 0.48, 0.72, 0.90, 1.0], [0, 10,  16,  38,  106, 222])
        alpha_c = np.clip((fire - 0.06) / 0.14, 0.0, 1.0) * 255.0

        rgba = np.stack([r_c, g_c, b_c, alpha_c], axis=-1).astype(np.uint8)
        fire_img = Image.fromarray(rgba, mode="RGBA")

        # --- Dark Charcoal Mist Background ---
        c = _new_canvas((7, 6, 8))
        mist_a = np.sin(cx_grid * 0.14 + ph) * np.cos(cy_grid * 0.25 - ph * 0.5)
        mist_b = np.sin((cx_grid + cy_grid * 1.6) * 0.09 - ph)
        mist = np.clip(0.5 + 0.28 * mist_a + 0.22 * mist_b, 0.0, 1.0)
        # Keep mist moody charcoal, slightly warmed near the ring
        c.bg[:, :, 0] = np.clip(6 + mist * 16, 0, 255).astype(np.uint8)
        c.bg[:, :, 1] = np.clip(5 + mist * 13, 0, 255).astype(np.uint8)
        c.bg[:, :, 2] = np.clip(7 + mist * 14, 0, 255).astype(np.uint8)

        # Very faint drifting mist ASCII grain in background (far from void)
        for ry in range(2, ROWS - 2):
            for rx in range(2, COLS - 2):
                mval = float(mist[ry, rx])
                if mval > 0.74:
                    c.set_cell(rx, ry, ":" if mval > 0.87 else ".", (36, 30, 30), glow=0.0)

        # Soft wide outward radial eclipse heat halo in background
        cx_c, cy_c = cx_px / 4.0, cy_px / (4.0 * ASP)
        c.add_glow_radial(cx_c, cy_c, 36.0 + 3.0 * breath, (218, 72, 20), strength=0.36 * pulse_i, tint_bg=0.22, falloff=1.9)

        # Composite molten ring ASCII
        c.composite_raster_ascii(
            fire_img,
            ramp=E.RAMP_SIMPLE,
            edge_chars=True,
            edge_thresh=0.20,
            alpha_thresh=0.14,
            lum_floor=0.05,
            glow_thresh=0.42,
            glow_scale=0.82,
            bg_mix=0.36,
        )

        # Faint crumbling ash particles drifting slowly UPWARD around the Darksign!
        for ax0, u0, spd, ap, is_ember in ash_particles:
            u = (u0 + t * spd) % 1.0
            ay = (ROWS - 3.0) - u * (ROWS - 5.0)
            ax = ax0 + math.sin(u * 4.5 + ap + ph) * 2.4
            # Check not inside pitch-black void center!
            dc = math.hypot((ax - cx_c) * 4.0, (ay - cy_c) * 4.0 * ASP)
            if dc < r_void + 3.0:
                continue
            fade = math.sin(u * math.pi)
            if fade < 0.15:
                continue
            if is_ember > 0.72:
                col = E.lerp_rgb(DS_FIRE_ORANGE, DS_FIRE_GOLD, fade)
                ch = "*" if fade > 0.72 else "."
                gl = 0.42 * fade
            else:
                col = E.scale_rgb((128, 120, 118), 0.45 + 0.55 * fade)
                ch = "'" if fade > 0.7 else ("," if fade > 0.42 else ".")
                gl = 0.06 * fade
            c.set_cell(int(ax), int(ay), ch, col, glow=gl)

        # ENFORCE RAZOR-SHARP PITCH-BLACK CIRCULAR VOID INSIDE r_void!
        dy_cell = (cy_grid - cy_c) * ASP * 4.0
        dx_cell = (cx_grid - cx_c) * 4.0
        dist_cell_px = np.sqrt(dx_cell * dx_cell + dy_cell * dy_cell)
        inside_void = dist_cell_px < (r_void - 1.2)
        c.chars[inside_void] = 32
        c.bg[inside_void] = (2, 2, 3)
        c.glow[inside_void] = 0.0

        # Minimal clean bottom engraving: THE DARKSIGN
        _draw_gothic_border(
            c,
            color=(98, 72, 54),
            accent=(212, 124, 52),
            caption="THE DARKSIGN",
            caption_color=E.lerp_rgb((224, 152, 74), DS_FIRE_WHITE, 0.25 + 0.2 * breath),
            glow=0.14,
            caption_glow=0.34 + 0.15 * breath,
        )

        if i == 8:
            keyframe = c.copy()

        frames.append(E.render_canvas(
            c,
            font_size=FONT_SIZE,
            scanlines=0.09,
            bloom_strength=0.72,
            bloom_radius=9.5,
            chromatic=0,
            vignette=0.32,
            grain=0.0,
            frame_seed=i,
        ))
        durs.append(94)  # ~3008ms hypnotic breathing loop

    assert keyframe is not None
    return frames, keyframe, durs


# ---------------------------------------------------------------------------
# QA Contact Sheet Builder (4 rows x 3 cols)
# ---------------------------------------------------------------------------
def build_qa_strip(pieces: Sequence[tuple[str, list[Image.Image], list[int]]], out_path: str) -> None:
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    tw, th = 520, int(round(520 * (H_PX / W_PX)))  # crisp legible thumbnails (~520x356)
    pad = 12
    lbl_h = 26
    sheet_w = 3 * tw + 4 * pad
    sheet_h = len(pieces) * (th + lbl_h) + (len(pieces) + 1) * pad
    sheet = Image.new("RGB", (sheet_w, sheet_h), (14, 12, 18))
    dr = ImageDraw.Draw(sheet)

    for r_i, (label, frames, pick_idx) in enumerate(pieces):
        y = pad + r_i * (th + lbl_h + pad)
        for c_i, fi in enumerate(pick_idx):
            x = pad + c_i * (tw + pad)
            thumb = frames[fi].resize((tw, th), Image.Resampling.LANCZOS)
            sheet.paste(thumb, (x, y + lbl_h))
            dr.rectangle([x, y + lbl_h, x + tw - 1, y + lbl_h + th - 1], outline=(76, 66, 58), width=1)
            dr.text((x + 6, y + 6), f"{label}  [frame {fi}/{len(frames) - 1}]", fill=(235, 206, 148))

    sheet.save(out_path)
    print(f"Saved QA strip: {out_path} ({sheet_w}x{sheet_h})")


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main() -> None:
    specs = [
        (
            "09_elite_knight_estus",
            "Elite Knight — Estus Flask",
            "Chosen Undead in Astora Elite Knight armor kneeling beside a crackling amber bonfire, raising a glowing golden Estus Flask as healing embers swirl and the HP bar refills.",
            ["dark-souls", "elite-knight", "estus", "bonfire", "astora", "healing"],
            build_elite_knight_estus,
            [2, 16, 25],
        ),
        (
            "10_mimic_chest",
            "The Mimic Chest",
            "Iron-banded dungeon chest with a chain curving straight forward snaps violently open into jagged white fangs, curling crimson tongue, wide glowing eyes, and lunging claw-arms.",
            ["dark-souls", "mimic", "chest", "avarice", "dungeon", "ambush"],
            build_mimic_chest,
            [2, 12, 26],
        ),
        (
            "11_anor_londo_sunrise",
            "Anor Londo — City of the Gods",
            "Golden-amber sunset sky behind the soaring Gothic spires, flying buttresses, glowing rose window, and arched viaducts of Anor Londo with drifting clouds and silent birds.",
            ["dark-souls", "anor-londo", "cathedral", "sunset", "architecture", "vista"],
            build_anor_londo_sunrise,
            [0, 10, 21],
        ),
        (
            "12_darksign_eclipse",
            "The Darksign",
            "Macro eclipse of the accursed Darksign: a razor-sharp pitch-black circular void ringed in molten fire with curling flame tongues, dripping embers, and rising ash.",
            ["dark-souls", "darksign", "eclipse", "fire", "ember", "icon"],
            build_darksign_eclipse,
            [0, 8, 22],
        ),
    ]

    qa_entries: list[tuple[str, list[Image.Image], list[int]]] = []
    for pid, title, desc, tags, builder, picks in specs:
        print(f"Building {pid} ...")
        frames, keyframe, durs = builder()
        meta = E.export_piece(
            ROOT,
            pid,
            title,
            CATEGORY,
            desc,
            frames,
            keyframe,
            durations_ms=durs,
            colors=160,
            tags=tags,
        )
        print(
            f"  -> {meta['frames']} frames | {meta['width']}x{meta['height']} | "
            f"{meta['duration_total_ms']}ms | {meta['size_kb']} KB"
        )
        qa_entries.append((pid, frames, picks))

    qa_path = os.path.join(ROOT, "_qa", "ds_pack_03.png")
    build_qa_strip(qa_entries, qa_path)
    print("Done!")


if __name__ == "__main__":
    main()
