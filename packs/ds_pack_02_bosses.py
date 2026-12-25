"""
Dark Souls ASCII Pack 2 — Bosses & Legends
------------------------------------------
Produces 4 crisp CRT monospace ASCII animated GIFs (104x38 cells, 832x570 px):
  05_artorias_abysswalker — Knight Artorias — The Abysswalker
  06_ornstein_and_smough  — Ornstein & Smough — Anor Londo
  07_gwyn_lord_of_cinder   — Gwyn, Lord of Cinder
  08_great_grey_wolf_sif  — Great Grey Wolf Sif

Also exports a 4x3 keyframe QA contact sheet to _qa/ds_pack_02.png.
"""
from __future__ import annotations

import math
import os
import random
import sys

from PIL import Image, ImageDraw, ImageFont

ROOT = r"d:\New\dark_souls_ascii"
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

import engine as E  # noqa: E402

COLS, ROWS = 104, 38
FONT_SIZE = 15
ASP = E.cell_aspect(FONT_SIZE, True)
W_PX = COLS * 4
H_PX = int(round(ROWS * 4 * ASP))
CATEGORY = "Bosses & Legends"
RGB = tuple[int, int, int]

# Clean ASCII ramps without noisy wireframe edge soup
RAMP_SOLID = " .:-=+*#%@"
RAMP_BG = " .,:;-"


# ---------------------------------------------------------------------------
# Geometry & Easing Helpers
# ---------------------------------------------------------------------------
def ease_in_out(t: float) -> float:
    t = E.clamp01(t)
    return t * t * (3.0 - 2.0 * t)


def ease_out_cubic(t: float) -> float:
    t = E.clamp01(t)
    return 1.0 - (1.0 - t) ** 3


def ease_in_cubic(t: float) -> float:
    t = E.clamp01(t)
    return t * t * t


def rot_pt(px: float, py: float, ox: float, oy: float, ang_rad: float) -> tuple[float, float]:
    c, s = math.cos(ang_rad), math.sin(ang_rad)
    dx, dy = px - ox, py - oy
    return ox + dx * c - dy * s, oy + dx * s + dy * c


def transform_pts(
    pts: list[tuple[float, float]],
    ox: float,
    oy: float,
    ang_rad: float = 0.0,
    scale: float = 1.0,
    flip_x: bool = False,
) -> list[tuple[float, float]]:
    out = []
    c, s = math.cos(ang_rad), math.sin(ang_rad)
    for x, y in pts:
        lx = (-x if flip_x else x) * scale
        ly = y * scale
        out.append((ox + lx * c - ly * s, oy + lx * s + ly * c))
    return out


def rgba(rgb: RGB, a: int = 255) -> tuple[int, int, int, int]:
    return (rgb[0], rgb[1], rgb[2], max(0, min(255, int(a))))


def draw_shaded_poly(
    dr: ImageDraw.ImageDraw,
    pts: list[tuple[float, float]],
    fill: RGB,
    hi_edges: list[tuple[int, int]] | None = None,
    rim: RGB | None = None,
    rim_w: int = 3,
    alpha: int = 255,
) -> None:
    """Fill a solid polygon and optionally highlight ONLY selected lit edges (avoids wireframe noise)."""
    dr.polygon(pts, fill=rgba(fill, alpha))
    if rim is not None and hi_edges:
        n = len(pts)
        for a, b in hi_edges:
            dr.line([pts[a % n], pts[b % n]], fill=rgba(rim, alpha), width=rim_w)


def draw_thick_capsule(
    dr: ImageDraw.ImageDraw,
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    width: float,
    fill: RGB,
    rim: RGB | None = None,
    rim_side: float = 1.0,
    alpha: int = 255,
) -> None:
    dr.line([(x0, y0), (x1, y1)], fill=rgba(fill, alpha), width=max(1, int(round(width))))
    r = width * 0.5
    dr.ellipse([x0 - r, y0 - r, x0 + r, y0 + r], fill=rgba(fill, alpha))
    dr.ellipse([x1 - r, y1 - r, x1 + r, y1 + r], fill=rgba(fill, alpha))
    if rim is not None:
        dx, dy = x1 - x0, y1 - y0
        ln = max(1e-4, math.hypot(dx, dy))
        nx, ny = -dy / ln * r * 0.42 * rim_side, dx / ln * r * 0.42 * rim_side
        dr.line(
            [(x0 + nx, y0 + ny), (x1 + nx, y1 + ny)],
            fill=rgba(rim, alpha),
            width=max(2, int(round(width * 0.28))),
        )


def draw_ribbon(
    dr: ImageDraw.ImageDraw,
    x0: float,
    y0: float,
    dx_total: float,
    dy_base: float,
    base_w: float,
    tip_w: float,
    phase: float,
    amp: float,
    freq: float,
    fill: RGB,
    rim: RGB | None = None,
    segs: int = 12,
    alpha: int = 255,
) -> list[tuple[float, float]]:
    upper = []
    lower = []
    spine = []
    for i in range(segs + 1):
        t = i / segs
        w = E.lerp(base_w, tip_w, t ** 0.85)
        wave = math.sin(phase - t * freq) * amp * (t ** 1.05)
        wave2 = math.sin(phase * 1.6 - t * freq * 1.7) * amp * 0.18 * (t ** 1.2)
        cx = x0 + dx_total * t
        cy = y0 + dy_base * (t ** 1.1) + wave + wave2
        spine.append((cx, cy))
        upper.append((cx, cy - w * 0.5))
        lower.append((cx, cy + w * 0.5))
    dr.polygon(upper + list(reversed(lower)), fill=rgba(fill, alpha))
    if rim is not None:
        dr.line(upper, fill=rgba(rim, alpha), width=max(2, int(round(base_w * 0.22))))
    return spine


def draw_greatsword(
    dr: ImageDraw.ImageDraw,
    hx: float,
    hy: float,
    ang_rad: float,
    blade_len: float,
    blade_w: float,
    guard_w: float,
    blade_col: RGB,
    edge_col: RGB,
    core_col: RGB,
    hilt_col: RGB = (118, 96, 68),
    jagged: bool = False,
    pommel_col: RGB | None = None,
    alpha: int = 255,
) -> tuple[tuple[float, float], tuple[float, float]]:
    def P(lx: float, ly: float) -> tuple[float, float]:
        return rot_pt(hx + lx, hy + ly, hx, hy, ang_rad)

    hilt_back = P(-20.0, 0.0)
    hilt_front = P(4.0, 0.0)
    dr.line([hilt_back, hilt_front], fill=rgba(hilt_col, alpha), width=6)
    p_c = pommel_col if pommel_col else edge_col
    dr.ellipse([hilt_back[0] - 4.5, hilt_back[1] - 4.5, hilt_back[0] + 4.5, hilt_back[1] + 4.5], fill=rgba(p_c, alpha))

    # Bold readable crossguard
    gpts = [
        P(2.0, -guard_w * 0.54),
        P(9.0, -guard_w * 0.40),
        P(6.5, 0.0),
        P(9.0, guard_w * 0.40),
        P(2.0, guard_w * 0.54),
        P(0.5, 0.0),
    ]
    dr.polygon(gpts, fill=rgba(hilt_col, alpha))
    dr.line([P(2.0, -guard_w * 0.54), P(9.0, -guard_w * 0.40), P(9.0, guard_w * 0.40), P(2.0, guard_w * 0.54)], fill=rgba(edge_col, alpha), width=2)

    bw = blade_w * 0.5
    if jagged:
        bpts = [
            P(6.0, -bw * 1.15),
            P(blade_len * 0.28, -bw * 1.05),
            P(blade_len * 0.36, -bw * 0.72),
            P(blade_len * 0.54, -bw * 1.00),
            P(blade_len * 0.74, -bw * 0.74),
            P(blade_len, 0.0),
            P(blade_len * 0.74, bw * 0.76),
            P(blade_len * 0.50, bw * 0.68),
            P(blade_len * 0.30, bw * 1.06),
            P(6.0, bw * 1.15),
        ]
    else:
        bpts = [
            P(6.0, -bw * 1.08),
            P(blade_len * 0.80, -bw * 0.76),
            P(blade_len, 0.0),
            P(blade_len * 0.80, bw * 0.76),
            P(6.0, bw * 1.08),
        ]
    dr.polygon(bpts, fill=rgba(blade_col, alpha))
    # Bright cutting edge along upper side + tip
    dr.line(bpts[: len(bpts) // 2 + 1], fill=rgba(edge_col, alpha), width=3)
    dr.line([P(10.0, 0.0), P(blade_len * 0.88, 0.0)], fill=rgba(core_col, alpha), width=max(2, int(blade_w * 0.34)))
    return hilt_front, P(blade_len, 0.0)


# ---------------------------------------------------------------------------
# Gothic UI Chrome (NO VHS HUD)
# ---------------------------------------------------------------------------
def draw_gothic_frame(
    c: E.AsciiCanvas,
    accent: RGB = (168, 138, 86),
    dim: RGB = (88, 72, 48),
) -> None:
    c.set_cell(1, 1, "+", accent, glow=0.18)
    for dx, ch in [(2, "-"), (3, "="), (4, "-"), (5, "-"), (6, ".")]:
        c.set_cell(dx, 1, ch, accent if dx <= 3 else dim, glow=0.12 if dx <= 3 else 0.04)
    c.set_cell(1, 2, "|", accent, glow=0.14)
    c.set_cell(1, 3, ":", dim, glow=0.04)

    rx = c.cols - 2
    c.set_cell(rx, 1, "+", accent, glow=0.18)
    for dx, ch in [(1, "-"), (2, "="), (3, "-"), (4, "-"), (5, ".")]:
        c.set_cell(rx - dx, 1, ch, accent if dx <= 2 else dim, glow=0.12 if dx <= 2 else 0.04)
    c.set_cell(rx, 2, "|", accent, glow=0.14)
    c.set_cell(rx, 3, ":", dim, glow=0.04)

    by = c.rows - 2
    c.set_cell(1, by, "+", accent, glow=0.18)
    for dx, ch in [(2, "-"), (3, "="), (4, "-"), (5, ".")]:
        c.set_cell(dx, by, ch, accent if dx <= 3 else dim, glow=0.10 if dx <= 3 else 0.03)
    c.set_cell(1, by - 1, "|", accent, glow=0.12)
    c.set_cell(1, by - 2, ":", dim, glow=0.03)

    c.set_cell(rx, by, "+", accent, glow=0.18)
    for dx, ch in [(1, "-"), (2, "="), (3, "-"), (4, ".")]:
        c.set_cell(rx - dx, by, ch, accent if dx <= 2 else dim, glow=0.10 if dx <= 2 else 0.03)
    c.set_cell(rx, by - 1, "|", accent, glow=0.12)
    c.set_cell(rx, by - 2, ":", dim, glow=0.03)


def draw_boss_bar(
    c: E.AsciiCanvas,
    name: str,
    hp_ratio: float = 0.80,
    chip_ratio: float | None = None,
    name_rgb: RGB = (244, 228, 186),
    border_rgb: RGB = (162, 134, 86),
    hp_fill_bg: RGB = (132, 16, 22),
    hp_hi_fg: RGB = (224, 52, 50),
    chip_bg: RGB = (168, 126, 52),
    backdrop_rgb: RGB = (8, 5, 10),
    pulse: float = 0.0,
) -> None:
    """Iconic Dark Souls thin crimson boss health bar + pale gold serif-style nameplate."""
    x0, x1 = 10, c.cols - 11
    y_name = c.rows - 5  # row 33
    y_bar = c.rows - 4   # row 34
    y_rule = c.rows - 3  # row 35

    for y in range(y_name - 1, y_rule + 2):
        if 0 <= y < c.rows:
            a = 0.82 if y in (y_name, y_bar) else (0.56 if y == y_rule else 0.34)
            for x in range(max(4, x0 - 4), min(c.cols - 4, x1 + 5)):
                edge = min(x - (x0 - 4), (x1 + 4) - x)
                ea = a * min(1.0, max(0.30, edge / 6.0))
                c.blend_bg(x, y, backdrop_rgb, ea)
                if y in (y_name, y_bar, y_rule) and c.chars[y, x] != 32:
                    c.chars[y, x] = 32

    nm_col = E.lerp_rgb(name_rgb, (255, 248, 224), pulse * 0.4)
    c.put_text(x0 + 1, y_name, name, nm_col, glow=0.20 + 0.12 * pulse)
    rule_start = x0 + 2 + len(name) + 1
    for x in range(rule_start, x1):
        fade = 1.0 - (x - rule_start) / max(1.0, x1 - rule_start)
        ch = "." if fade < 0.3 else "-"
        c.set_cell(x, y_name, ch, E.scale_rgb(border_rgb, 0.30 + 0.32 * fade), glow=0.04)

    bar_l = x0 + 1
    bar_r = x1 - 1
    inner_w = bar_r - bar_l + 1
    hp_w = max(0, min(inner_w, int(round(inner_w * E.clamp01(hp_ratio)))))
    ch_w = hp_w if chip_ratio is None else max(hp_w, min(inner_w, int(round(inner_w * E.clamp01(chip_ratio)))))

    c.set_cell(x0, y_bar, "[", border_rgb, bg=(18, 10, 12), glow=0.20)
    c.set_cell(x1, y_bar, "]", border_rgb, bg=(18, 10, 12), glow=0.20)
    for i in range(inner_w):
        x = bar_l + i
        if i < hp_w:
            bg_c = E.lerp_rgb(hp_fill_bg, (186, 32, 38), pulse * 0.32)
            fg_c = E.lerp_rgb(hp_hi_fg, (255, 146, 112), (0.35 if i == hp_w - 1 else 0.0) + pulse * 0.25)
            ch = "=" if i < hp_w - 1 else "|"
            c.set_cell(x, y_bar, ch, fg_c, bg=bg_c, glow=0.20 + pulse * 0.22)
        elif i < ch_w:
            c.set_cell(x, y_bar, "-", (246, 212, 128), bg=chip_bg, glow=0.16)
        else:
            c.set_cell(x, y_bar, "-", (52, 38, 38), bg=(14, 10, 14), glow=0.02)

    for x in range(x0, x1 + 1):
        ch = "+" if x in (x0, x1) else "-"
        c.set_cell(x, y_rule, ch, E.scale_rgb(border_rgb, 0.36), glow=0.02)


def make_contact_sheet(items: list[tuple[str, list[Image.Image]]], out_path: str) -> None:
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    tw, th = 420, 288
    pad = 12
    lbl_h = 20
    cols_g = 3
    rows_g = len(items)
    sheet = Image.new("RGB", (pad + cols_g * (tw + pad), pad + rows_g * (th + lbl_h + pad)), (10, 8, 16))
    dr = ImageDraw.Draw(sheet)
    try:
        font = ImageFont.truetype(r"C:\Windows\Fonts\consolab.ttf", 13)
    except Exception:
        font = ImageFont.load_default()
    for r, (label, imgs) in enumerate(items):
        for col_i, im in enumerate(imgs[:3]):
            px = pad + col_i * (tw + pad)
            py = pad + r * (th + lbl_h + pad)
            sheet.paste(im.resize((tw, th), Image.Resampling.LANCZOS), (px, py))
            dr.rectangle([px - 1, py - 1, px + tw, py + th], outline=(84, 72, 104), width=1)
            dr.text((px + 4, py + th + 3), f"{label} [K{col_i+1}]", fill=(228, 214, 182), font=font)
    sheet.save(out_path)


# ---------------------------------------------------------------------------
# PIECE 5: KNIGHT ARTORIAS — THE ABYSSWALKER
# ---------------------------------------------------------------------------
def _artorias_bg_layer() -> Image.Image:
    """Quiet moody moonlit Oolacile coliseum archway background."""
    img = Image.new("RGBA", (W_PX, H_PX), (0, 0, 0, 0))
    dr = ImageDraw.Draw(img)

    # Smooth serene pale moon upper-right (no blotchy craters)
    mx, my = 342, 48
    dr.ellipse([mx - 28, my - 28, mx + 28, my + 28], fill=rgba((86, 106, 164), 100))
    dr.ellipse([mx - 20, my - 20, mx + 20, my + 20], fill=rgba((188, 208, 244), 235))
    dr.ellipse([mx - 15, my - 15, mx + 15, my + 15], fill=rgba((230, 240, 255), 255))

    # Muted coliseum stone arches (kept dark so Artorias pops brilliantly!)
    stone_dark = (22, 18, 38)
    stone_mid = (36, 30, 62)
    stone_rim = (78, 86, 134)

    dr.rectangle([0, 92, W_PX, 224], fill=rgba(stone_dark, 255))
    broken_top = [
        (0, 78), (28, 74), (42, 88), (74, 84), (92, 66), (132, 64),
        (148, 80), (186, 76), (206, 60), (248, 58), (264, 78),
        (296, 76), (314, 96), (366, 98), (392, 82), (416, 86),
        (416, 112), (0, 112),
    ]
    dr.polygon(broken_top, fill=rgba(stone_mid, 255))
    dr.line(broken_top[:-2], fill=rgba(stone_rim, 185), width=2)

    for i, ax in enumerate([24, 96, 168, 242, 316, 384]):
        aw = 22 if i in (2, 3) else 18
        ay_top = 122 if i in (2, 3) else 132
        dr.rectangle([ax - aw - 10, ay_top - 8, ax - aw + 2, 224], fill=rgba(stone_mid, 255))
        dr.ellipse([ax - aw, ay_top, ax + aw, ay_top + aw * 2], fill=rgba((8, 6, 18), 255))
        dr.rectangle([ax - aw, ay_top + aw, ax + aw, 224], fill=rgba((8, 6, 18), 255))
        dr.arc([ax - aw - 2, ay_top - 2, ax + aw + 2, ay_top + aw * 2 + 2], 195, 345, fill=rgba(stone_rim, 150), width=2)

    # Calm stone arena floor (ends above boss bar at y=224!)
    dr.rectangle([0, 224, W_PX, H_PX], fill=rgba((20, 16, 32), 255))
    dr.line([(0, 224), (W_PX, 224)], fill=rgba((84, 72, 118), 200), width=2)
    return img


def _draw_artorias(
    img: Image.Image,
    cx: float,
    cy: float,
    t_phase: float,
    body_rot: float = 0.0,
    crouch: float = 0.0,
    sword_ang: float = -0.35,
    sword_ox: float = 24.0,
    sword_oy: float = -2.0,
    cloak_flare: float = 1.0,
    abyss_charge: float = 0.45,
    kneel: float = 0.0,
) -> tuple[tuple[float, float], tuple[float, float]]:
    """
    Large, solid, unmistakable Knight Artorias silhouette!
    Pointed wolf-crested dark blue-steel helm + vivid flowing cobalt-blue plume,
    limp broken left arm across torso, massive jagged greatsword trailing purple-magenta Abyss flames.
    """
    dr = ImageDraw.Draw(img)
    steel_dark = (46, 66, 118)
    steel_mid = (84, 118, 184)
    steel_hi = (178, 218, 255)
    plume_dark = (36, 78, 206)
    plume_mid = (72, 138, 255)
    plume_hi = (164, 214, 255)
    cloak_dark = (28, 42, 92)
    cloak_mid = (46, 72, 146)
    cloak_rim = (118, 160, 240)
    abyss_dark = (96, 24, 178)
    abyss_mid = (178, 56, 250)
    abyss_hot = (250, 108, 240)
    abyss_core = (255, 232, 255)

    def T(pts: list[tuple[float, float]]) -> list[tuple[float, float]]:
        return transform_pts(pts, cx, cy, body_rot, 1.08)

    def TP(lx: float, ly: float) -> tuple[float, float]:
        return T([(lx, ly)])[0]

    hip_drop = crouch * 12 + kneel * 16

    # 1. Tattered dark-blue billowing cloak (solid shaded silhouette)
    c_base = TP(-14, -28 + hip_drop * 0.4)
    draw_ribbon(
        dr, c_base[0], c_base[1],
        -(74 + 34 * cloak_flare), 48 - 16 * cloak_flare,
        base_w=42, tip_w=14,
        phase=t_phase * 3.8, amp=9 + 6 * cloak_flare, freq=3.2,
        fill=cloak_dark, rim=abyss_hot if abyss_charge > 0.72 else cloak_rim,
        segs=10, alpha=250,
    )
    draw_ribbon(
        dr, c_base[0] + 6, c_base[1] + 14,
        -(62 + 24 * cloak_flare), 54 - 12 * cloak_flare,
        base_w=28, tip_w=8,
        phase=t_phase * 4.4 + 1.2, amp=10 + 5 * cloak_flare, freq=3.8,
        fill=cloak_mid, rim=cloak_rim, segs=9, alpha=245,
    )

    # 2. Solid armored wolf-knight legs
    pelvis = TP(0, 10 + hip_drop)
    if kneel > 0.35:
        knee_l = TP(-28, 34 + kneel * 12)
        foot_l = TP(-48, 56)
        knee_r = TP(24, 30)
        foot_r = TP(30, 56)
    else:
        knee_l = TP(-24, 34 + crouch * 5)
        foot_l = TP(-36, 58)
        knee_r = TP(22, 32 + crouch * 4)
        foot_r = TP(36, 58)

    draw_thick_capsule(dr, pelvis[0], pelvis[1], knee_l[0], knee_l[1], 19, steel_dark, rim=steel_mid)
    draw_thick_capsule(dr, knee_l[0], knee_l[1], foot_l[0], foot_l[1], 15, steel_dark, rim=steel_hi)
    draw_thick_capsule(dr, pelvis[0], pelvis[1], knee_r[0], knee_r[1], 19, steel_mid, rim=steel_hi)
    draw_thick_capsule(dr, knee_r[0], knee_r[1], foot_r[0], foot_r[1], 15, steel_mid, rim=steel_hi)

    # Tattered cobalt surcoat tabard
    tabard = T([
        (-16, 4 + hip_drop * 0.7), (18, 4 + hip_drop * 0.7),
        (24, 38 + hip_drop * 0.3), (8, 30 + hip_drop * 0.3),
        (0, 42 + hip_drop * 0.2), (-12, 31 + hip_drop * 0.3),
        (-24, 40 + hip_drop * 0.2),
    ])
    draw_shaded_poly(dr, tabard, cloak_mid, hi_edges=[(0, 1), (1, 2)], rim=cloak_rim, rim_w=2)

    # 3. Bold broad blue-steel cuirass torso
    torso_y = -28 + hip_drop * 0.55
    cuirass = T([
        (-24, torso_y), (26, torso_y - 2),
        (19, 14 + hip_drop * 0.7), (-16, 14 + hip_drop * 0.7),
    ])
    draw_shaded_poly(dr, cuirass, steel_mid, hi_edges=[(0, 1), (1, 2)], rim=steel_hi, rim_w=3)
    dr.line(T([(-17, 2 + hip_drop * 0.7), (18, 1 + hip_drop * 0.7)]), fill=rgba(abyss_dark, 235), width=5)

    # 4. LORE-ACCURATE BROKEN LIMP LEFT ARM tucked crookedly against ribs
    sh_l = TP(-20, torso_y + 2)
    el_l = TP(-26, torso_y + 20)
    hd_l = TP(-2, torso_y + 26)
    p_l = T([(-34, torso_y + 8), (-20, torso_y - 10), (-8, torso_y), (-16, torso_y + 14)])
    draw_shaded_poly(dr, p_l, steel_dark, hi_edges=[(0, 1), (1, 2)], rim=steel_hi, rim_w=2)
    draw_thick_capsule(dr, sh_l[0], sh_l[1], el_l[0], el_l[1], 13, steel_dark, rim=cloak_rim)
    draw_thick_capsule(dr, el_l[0], el_l[1], hd_l[0], hd_l[1], 11, steel_dark, rim=steel_hi)

    # 5. ICONIC LONG FLOWING COBALT-BLUE PLUME erupting high behind helm!
    head_y = torso_y - 20
    plume_root = TP(-4, head_y - 22)
    draw_ribbon(
        dr, plume_root[0], plume_root[1],
        -(72 + 24 * cloak_flare), -8 - 10 * cloak_flare,
        base_w=20, tip_w=7,
        phase=t_phase * 4.5 + 0.4, amp=9 + 5 * cloak_flare, freq=3.8,
        fill=plume_mid, rim=plume_hi, segs=10, alpha=255,
    )
    draw_ribbon(
        dr, plume_root[0] - 4, plume_root[1] + 5,
        -(58 + 18 * cloak_flare), 10 - 8 * cloak_flare,
        base_w=14, tip_w=5,
        phase=t_phase * 5.1 + 1.4, amp=7 + 4 * cloak_flare, freq=3.6,
        fill=plume_dark, rim=plume_mid, segs=8, alpha=245,
    )

    # 6. Sharp POINTED WOLF-CRESTED HELM (bold & super readable!)
    helm = T([
        (-14, head_y + 10),
        (-16, head_y - 10),
        (-8, head_y - 26),
        (4, head_y - 38),   # tall iconic pointed wolf crest apex!
        (16, head_y - 18),
        (24, head_y - 4),   # crisp snouted visor
        (16, head_y + 9),
        (2, head_y + 14),
    ])
    draw_shaded_poly(dr, helm, steel_mid, hi_edges=[(2, 3), (3, 4), (4, 5)], rim=steel_hi, rim_w=3)
    slit = T([(4, head_y - 6), (19, head_y - 3)])
    dr.line(slit, fill=rgba((10, 6, 22), 255), width=5)
    eye = TP(12, head_y - 5)
    dr.ellipse([eye[0] - 3, eye[1] - 2.5, eye[0] + 3, eye[1] + 2.5], fill=rgba(abyss_hot, 255))

    # 7. Sweeping right pauldron, sword arm & MASSIVE JAGGED GREATSWORD
    sh_r = TP(20, torso_y + 2)
    hand = TP(sword_ox, sword_oy + hip_drop * 0.4)
    el_r = ((sh_r[0] + hand[0]) * 0.5 + 8, (sh_r[1] + hand[1]) * 0.5 - 6)
    p_r = T([(6, torso_y - 2), (20, torso_y - 16), (38, torso_y + 2), (26, torso_y + 16)])
    draw_shaded_poly(dr, p_r, steel_mid, hi_edges=[(0, 1), (1, 2)], rim=steel_hi, rim_w=3)
    draw_thick_capsule(dr, sh_r[0], sh_r[1], el_r[0], el_r[1], 14, steel_mid, rim=steel_hi)
    draw_thick_capsule(dr, el_r[0], el_r[1], hand[0], hand[1], 12, steel_mid, rim=steel_hi)

    hilt_p, tip_p = draw_greatsword(
        dr, hand[0], hand[1], sword_ang + body_rot,
        blade_len=116.0, blade_w=12.0, guard_w=36.0,
        blade_col=(62, 74, 114), edge_col=steel_hi, core_col=(222, 166, 255),
        hilt_col=(72, 86, 128), jagged=True, pommel_col=abyss_hot,
    )

    # 8. Swirling black-purple & magenta Abyssal flames trailing off blade
    bx, by = tip_p[0] - hilt_p[0], tip_p[1] - hilt_p[1]
    blen = max(1.0, math.hypot(bx, by))
    nx, ny = -by / blen, bx / blen
    for i in range(9):
        u = 0.14 + 0.82 * (i / 8.0)
        fx = hilt_p[0] + bx * u
        fy = hilt_p[1] + by * u
        swirl = math.sin(t_phase * 6.5 + i * 1.1) * (5 + 6 * abyss_charge)
        px = fx + nx * swirl
        py = fy + ny * swirl - 4.0 - 7.0 * abyss_charge * abs(math.cos(t_phase * 4.5 + i))
        rad = 4.5 + 5.0 * math.sin(u * math.pi) * (0.6 + 0.55 * abyss_charge)
        col = abyss_core if (i % 4 == 0 and abyss_charge > 0.75) else (abyss_hot if i % 2 == 0 else abyss_mid)
        dr.ellipse([px - rad, py - rad, px + rad, py + rad], fill=rgba(col, int(190 + 55 * abyss_charge)))
        if i % 3 == 0:
            dr.ellipse([fx - rad * 1.1, fy - rad * 1.1, fx + rad * 1.1, fy + rad * 1.1], fill=rgba(abyss_dark, 155))

    return hilt_p, tip_p


def build_artorias() -> tuple[dict, list[tuple[str, list[Image.Image]]]]:
    print("Building 05_artorias_abysswalker...")
    bg_img = _artorias_bg_layer()
    total_frames = 32
    frames_pil: list[Image.Image] = []
    durs: list[int] = []
    key_canvas: E.AsciiCanvas | None = None
    qa_imgs: list[Image.Image] = []

    for f in range(total_frames):
        t_phase = f * 0.42
        chromatic = 0
        shake_x, shake_y = 0, 0
        impact_flash = 0.0
        abyss_wave = 0.0
        slash_arc: tuple[tuple[float, float], tuple[float, float], tuple[float, float], float, float] | None = None

        if f <= 6:
            # Menacing stalk: sword swept clearly forward-upward-diagonal so blade silhouette POPS!
            u = f / 6.0
            cx = E.lerp(132, 148, ease_in_out(u))
            cy = 160 + math.sin(f * 1.1) * 2.5
            body_rot = 0.12
            crouch = 0.52
            sword_ang = -0.34 + math.sin(f * 0.7) * 0.05
            sword_ox, sword_oy = 26, -2
            cloak_flare = 0.78 + 0.14 * math.sin(f * 0.9)
            abyss_charge = 0.48
            kneel = 0.0
            dur = 85
        elif f <= 10:
            # Deep coil anticipation
            u = (f - 7) / 3.0
            cx = E.lerp(148, 142, ease_in_out(u))
            cy = E.lerp(160, 174, ease_in_out(u))
            body_rot = E.lerp(0.12, 0.28, u)
            crouch = E.lerp(0.52, 0.95, u)
            sword_ang = E.lerp(-0.34, -1.85, ease_in_out(u))
            sword_ox, sword_oy = 18, -14 * u
            cloak_flare = E.lerp(0.80, 1.35, u)
            abyss_charge = E.lerp(0.55, 0.95, u)
            kneel = 0.22 * u
            dur = [65, 65, 70, 90][f - 7]
        elif f <= 17:
            # Heroic leaping somersault slam across the coliseum!
            u = (f - 11) / 6.0
            cx = E.lerp(142, 244, u)
            cy = 164 - math.sin(u * math.pi) * 86.0 + u * 8.0
            body_rot = u * math.pi * 2.0 + 0.12
            crouch = 0.55
            sword_ang = -1.85 + u * 3.1
            sword_ox, sword_oy = 24, -12
            cloak_flare = 1.6
            abyss_charge = 0.95
            kneel = 0.0
            dur = 60
            slash_arc = ((32, 20), (54, 3), (66, 23), min(1.0, u * 1.15), max(0.0, u - 0.55))
        elif f == 18:
            cx, cy = 246, 152
            body_rot = 0.36
            crouch = 0.45
            sword_ang = 1.32
            sword_ox, sword_oy = 28, 2
            cloak_flare = 1.75
            abyss_charge = 1.0
            kneel = 0.1
            dur = 55
            slash_arc = ((44, 5), (62, 10), (67, 27), 1.0, 0.32)
        elif f in (19, 20):
            # HIT-STOP FREEZE & COLOSSAL ABYSS SHOCKWAVE SLAM!
            cx, cy = 246, 168
            body_rot = 0.28
            crouch = 0.78
            sword_ang = 1.24
            sword_ox, sword_oy = 28, 10
            cloak_flare = 1.85 if f == 19 else 1.65
            abyss_charge = 1.0
            kneel = 0.85
            abyss_wave = 1.0 if f == 19 else 0.88
            impact_flash = 0.90 if f == 19 else 0.50
            chromatic = 2 if f == 19 else 1
            shake_x, shake_y = (2, -1) if f == 19 else (-1, 1)
            dur = 160 if f == 19 else 110
            slash_arc = ((48, 6), (64, 15), (68, 28), 1.0, 0.42)
        elif f <= 25:
            # Heavy crouch settle + expanding Abyss shockwave
            u = (f - 21) / 4.0
            cx, cy = 246, 168 - u * 6.0
            body_rot = E.lerp(0.28, 0.14, u)
            crouch = E.lerp(0.78, 0.55, u)
            sword_ang = E.lerp(1.24, -0.22, ease_in_out(u))
            sword_ox, sword_oy = 26, E.lerp(10, -2, u)
            cloak_flare = E.lerp(1.60, 0.90, u)
            abyss_charge = E.lerp(0.95, 0.55, u)
            kneel = E.lerp(0.85, 0.18, u)
            abyss_wave = max(0.0, 0.78 - u * 0.70)
            dur = 85
        else:
            # Swift Abyssal back-step dash back to start
            u = (f - 26) / 5.0
            cx = E.lerp(246, 132, ease_in_out(u))
            cy = 160 - math.sin(u * math.pi) * 20.0
            body_rot = E.lerp(0.14, 0.12, u)
            crouch = 0.52
            sword_ang = E.lerp(-0.22, -0.34, ease_in_out(u))
            sword_ox, sword_oy = 26, -2
            cloak_flare = 1.40 if 0.2 < u < 0.8 else 0.78
            abyss_charge = 0.62 if 0.2 < u < 0.8 else 0.48
            kneel = 0.0
            dur = 105

        durs.append(dur)

        canvas = E.AsciiCanvas(COLS, ROWS, bg=(6, 5, 16), aspect=ASP)
        canvas.fill_gradient_v((6, 5, 16), (18, 12, 34), 0, 29)
        canvas.fill_gradient_v((16, 10, 26), (8, 6, 14), 29, ROWS)
        canvas.add_stars(f, count=24, color=(150, 182, 236), max_y=11, seed=501)

        # Layer 1: Quiet background coliseum (edge_chars=False for clean depth separation!)
        canvas.composite_raster_ascii(
            bg_img, ramp=RAMP_BG, edge_chars=False,
            lum_floor=0.06, glow_thresh=0.72, glow_scale=0.30, bg_mix=0.28,
            x_off=shake_x // 2, y_off=shake_y // 2,
        )
        canvas.add_glow_radial(85.5, 6.4, 20.0, (148, 180, 246), strength=0.30, tint_bg=0.10)

        # Layer 2: Solid crisp Artorias + Abyssal impact pillar
        hero_img = Image.new("RGBA", (W_PX, H_PX), (0, 0, 0, 0))
        hdr = ImageDraw.Draw(hero_img)
        ix, iy = 286, 224
        if abyss_wave > 0.05:
            p_w = 24 + 46 * (1.0 - abyss_wave * 0.5)
            p_h = 188 * min(1.0, abyss_wave * 1.1)
            hdr.polygon([
                (ix - p_w * 0.52, iy + 6), (ix - p_w * 0.18, iy - p_h),
                (ix + 4, iy - p_h - 18), (ix + p_w * 0.24, iy - p_h + 12),
                (ix + p_w * 0.56, iy + 6),
            ], fill=rgba((112, 28, 198), int(185 * abyss_wave)))
            hdr.polygon([
                (ix - p_w * 0.22, iy + 4), (ix - 6, iy - p_h * 0.8),
                (ix + 8, iy - p_h * 0.72), (ix + p_w * 0.26, iy + 4),
            ], fill=rgba((224, 82, 255), int(215 * abyss_wave)))
            if f in (19, 20):
                hdr.ellipse([ix - 30, iy - 26, ix + 30, iy + 14], fill=rgba((255, 238, 255), 255))
            spread = 42 + (1.0 - abyss_wave) * 128
            for sgn in (-1, 1):
                for k in range(2):
                    sx = ix + sgn * (spread * (0.48 + 0.36 * k))
                    sh = (24 + 34 * abyss_wave) * (1.0 - k * 0.26)
                    hdr.polygon([(sx - 11, iy + 6), (sx + sgn * 7, iy - sh), (sx + 13, iy + 6)],
                                fill=rgba((182, 62, 250) if k == 0 else (106, 30, 184), int(230 * abyss_wave)))

        _hilt_p, tip_p = _draw_artorias(
            hero_img, cx, cy, t_phase,
            body_rot=body_rot, crouch=crouch, sword_ang=sword_ang,
            sword_ox=sword_ox, sword_oy=sword_oy,
            cloak_flare=cloak_flare, abyss_charge=abyss_charge, kneel=kneel,
        )

        # Solid shaded hero composite (high edge_thresh -> clean solid armor planes!)
        canvas.composite_raster_ascii(
            hero_img, ramp=RAMP_SOLID, edge_chars=True, edge_thresh=0.46,
            lum_floor=0.05, glow_thresh=0.58, glow_scale=0.62, bg_mix=0.48,
            x_off=shake_x, y_off=shake_y,
        )

        if slash_arc is not None:
            p0, p1, p2, prog, tail = slash_arc
            canvas.draw_bezier_slash(
                p0, p1, p2, color_outer=(168, 52, 250), color_core=(255, 240, 255),
                max_width=2.3, progress=prog, tail=tail, glow=0.85,
            )

        canvas.add_glow_radial(tip_p[0] / 4.0, tip_p[1] / (4.0 * ASP), 9.5, (192, 68, 255), strength=0.38 * abyss_charge, tint_bg=0.10)
        if abyss_wave > 0.05:
            canvas.add_glow_radial(ix / 4.0, iy / (4.0 * ASP) - 2.5, 24.0, (202, 72, 255), strength=0.78 * abyss_wave, tint_bg=0.22)
        if f in (19, 20, 21):
            rng_k = random.Random(404 + f)
            for _ in range(20 if f == 19 else 12):
                sx = int(ix / 4.0 + rng_k.uniform(-22, 22))
                sy = int(26 + rng_k.uniform(-14, 2))
                canvas.set_cell(sx, sy, rng_k.choice(["*", "+", "/", "\\"]), (255, 228, 255), glow=0.72)

        # Gentle drifting purple ash (fewer, calmer -> cleaner & tighter GIF)
        rng_ash = random.Random(155)
        for i in range(20):
            bx = rng_ash.uniform(0, COLS)
            by = rng_ash.uniform(0, 30)
            ax = int((bx - f * rng_ash.uniform(0.3, 0.7)) % COLS)
            ay = int((by + f * rng_ash.uniform(0.3, 0.6)) % 30)
            if canvas.chars[ay, ax] == 32:
                canvas.set_cell(ax, ay, "." if i % 2 else "*", (178, 96, 236), glow=0.18)

        draw_gothic_frame(canvas, accent=(162, 134, 198), dim=(82, 64, 114))
        draw_boss_bar(
            canvas, "KNIGHT ARTORIAS",
            hp_ratio=0.78, chip_ratio=0.83 if 19 <= f <= 24 else None,
            name_rgb=(244, 230, 194), border_rgb=(162, 136, 98),
            pulse=impact_flash * 0.65,
        )

        if f == 19:
            key_canvas = canvas.copy()

        im = E.render_canvas(
            canvas, font_size=FONT_SIZE, scanlines=0.12,
            bloom_strength=0.60, bloom_radius=7.5, chromatic=chromatic,
            vignette=0.28, grain=0.0, frame_seed=f,
            tint_rgb=(210, 148, 255) if impact_flash > 0.6 else None,
            tint_alpha=0.09 if impact_flash > 0.6 else 0.0,
        )
        frames_pil.append(im)
        if f in (3, 19, 24):
            qa_imgs.append(im)

    assert key_canvas is not None
    meta = E.export_piece(
        ROOT, "05_artorias_abysswalker",
        "Knight Artorias — The Abysswalker",
        CATEGORY,
        "Lore-accurate Knight Artorias in the moonlit Oolacile coliseum: pointed wolf-crested helm, flowing cobalt-blue plume, broken limp left arm, and greatsword trailing swirling Abyssal violet-magenta flames into a devastating somersault slam.",
        frames_pil, key_canvas, durations_ms=durs, colors=160,
        tags=["artorias", "abysswalker", "oolacile", "boss", "dark-souls"],
    )
    return meta, [("05_artorias", qa_imgs)]


# ---------------------------------------------------------------------------
# PIECE 6: ORNSTEIN & SMOUGH — ANOR LONDO
# ---------------------------------------------------------------------------
def _anor_londo_bg_layer() -> Image.Image:
    """Muted deep golden cathedral architecture so Ornstein & Smough pop cleanly!"""
    img = Image.new("RGBA", (W_PX, H_PX), (0, 0, 0, 0))
    dr = ImageDraw.Draw(img)

    # Dark recessed sandstone/gold cathedral pillars (kept LOW contrast!)
    pil_dark = (34, 24, 14)
    pil_mid = (58, 42, 24)
    pil_rim = (106, 80, 44)

    # Tall stained-glass rose window centered high between the bosses
    wx, wy, ww = 208, 12, 86
    dr.ellipse([wx - ww // 2, wy, wx + ww // 2, wy + ww], fill=rgba((18, 14, 18), 255))
    dr.rectangle([wx - ww // 2, wy + ww // 2, wx + ww // 2, 168], fill=rgba((18, 14, 18), 255))
    # Soft warm stained-glass glow (subtle so bosses stay brighter!)
    dr.ellipse([wx - 34, wy + 10, wx + 34, wy + 78], fill=rgba((158, 124, 64), 210))
    dr.ellipse([wx - 22, wy + 22, wx + 22, wy + 66], fill=rgba((214, 180, 108), 235))
    for ox in [-34, -14, 14, 34]:
        col = (142, 92, 52) if abs(ox) > 20 else (186, 152, 92)
        dr.rectangle([wx + ox - 5, wy + 68, wx + ox + 5, 162], fill=rgba(col, 175))
    # Gothic mullions
    for ox in [-22, 0, 22]:
        dr.line([(wx + ox, wy + 12), (wx + ox, 168)], fill=rgba((28, 18, 12), 255), width=3)
    dr.line([(wx - 42, 74), (wx + 42, 74)], fill=rgba((28, 18, 12), 255), width=3)
    dr.arc([wx - ww // 2 - 2, wy - 2, wx + ww // 2 + 2, wy + ww + 2], 180, 360, fill=rgba(pil_rim, 200), width=3)

    # Very soft angled cathedral sunbeam wash (subtle!)
    dr.polygon([(180, 56), (236, 56), (296, 224), (120, 224)], fill=rgba((192, 152, 82), 24))

    # Flanking Anor Londo marble columns on far sides
    for px, pw, rim_r in [(20, 28, True), (46, 18, True), (370, 18, False), (396, 28, False)]:
        dr.rectangle([px - pw // 2, 0, px + pw // 2, 224], fill=rgba(pil_mid, 255))
        sh = px - pw // 2 if rim_r else px
        dr.rectangle([sh, 0, sh + pw // 2, 224], fill=rgba(pil_dark, 255))
        rx = px + pw // 2 if rim_r else px - pw // 2
        dr.line([(rx, 0), (rx, 224)], fill=rgba(pil_rim, 200), width=2)

    # Calm low-contrast checkered marble floor (ends at y=226 above boss bar)
    y_rows = [208, 218, 228]
    for ry in range(len(y_rows) - 1):
        ya, yb = y_rows[ry], y_rows[ry + 1]
        sa = (ya - 170) / 80.0
        sb = (yb - 170) / 80.0
        for ci in range(-6, 7):
            xa0, xa1 = 208 + (ci * 56) * sa, 208 + ((ci + 1) * 56) * sa
            xb0, xb1 = 208 + (ci * 56) * sb, 208 + ((ci + 1) * 56) * sb
            col = (68, 52, 34) if (ry + ci) % 2 == 0 else (30, 22, 16)
            dr.polygon([(xa0, ya), (xa1, ya), (xb1, yb), (xb0, yb)], fill=rgba(col, 255))
    dr.line([(0, 208), (W_PX, 208)], fill=rgba(pil_rim, 160), width=2)
    return img


def _draw_ornstein(
    img: Image.Image,
    cx: float,
    cy: float,
    t_phase: float,
    lunge: float = 0.0,
    charge: float = 0.3,
) -> tuple[tuple[float, float], tuple[float, float]]:
    """Sleek tall Dragonslayer Ornstein in bright lemon-gold lion armor + vibrant crimson plume."""
    dr = ImageDraw.Draw(img)
    gold_dark = (158, 108, 32)
    gold_mid = (232, 184, 68)
    gold_hi = (255, 248, 198)
    plume_dark = (176, 22, 34)
    plume_hi = (255, 68, 76)

    lean = lunge * 20.0
    hip_x, hip_y = cx - lean * 0.2, cy + 16 + lunge * 6
    sh_x, sh_y = cx + lean * 0.5, cy - 28 + lunge * 8
    head_x, head_y = cx + lean * 0.78, cy - 52 + lunge * 10

    # Long bold scarlet crimson plume
    draw_ribbon(
        dr, head_x - 8, head_y - 16,
        -60 - lunge * 24, 14 - lunge * 10,
        base_w=18, tip_w=6,
        phase=t_phase * 4.4, amp=7 + 5 * lunge, freq=3.6,
        fill=plume_dark, rim=plume_hi, segs=9, alpha=255,
    )

    # Agile fencing legs
    draw_thick_capsule(dr, hip_x - 6, hip_y, hip_x - 20 - lunge * 10, hip_y + 24, 14, gold_dark, rim=gold_mid)
    draw_thick_capsule(dr, hip_x - 20 - lunge * 10, hip_y + 24, hip_x - 30 - lunge * 18, 224, 11, gold_mid, rim=gold_hi)
    draw_thick_capsule(dr, hip_x + 8, hip_y, hip_x + 22 + lunge * 12, hip_y + 20, 14, gold_mid, rim=gold_hi)
    draw_thick_capsule(dr, hip_x + 22 + lunge * 12, hip_y + 20, hip_x + 26 + lunge * 18, 224, 11, gold_mid, rim=gold_hi)

    # Flared tassets
    draw_shaded_poly(dr, [
        (hip_x - 18, hip_y - 4), (hip_x + 18, hip_y - 4),
        (hip_x + 24, hip_y + 22), (hip_x - 24, hip_y + 22),
    ], gold_dark, hi_edges=[(1, 2)], rim=gold_hi, rim_w=2)

    # Gleaming gold lion cuirass
    draw_shaded_poly(dr, [
        (sh_x - 20, sh_y), (sh_x + 20, sh_y - 2),
        (hip_x + 14, hip_y + 2), (hip_x - 12, hip_y + 2),
    ], gold_mid, hi_edges=[(0, 1), (1, 2)], rim=gold_hi, rim_w=3)

    # Pointed gold pauldrons
    draw_shaded_poly(dr, [(sh_x - 30, sh_y + 8), (sh_x - 16, sh_y - 10), (sh_x - 4, sh_y + 4), (sh_x - 16, sh_y + 14)],
                     gold_mid, hi_edges=[(0, 1), (1, 2)], rim=gold_hi, rim_w=2)
    draw_shaded_poly(dr, [(sh_x + 8, sh_y - 12), (sh_x + 30, sh_y - 2), (sh_x + 22, sh_y + 12), (sh_x + 6, sh_y + 4)],
                     gold_mid, hi_edges=[(0, 1), (1, 2)], rim=gold_hi, rim_w=2)

    # Lion-crested helm
    helm = [
        (head_x - 14, head_y + 10), (head_x - 14, head_y - 12),
        (head_x - 5, head_y - 26), (head_x + 4, head_y - 16),
        (head_x + 12, head_y - 22), (head_x + 18, head_y - 6),
        (head_x + 24, head_y + 3), (head_x + 10, head_y + 12),
    ]
    draw_shaded_poly(dr, helm, gold_mid, hi_edges=[(2, 3), (4, 5), (5, 6)], rim=gold_hi, rim_w=3)
    dr.line([(head_x + 5, head_y - 5), (head_x + 17, head_y - 2)], fill=rgba((28, 16, 12), 255), width=4)
    dr.ellipse([head_x + 10, head_y - 6, head_x + 14, head_y - 2], fill=rgba((140, 248, 255), 255))

    # Dragonslayer Spear
    hand_x = sh_x + 22 + lunge * 22
    hand_y = sh_y + 18 - lunge * 4
    draw_thick_capsule(dr, sh_x + 14, sh_y + 2, hand_x, hand_y, 11, gold_mid, rim=gold_hi)
    ang = -0.10 + (1.0 - lunge) * -0.14

    def P(lx: float, ly: float) -> tuple[float, float]:
        return rot_pt(hand_x + lx, hand_y + ly, hand_x, hand_y, ang)

    butt, lug, tip = P(-40, 0), P(72, 0), P(108, 0)
    dr.line([butt, lug], fill=rgba((188, 148, 62), 255), width=6)
    dr.polygon([P(66, -13), P(74, -5), P(72, 0), P(74, 5), P(66, 13), P(69, 0)], fill=rgba(gold_hi, 255))
    dr.polygon([P(70, -7), tip, P(70, 7)], fill=rgba((230, 252, 255), 255))

    if charge > 0.15:
        rng_l = random.Random(int(t_phase * 8) + 33)
        pts_l = [P(28, 0)]
        for k in range(1, 6):
            pts_l.append(P(28 + (k / 5.0) * 82, rng_l.uniform(-1, 1) * (6 + 10 * charge)))
        dr.line(pts_l, fill=rgba((82, 232, 255), 255), width=4)
        dr.line(pts_l, fill=rgba((255, 255, 240), 255), width=2)

    return lug, tip


def _draw_smough(
    img: Image.Image,
    cx: float,
    cy: float,
    hammer_ang: float = -1.95,
    slam: float = 0.0,
) -> tuple[float, float, tuple[float, float]]:
    """Colossal wide Executioner Smough in warm burnished copper-brass armor."""
    dr = ImageDraw.Draw(img)
    br_dark = (104, 56, 22)
    br_mid = (182, 114, 42)
    br_hi = (250, 206, 118)

    drop = slam * 20.0
    # Massive brass legs
    draw_thick_capsule(dr, cx - 24, cy + 44 + drop * 0.3, cx - 30, 222, 24, br_dark, rim=br_mid)
    draw_thick_capsule(dr, cx + 22, cy + 44 + drop * 0.3, cx + 26, 222, 24, br_mid, rim=br_hi)
    dr.ellipse([cx - 48, 212, cx - 12, 228], fill=rgba(br_mid, 255))
    dr.ellipse([cx + 10, 212, cx + 44, 228], fill=rgba(br_mid, 255))

    # Colossal bulbous brass belly & chest
    bx0, by0, bx1, by1 = cx - 48, cy - 34 + drop, cx + 48, cy + 52 + drop * 0.6
    dr.ellipse([bx0, by0, bx1, by1], fill=rgba(br_mid, 255))
    dr.ellipse([bx0 + 18, by0 + 12, bx1 - 4, by1 - 4], fill=rgba(br_dark, 115))
    dr.arc([bx0 + 2, by0 + 2, bx1 - 2, by1 - 2], 145, 275, fill=rgba(br_hi, 245), width=5)
    dr.line([(cx - 44, cy + 18 + drop * 0.75), (cx + 44, cy + 18 + drop * 0.75)], fill=rgba(br_hi, 210), width=3)

    # Huge brass dome pauldrons
    dr.ellipse([cx - 64, cy - 38 + drop, cx - 22, cy + 6 + drop], fill=rgba(br_mid, 255))
    dr.arc([cx - 64, cy - 38 + drop, cx - 22, cy + 6 + drop], 150, 290, fill=rgba(br_hi, 240), width=4)
    dr.ellipse([cx + 22, cy - 38 + drop, cx + 64, cy + 6 + drop], fill=rgba(br_dark, 255))
    dr.arc([cx + 22, cy - 38 + drop, cx + 64, cy + 6 + drop], 190, 310, fill=rgba(br_hi, 210), width=3)

    # Executioner dome helm + iconic collar rings + peeking eyes
    hx, hy = cx - 4, cy - 48 + drop
    for ry, rw in [(hy + 16, 20), (hy + 10, 17)]:
        dr.ellipse([hx - rw, ry - 4, hx + rw, ry + 5], fill=rgba(br_mid, 255))
    dr.ellipse([hx - 16, hy - 22, hx + 16, hy + 8], fill=rgba(br_mid, 255))
    dr.arc([hx - 16, hy - 22, hx + 16, hy + 8], 135, 300, fill=rgba(br_hi, 240), width=3)
    dr.ellipse([hx - 7, hy + 9, hx - 3, hy + 12], fill=rgba((255, 226, 136), 255))
    dr.ellipse([hx + 1, hy + 9, hx + 5, hy + 12], fill=rgba((255, 226, 136), 255))
    dr.polygon([(hx - 5, hy - 20), (hx, hy - 34), (hx + 5, hy - 20)], fill=rgba(br_hi, 255))

    # Executioner arms + colossal Great Hammer
    hand_x = cx - 32 + math.cos(hammer_ang) * 24
    hand_y = cy - 14 + drop + math.sin(hammer_ang) * 16
    draw_thick_capsule(dr, cx - 42, cy - 20 + drop, hand_x, hand_y, 18, br_mid, rim=br_hi)

    def HP(lx: float, ly: float) -> tuple[float, float]:
        return rot_pt(hand_x + lx, hand_y + ly, hand_x, hand_y, hammer_ang)

    dr.line([HP(-30, 0), HP(86, 0)], fill=rgba(br_dark, 255), width=11)
    dr.line([HP(-30, 0), HP(86, 0)], fill=rgba(br_hi, 220), width=3)
    drum = [HP(64, -26), HP(104, -26), HP(110, -12), HP(110, 12), HP(104, 26), HP(64, 26), HP(58, 12), HP(58, -12)]
    draw_shaded_poly(dr, drum, br_mid, hi_edges=[(0, 1), (5, 6), (6, 7), (7, 0)], rim=br_hi, rim_w=3)
    dr.line([HP(84, -26), HP(84, 26)], fill=rgba(br_hi, 235), width=4)
    return hand_x, hand_y, HP(84, 0)


def build_ornstein_smough() -> tuple[dict, list[tuple[str, list[Image.Image]]]]:
    print("Building 06_ornstein_and_smough...")
    bg_img = _anor_londo_bg_layer()
    total_frames = 32
    frames_pil: list[Image.Image] = []
    durs: list[int] = []
    key_canvas: E.AsciiCanvas | None = None
    qa_imgs: list[Image.Image] = []

    for f in range(total_frames):
        t_phase = f * 0.45
        chromatic = 0
        shake_x, shake_y = 0, 0
        lightning_bolt = 0.0
        hammer_wave = 0.0
        flash_col: RGB | None = None
        flash_a = 0.0

        if f <= 3:
            orn_x, orn_lunge, orn_chg = 96, 0.05, 0.35
            sm_x, sm_ang, sm_slam = 318, -1.96, 0.0
            dur = 90
        elif f <= 7:
            u = (f - 4) / 3.0
            orn_x, orn_lunge, orn_chg = E.lerp(96, 86, ease_in_out(u)), -0.08 * u, E.lerp(0.35, 1.0, u)
            sm_x, sm_ang, sm_slam = 318, -1.96 - 0.1 * u, 0.0
            dur = 70
        elif f <= 10:
            u = (f - 8) / 2.0
            orn_x = E.lerp(88, 128, ease_out_cubic(u))
            orn_lunge = 0.92 if f >= 9 else 0.6
            orn_chg = 1.0
            lightning_bolt = 1.0 if f == 9 else (0.65 if f == 10 else 0.35)
            sm_x, sm_ang, sm_slam = 318, -2.06, 0.0
            if f == 9:
                chromatic = 2
                shake_x = -2
                flash_col, flash_a = (150, 232, 255), 0.10
            dur = [55, 130, 95][f - 8]
        elif f <= 15:
            u = (f - 11) / 4.0
            orn_x = E.lerp(128, 96, ease_in_out(u))
            orn_lunge = E.lerp(0.85, 0.0, ease_in_out(u))
            orn_chg = E.lerp(0.9, 0.25, u)
            sm_x = E.lerp(318, 304, ease_in_out(u))
            sm_ang = E.lerp(-2.06, -1.24, ease_in_out(u))
            sm_slam = 0.0
            dur = 85
        elif f <= 18:
            u = (f - 16) / 2.0
            orn_x, orn_lunge, orn_chg = 96, -0.06, 0.25
            sm_x = E.lerp(304, 298, u)
            sm_ang = E.lerp(-1.24, 2.75, ease_in_cubic(u))
            sm_slam = u * 0.7
            dur = 65
        elif f <= 21:
            orn_x, orn_lunge, orn_chg = 94, -0.10, 0.32
            sm_x, sm_ang, sm_slam = 298, 2.92, 1.0
            hammer_wave = 1.0 if f == 19 else (0.85 if f == 20 else 0.65)
            if f == 19:
                chromatic = 2
                shake_x, shake_y = 2, -2
                flash_col, flash_a = (255, 224, 134), 0.11
            elif f == 20:
                chromatic = 1
                shake_x, shake_y = -1, 1
            dur = [160, 100, 90][f - 19]
        elif f <= 26:
            u = (f - 22) / 4.0
            orn_x, orn_lunge, orn_chg = 96, E.lerp(-0.10, 0.0, u), 0.30
            sm_x, sm_ang, sm_slam = E.lerp(298, 308, u), 2.92, E.lerp(1.0, 0.5, u)
            hammer_wave = max(0.0, 0.62 - u * 0.58)
            dur = 90
        else:
            u = (f - 27) / 4.0
            orn_x, orn_lunge, orn_chg = 96, 0.05 * u, 0.35
            sm_x = E.lerp(308, 318, ease_in_out(u))
            sm_ang = E.lerp(2.92, -1.96, ease_in_out(u))
            sm_slam = E.lerp(0.5, 0.0, ease_in_out(u))
            dur = 95

        durs.append(dur)

        # Deep warm cathedral interior (dark behind bosses so gold armor gleams!)
        canvas = E.AsciiCanvas(COLS, ROWS, bg=(12, 8, 6), aspect=ASP)
        canvas.fill_gradient_v((16, 10, 7), (26, 16, 10), 0, 28)
        canvas.fill_gradient_v((20, 14, 10), (10, 7, 6), 28, ROWS)

        canvas.composite_raster_ascii(
            bg_img, ramp=RAMP_BG, edge_chars=False,
            lum_floor=0.06, glow_thresh=0.68, glow_scale=0.35, bg_mix=0.28,
        )
        canvas.add_glow_radial(52.0, 7.6, 20.0, (238, 198, 112), strength=0.32, tint_bg=0.10)

        hero_img = Image.new("RGBA", (W_PX, H_PX), (0, 0, 0, 0))
        hdr = ImageDraw.Draw(hero_img)

        if hammer_wave > 0.05:
            ix, iy = 214, 224
            spread = 28 + (1.0 - hammer_wave) * 124
            hdr.ellipse([ix - spread, iy - 14, ix + spread, iy + 14],
                        outline=rgba((255, 228, 132), int(235 * hammer_wave)), width=5)
            hdr.polygon([
                (ix - 30, iy + 4), (ix - 8, iy - 120 * hammer_wave),
                (ix + 10, iy - 108 * hammer_wave), (ix + 32, iy + 4),
            ], fill=rgba((255, 206, 86), int(160 * hammer_wave)))
            if f in (19, 20):
                hdr.ellipse([ix - 28, iy - 18, ix + 28, iy + 14], fill=rgba((255, 250, 214), 255))

        lug_p, tip_p = _draw_ornstein(hero_img, orn_x, 158, t_phase, lunge=orn_lunge, charge=orn_chg)
        _, _, _ = _draw_smough(hero_img, sm_x, 154, hammer_ang=sm_ang, slam=sm_slam)

        if lightning_bolt > 0.05:
            rng_z = random.Random(700 + f * 3)
            zpts = [lug_p, tip_p]
            for k in range(1, 5):
                zx = E.lerp(tip_p[0], min(272, tip_p[0] + 64), k / 4.0)
                zy = tip_p[1] + rng_z.uniform(-16, 16)
                zpts.append((zx, zy))
            hdr.line(zpts, fill=rgba((76, 228, 255), int(255 * lightning_bolt)), width=8)
            hdr.line(zpts, fill=rgba((255, 252, 224), int(255 * lightning_bolt)), width=3)

        canvas.composite_raster_ascii(
            hero_img, ramp=RAMP_SOLID, edge_chars=True, edge_thresh=0.48,
            lum_floor=0.05, glow_thresh=0.60, glow_scale=0.58, bg_mix=0.46,
            x_off=shake_x, y_off=shake_y,
        )

        canvas.add_glow_radial(tip_p[0] / 4.0, tip_p[1] / (4.0 * ASP), 9.0, (92, 234, 255), strength=0.38 * orn_chg, tint_bg=0.10)
        if lightning_bolt > 0.05:
            canvas.add_glow_segment(
                tip_p[0] / 4.0, tip_p[1] / (4.0 * ASP),
                min(68, tip_p[0] / 4.0 + 14), tip_p[1] / (4.0 * ASP),
                radius=9.0, color=(92, 238, 255), strength=0.78 * lightning_bolt, tint_bg=0.20,
            )

        if hammer_wave > 0.05:
            canvas.add_glow_radial(53.5, 28.0, 24.0, (255, 206, 78), strength=0.78 * hammer_wave, tint_bg=0.22)
            rng_g = random.Random(333 + f)
            for _ in range(18):
                sx = int(53 + rng_g.uniform(-28, 28))
                sy = int(28 + rng_g.uniform(-14, 1))
                canvas.set_cell(sx, sy, rng_g.choice(["*", "+", "^"]), (255, 240, 168), glow=0.74)

        draw_gothic_frame(canvas, accent=(214, 178, 96), dim=(118, 88, 44))
        draw_boss_bar(
            canvas, "DRAGONSLAYER ORNSTEIN & SMOUGH",
            hp_ratio=0.74, chip_ratio=0.80 if (f in (9, 10, 19, 20)) else None,
            name_rgb=(250, 234, 186), border_rgb=(196, 156, 78),
            pulse=max(lightning_bolt, hammer_wave) * 0.60,
        )

        if f == 19:
            key_canvas = canvas.copy()

        im = E.render_canvas(
            canvas, font_size=FONT_SIZE, scanlines=0.12,
            bloom_strength=0.58, bloom_radius=7.5, chromatic=chromatic,
            vignette=0.28, grain=0.0, frame_seed=f,
            tint_rgb=flash_col, tint_alpha=flash_a,
        )
        frames_pil.append(im)
        if f in (9, 19, 25):
            qa_imgs.append(im)

    assert key_canvas is not None
    meta = E.export_piece(
        ROOT, "06_ornstein_and_smough",
        "Ornstein & Smough — Anor Londo",
        CATEGORY,
        "Dragonslayer Ornstein and Executioner Smough in the sunlit Anor Londo cathedral beneath the golden stained-glass rose window, alternating crackling cyan-gold spear lightning lunges with colossal golden hammer ground slams.",
        frames_pil, key_canvas, durations_ms=durs, colors=160,
        tags=["ornstein", "smough", "anor-londo", "cathedral", "boss", "dark-souls"],
    )
    return meta, [("06_ornstein_smough", qa_imgs)]


# ---------------------------------------------------------------------------
# PIECE 7: GWYN, LORD OF CINDER
# ---------------------------------------------------------------------------
def _kiln_bg_layer() -> Image.Image:
    """Kiln of the First Flame: dark melted pillars & blazing amber eclipse framed cleanly behind Gwyn's crown!"""
    img = Image.new("RGBA", (W_PX, H_PX), (0, 0, 0, 0))
    dr = ImageDraw.Draw(img)

    # Giant blazing amber eclipse raised high to halo Gwyn's crown & shoulders cleanly!
    ex, ey = 208, 76
    dr.ellipse([ex - 86, ey - 86, ex + 86, ey + 86], fill=rgba((118, 38, 12), 90))
    dr.ellipse([ex - 68, ey - 68, ex + 68, ey + 68], fill=rgba((212, 88, 22), 185))
    dr.ellipse([ex - 56, ey - 56, ex + 56, ey + 56], fill=rgba((255, 184, 62), 245))
    # Wide dark charred interior core framing Gwyn's crowned head cleanly!
    dr.ellipse([ex - 47, ey - 47, ex + 47, ey + 47], fill=rgba((14, 7, 7), 255))

    # Melted leaning blackened pillars along far outer edges (clean center space!)
    pillars = [
        [(10, 228), (18, 24), (48, 36), (42, 228)],
        [(62, 226), (72, 96), (94, 104), (88, 226)],
        [(322, 226), (316, 100), (340, 92), (348, 226)],
        [(366, 228), (374, 30), (404, 22), (396, 228)],
    ]
    for i, poly in enumerate(pillars):
        dr.polygon(poly, fill=rgba((26, 17, 15), 255))
        edge = (poly[2], poly[3]) if i < 2 else (poly[0], poly[1])
        dr.line([edge[0], edge[1]], fill=rgba((172, 82, 28), 210), width=3)

    # Low charred ash horizon line (stops cleanly above boss bar!)
    mound = [(0, 224), (84, 214), (208, 222), (332, 214), (416, 224), (416, H_PX), (0, H_PX)]
    dr.polygon(mound, fill=rgba((24, 17, 16), 255))
    dr.line(mound[:-2], fill=rgba((116, 66, 36), 190), width=2)
    return img


def _draw_gwyn(
    img: Image.Image,
    cx: float,
    cy: float,
    t_phase: float,
    torso_twist: float = 0.0,
    sword_ang: float = 2.65,
    sword_ox: float = 22.0,
    sword_oy: float = 16.0,
    fire_power: float = 0.65,
    wind_flare: float = 1.0,
) -> tuple[tuple[float, float], tuple[float, float]]:
    """Majestic Gwyn, Lord of Cinder with dark gold crown, full white mane & beard, fiery greatsword."""
    dr = ImageDraw.Draw(img)

    robe_dark = (40, 28, 30)
    robe_mid = (84, 36, 30)
    robe_rim = (212, 134, 62)
    gold_dark = (178, 122, 38)
    gold_hi = (255, 224, 122)
    hair_shade = (192, 184, 176)
    hair_hi = (255, 248, 236)
    fire_dark = (198, 56, 16)
    fire_mid = (255, 146, 28)
    fire_hot = (255, 232, 108)
    fire_core = (255, 255, 238)

    sh_x, sh_y = cx + torso_twist * 8, cy - 26
    head_x, head_y = cx + torso_twist * 10, cy - 56

    # Sweeping dark royal mantle cape billowing dramatically left
    draw_ribbon(
        dr, sh_x - 18, sh_y + 4,
        -88 - 28 * wind_flare, 68 - 12 * wind_flare,
        base_w=44, tip_w=16,
        phase=t_phase * 3.5, amp=9 + 6 * wind_flare, freq=3.2,
        fill=robe_dark, rim=robe_rim, segs=10, alpha=250,
    )

    # Tall regal scorched royal robes reaching cleanly to ash mound (y=226)
    robe = [
        (sh_x - 28, sh_y), (sh_x + 28, sh_y),
        (cx + 38, 224), (cx + 12, 218), (cx, 226), (cx - 16, 218), (cx - 42, 224),
    ]
    draw_shaded_poly(dr, robe, robe_dark, hi_edges=[(0, 1), (1, 2), (6, 0)], rim=robe_rim, rim_w=3)
    sash = [(sh_x - 10, sh_y + 6), (sh_x + 12, sh_y + 6), (cx + 18, 210), (cx - 12, 210)]
    draw_shaded_poly(dr, sash, robe_mid, hi_edges=[(0, 1), (1, 2)], rim=gold_hi, rim_w=2)
    dr.line([(sh_x - 22, sh_y + 4), (sh_x + 22, sh_y + 4)], fill=rgba(gold_hi, 240), width=5)

    # Flowing wild white mane & parted royal beard
    draw_ribbon(
        dr, head_x - 6, head_y - 4,
        -52 - 18 * wind_flare, 18,
        base_w=24, tip_w=8,
        phase=t_phase * 4.2, amp=6 + 4 * wind_flare, freq=3.8,
        fill=hair_shade, rim=hair_hi, segs=9, alpha=255,
    )
    dr.ellipse([head_x - 13, head_y - 14, head_x + 13, head_y + 12], fill=rgba((28, 18, 18), 255))
    dr.ellipse([head_x + 2, head_y - 5, head_x + 7, head_y - 1], fill=rgba(fire_hot, 255))
    dr.ellipse([head_x - 6, head_y - 5, head_x - 1, head_y - 1], fill=rgba(fire_hot, 230))
    draw_ribbon(
        dr, head_x + 2, head_y + 9,
        -18 - 10 * wind_flare, 50,
        base_w=24, tip_w=6,
        phase=t_phase * 3.9 + 0.8, amp=5 + 4 * wind_flare, freq=3.2,
        fill=hair_hi, rim=fire_hot, segs=8, alpha=255,
    )

    # Iconic tall pointed DARK GOLD CROWN centered cleanly inside eclipse core!
    crown = [
        (head_x - 14, head_y - 10),
        (head_x - 17, head_y - 26),
        (head_x - 9, head_y - 18),
        (head_x - 4, head_y - 34),
        (head_x + 1, head_y - 20),
        (head_x + 6, head_y - 36),
        (head_x + 11, head_y - 19),
        (head_x + 17, head_y - 29),
        (head_x + 15, head_y - 10),
    ]
    draw_shaded_poly(dr, crown, gold_dark, hi_edges=[(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 7), (7, 8)], rim=gold_hi, rim_w=2)

    # Sword arm + massive Great Lord Greatsword engulfed in roaring golden-orange fire!
    hand_x = sh_x + sword_ox
    hand_y = sh_y + sword_oy
    draw_thick_capsule(dr, sh_x + 16, sh_y + 6, hand_x, hand_y, 14, robe_mid, rim=robe_rim)
    hilt_p, tip_p = draw_greatsword(
        dr, hand_x, hand_y, sword_ang,
        blade_len=118.0, blade_w=13.0, guard_w=38.0,
        blade_col=(255, 198, 72), edge_col=(255, 250, 214), core_col=(255, 255, 248),
        hilt_col=(146, 98, 34), jagged=False, pommel_col=gold_hi,
    )

    bx, by = tip_p[0] - hilt_p[0], tip_p[1] - hilt_p[1]
    blen = max(1.0, math.hypot(bx, by))
    nx, ny = -by / blen, bx / blen
    for i in range(10):
        u = 0.10 + 0.86 * (i / 9.0)
        fx, fy = hilt_p[0] + bx * u, hilt_p[1] + by * u
        flick = math.sin(t_phase * 7.5 + i * 1.1) * (4 + 6 * fire_power)
        rise = -4.0 - 12.0 * fire_power * (0.4 + 0.6 * abs(math.sin(t_phase * 5.2 + i)))
        px, py = fx + nx * flick, fy + ny * flick * 0.4 + rise
        rad = 4.5 + 6.0 * math.sin(u * math.pi) * (0.55 + 0.5 * fire_power)
        col = fire_core if i % 4 == 0 else (fire_hot if i % 2 == 0 else (fire_mid if i % 3 == 0 else fire_dark))
        dr.ellipse([px - rad, py - rad, px + rad, py + rad], fill=rgba(col, int(205 + 45 * fire_power)))

    return hilt_p, tip_p


def build_gwyn() -> tuple[dict, list[tuple[str, list[Image.Image]]]]:
    print("Building 07_gwyn_lord_of_cinder...")
    bg_img = _kiln_bg_layer()
    total_frames = 32
    frames_pil: list[Image.Image] = []
    durs: list[int] = []
    key_canvas: E.AsciiCanvas | None = None
    qa_imgs: list[Image.Image] = []

    for f in range(total_frames):
        t_phase = f * 0.44
        chromatic = 0
        shake_x, shake_y = 0, 0
        impact_fire = 0.0
        slash_arc: tuple[tuple[float, float], tuple[float, float], tuple[float, float], float, float] | None = None

        if f <= 5:
            # Majestic brooding poise — flaming greatsword diagonal lower-right clear of eclipse!
            cx, cy = 208, 138 + math.sin(f * 0.9) * 2.0
            twist = 0.0
            sw_ang = 0.46 + math.sin(f * 0.7) * 0.04
            sw_ox, sw_oy = 26, 22
            fire_p, wind_f = 0.72, 0.92
            dur = 85
        elif f <= 8:
            u = (f - 6) / 2.0
            cx, cy = E.lerp(208, 222, u), 138
            twist = E.lerp(0.0, 0.65, u)
            sw_ang = E.lerp(0.46, -0.45, ease_in_out(u))
            sw_ox, sw_oy = 28, E.lerp(22, 6, u)
            fire_p, wind_f = 0.95, 1.3
            dur = 70
        elif f <= 12:
            # Blazing horizontal greatsword sweep!
            u = (f - 9) / 3.0
            cx, cy = E.lerp(222, 196, ease_out_cubic(u)), 140
            twist = E.lerp(0.65, -0.85, ease_out_cubic(u))
            sw_ang = E.lerp(-0.45, 3.02, ease_out_cubic(u))
            sw_ox, sw_oy = E.lerp(28, -22, u), 16
            fire_p, wind_f = 1.15, 1.55
            slash_arc = ((88, 18), (52, 23), (14, 17), min(1.0, 0.55 + u * 0.45), max(0.0, u - 0.50))
            if f == 10:
                chromatic = 2
                shake_x = -2
                impact_fire = 0.62
            dur = [50, 120, 70, 80][f - 9]
        elif f <= 16:
            u = (f - 13) / 3.0
            cx, cy = E.lerp(196, 208, ease_in_out(u)), 138
            twist = E.lerp(-0.85, 0.2, u)
            sw_ang = E.lerp(3.02, -1.25, ease_in_out(u))
            sw_ox, sw_oy = E.lerp(-22, 18, u), E.lerp(16, -18, u)
            fire_p, wind_f = 1.05, 1.4
            dur = 75
        elif f <= 18:
            u = (f - 17) / 1.0
            cx, cy = 208, 138
            twist = E.lerp(0.2, -0.3, u)
            sw_ang = E.lerp(-1.25, 0.88, ease_in_cubic(u))
            sw_ox, sw_oy = 26, E.lerp(-18, 18, u)
            fire_p, wind_f = 1.25, 1.65
            slash_arc = ((54, 4), (74, 14), (78, 28), 0.92, 0.20)
            dur = 55
        elif f in (19, 20):
            # FIRST FLAME HIT-STOP FREEZE!
            cx, cy = 208, 142
            twist = -0.45
            sw_ang = 0.86
            sw_ox, sw_oy = 28, 22
            fire_p, wind_f = 1.4, 1.9
            impact_fire = 1.0 if f == 19 else 0.82
            chromatic = 2 if f == 19 else 1
            shake_x, shake_y = (2, -1) if f == 19 else (-1, 1)
            slash_arc = ((54, 4), (74, 15), (78, 28), 1.0, 0.35)
            dur = 160 if f == 19 else 100
        elif f <= 25:
            u = (f - 21) / 4.0
            cx, cy = 208, E.lerp(142, 138, u)
            twist = E.lerp(-0.45, -0.1, u)
            sw_ang = E.lerp(0.86, 0.50, u)
            sw_ox, sw_oy = 26, 22
            fire_p, wind_f = E.lerp(1.2, 0.78, u), E.lerp(1.6, 1.0, u)
            impact_fire = max(0.0, 0.65 - u * 0.62)
            dur = 85
        else:
            u = (f - 26) / 5.0
            cx, cy = 208, 138
            twist = E.lerp(-0.1, 0.0, u)
            sw_ang = E.lerp(0.50, 0.46, u)
            sw_ox, sw_oy = 26, 22
            fire_p, wind_f = E.lerp(0.78, 0.72, u), E.lerp(1.0, 0.92, u)
            dur = 95

        durs.append(dur)

        canvas = E.AsciiCanvas(COLS, ROWS, bg=(12, 6, 6), aspect=ASP)
        canvas.fill_gradient_v((14, 6, 6), (42, 18, 10), 0, 28)
        canvas.fill_gradient_v((28, 14, 12), (10, 6, 6), 28, ROWS)

        canvas.composite_raster_ascii(
            bg_img, ramp=RAMP_BG, edge_chars=False,
            lum_floor=0.06, glow_thresh=0.58, glow_scale=0.45, bg_mix=0.32,
        )
        canvas.add_glow_radial(52.0, 10.1, 24.0, (255, 148, 36), strength=0.38, tint_bg=0.14)

        hero_img = Image.new("RGBA", (W_PX, H_PX), (0, 0, 0, 0))
        hdr = ImageDraw.Draw(hero_img)

        # Jagged fiery flame plumes instead of solid triangle pyramid!
        if impact_fire > 0.12:
            ix, iy = 304, 222
            for dx_p, w_p, h_p, col in [
                (-28, 18, 86, (204, 58, 16)),
                (0, 24, 128, (255, 148, 30)),
                (26, 16, 76, (204, 58, 16)),
                (-6, 14, 92, (255, 236, 148)),
            ]:
                hh = h_p * impact_fire
                hdr.polygon([
                    (ix + dx_p - w_p, iy),
                    (ix + dx_p - w_p * 0.3, iy - hh * 0.65),
                    (ix + dx_p, iy - hh),
                    (ix + dx_p + w_p * 0.35, iy - hh * 0.55),
                    (ix + dx_p + w_p, iy),
                ], fill=rgba(col, int(215 * impact_fire)))
            spread = 36 + (1.0 - impact_fire) * 124
            hdr.ellipse([ix - spread, iy - 10, ix + spread, iy + 12],
                        outline=rgba((255, 206, 78), int(220 * impact_fire)), width=4)

        hilt_p, tip_p = _draw_gwyn(
            hero_img, cx, cy, t_phase, torso_twist=twist,
            sword_ang=sw_ang, sword_ox=sw_ox, sword_oy=sw_oy,
            fire_power=fire_p, wind_flare=wind_f,
        )

        canvas.composite_raster_ascii(
            hero_img, ramp=RAMP_SOLID, edge_chars=True, edge_thresh=0.46,
            lum_floor=0.05, glow_thresh=0.56, glow_scale=0.64, bg_mix=0.48,
            x_off=shake_x, y_off=shake_y,
        )

        if slash_arc is not None:
            p0, p1, p2, prog, tail = slash_arc
            canvas.draw_bezier_slash(
                p0, p1, p2, color_outer=(255, 102, 24), color_core=(255, 250, 214),
                max_width=2.5, progress=prog, tail=tail, glow=0.88,
            )

        canvas.add_glow_segment(
            hilt_p[0] / 4.0, hilt_p[1] / (4.0 * ASP),
            tip_p[0] / 4.0, tip_p[1] / (4.0 * ASP),
            radius=8.5, color=(255, 142, 30), strength=0.38 * fire_p, tint_bg=0.12,
        )

        if impact_fire > 0.12:
            canvas.add_glow_radial(76.0, 26.5, 22.0, (255, 148, 32), strength=0.76 * impact_fire, tint_bg=0.22)
            rng_f = random.Random(555 + f)
            for _ in range(20):
                sx = int(76 + rng_f.uniform(-28, 22))
                sy = int(26 + rng_f.uniform(-16, 2))
                canvas.set_cell(sx, sy, rng_f.choice(["*", "+", "/", "^"]), (255, 236, 152), glow=0.76)

        # Sweeping embers across the Kiln
        rng_e = random.Random(777)
        for i in range(26):
            bx = rng_e.uniform(0, COLS)
            by = rng_e.uniform(0, 30)
            ex = int((bx - f * rng_e.uniform(0.9, 1.8)) % COLS)
            ey = int((by + f * rng_e.uniform(-0.2, 0.35)) % 30)
            is_ember = i % 2 == 0
            col = (255, 204, 78) if i % 4 == 0 else ((255, 112, 32) if is_ember else (142, 128, 122))
            if canvas.chars[ey, ex] == 32:
                canvas.set_cell(ex, ey, "*" if i % 5 == 0 else ".", col, glow=0.45 if is_ember else 0.06)

        draw_gothic_frame(canvas, accent=(212, 148, 66), dim=(112, 64, 34))
        draw_boss_bar(
            canvas, "GWYN, LORD OF CINDER",
            hp_ratio=0.68, chip_ratio=0.74 if (f in (10, 19, 20)) else None,
            name_rgb=(250, 232, 186), border_rgb=(194, 134, 62),
            pulse=impact_fire * 0.65,
        )

        if f == 10:
            key_canvas = canvas.copy()

        im = E.render_canvas(
            canvas, font_size=FONT_SIZE, scanlines=0.12,
            bloom_strength=0.60, bloom_radius=7.8, chromatic=chromatic,
            vignette=0.28, grain=0.0, frame_seed=f,
            tint_rgb=(255, 178, 78) if impact_fire > 0.6 else None,
            tint_alpha=0.09 if impact_fire > 0.6 else 0.0,
        )
        frames_pil.append(im)
        if f in (2, 10, 19):
            qa_imgs.append(im)

    assert key_canvas is not None
    meta = E.export_piece(
        ROOT, "07_gwyn_lord_of_cinder",
        "Gwyn, Lord of Cinder",
        CATEGORY,
        "Gwyn, Lord of Cinder standing before the charred amber eclipse of the Kiln of the First Flame, dark gold crown and flowing white beard streaming in the ash wind as his flaming Great Lord Greatsword cleaves blazing arcs.",
        frames_pil, key_canvas, durations_ms=durs, colors=160,
        tags=["gwyn", "lord-of-cinder", "kiln", "fire", "boss", "dark-souls"],
    )
    return meta, [("07_gwyn_cinder", qa_imgs)]


# ---------------------------------------------------------------------------
# PIECE 8: GREAT GREY WOLF SIF
# ---------------------------------------------------------------------------
def _darkroot_bg_layer() -> Image.Image:
    """Serene moonlit Darkroot Garden — smooth luminous cyan-white moon (NO eye craters!), crooked stones & marker."""
    img = Image.new("RGBA", (W_PX, H_PX), (0, 0, 0, 0))
    dr = ImageDraw.Draw(img)

    # Smooth serene full moon upper-right (offset clear of Sif's wolf head/ears so both read razor-sharp!)
    mx, my = 304, 62
    dr.ellipse([mx - 62, my - 62, mx + 62, my + 62], fill=rgba((34, 64, 90), 75))
    dr.ellipse([mx - 46, my - 46, mx + 46, my + 46], fill=rgba((110, 164, 194), 150))
    dr.ellipse([mx - 36, my - 36, mx + 36, my + 36], fill=rgba((192, 228, 246), 225))
    dr.ellipse([mx - 30, my - 30, mx + 30, my + 30], fill=rgba((230, 246, 255), 255))
    # Subtle soft horizontal mist cloud wisp across lower moon
    dr.ellipse([mx - 54, my + 10, mx + 22, my + 26], fill=rgba((22, 42, 62), 95))

    # Gnarled misty trees far left & right framing the clearing
    tree_col = (18, 28, 42)
    for tx, sgn in [(16, 1), (400, -1)]:
        dr.polygon([(tx - 14, 230), (tx - 6, 40), (tx + 10, 34), (tx + 16, 230)], fill=rgba(tree_col, 255))
        dr.line([(tx + sgn * 8, 92), (tx + sgn * 62, 56)], fill=rgba(tree_col, 255), width=8)
        dr.line([(tx + sgn * 24, 78), (tx + sgn * 50, 34)], fill=rgba(tree_col, 255), width=4)

    # Artorias's tall weathered grave marker stone & crooked tombstones along horizon
    gx = 76
    dr.polygon([(gx - 18, 224), (gx - 16, 134), (gx - 4, 118), (gx + 12, 122), (gx + 16, 146), (gx + 18, 224)],
               fill=rgba((28, 42, 60), 255))
    dr.line([(gx + 12, 122), (gx + 16, 146), (gx + 18, 224)], fill=rgba((118, 166, 194), 190), width=2)

    for x, y, gw, gh, tilt in [(42, 218, 10, 30, -0.18), (118, 218, 9, 26, 0.14), (344, 218, 12, 34, -0.12), (376, 218, 10, 28, 0.22)]:
        pts = transform_pts([(-gw, 0), (-gw * 0.85, -gh), (0, -gh - 5), (gw * 0.9, -gh + 2), (gw, 0)], x, y, tilt)
        dr.polygon(pts, fill=rgba((24, 36, 52), 255))

    # Rolling Darkroot grassy graveyard mound ending cleanly above boss bar (y=226)
    mound = [(0, 226), (92, 214), (220, 210), (336, 216), (416, 226), (416, H_PX), (0, H_PX)]
    dr.polygon(mound, fill=rgba((18, 28, 42), 255))
    dr.line(mound[:-2], fill=rgba((98, 148, 178), 195), width=2)
    return img


def _draw_sif(
    img: Image.Image,
    cx: float,
    cy: float,
    t_phase: float,
    head_yaw: float = 0.0,
    crouch: float = 0.0,
    sword_ang: float = 3.06,
) -> tuple[tuple[float, float], tuple[float, float]]:
    """
    Backlit majestic Great Grey Wolf Sif gripping Artorias's colossal greatsword cleanly INSIDE frame!
    Deep slate-blue fur core with razor-sharp icy-white moonlight rim so her wolf silhouette pops off the moon!
    """
    dr = ImageDraw.Draw(img)
    fur_dark = (34, 48, 70)
    fur_mid = (78, 104, 134)
    fur_light = (162, 194, 220)
    fur_rim = (242, 250, 255)

    drop = crouch * 14.0
    # 1. Bushy plumed wolf tail
    draw_ribbon(
        dr, cx + 64, cy - 6 + drop * 0.5,
        74, 24 + math.sin(t_phase * 2.4) * 8 - crouch * 14,
        base_w=26, tip_w=8,
        phase=t_phase * 3.0, amp=9, freq=3.0,
        fill=fur_mid, rim=fur_rim, segs=10, alpha=255,
    )

    # 2. Far legs (cool dark shadow depth)
    draw_thick_capsule(dr, cx + 48, cy + 6 + drop, cx + 70, cy + 36 + drop * 0.4, 14, fur_dark, rim=fur_mid)
    draw_thick_capsule(dr, cx + 70, cy + 36 + drop * 0.4, cx + 64, 224, 10, fur_dark, rim=fur_mid)
    draw_thick_capsule(dr, cx - 18, cy + 10 + drop, cx - 8, cy + 44 + drop * 0.4, 13, fur_dark, rim=fur_mid)
    draw_thick_capsule(dr, cx - 8, cy + 44 + drop * 0.4, cx - 16, 224, 10, fur_dark, rim=fur_mid)

    # 3. Lean muscular wolf torso (deep chest, tucked waist)
    torso = [
        (cx - 54, cy - 26 + drop), (cx + 8, cy - 16 + drop * 0.8),
        (cx + 64, cy - 12 + drop * 0.5), (cx + 72, cy + 12 + drop * 0.5),
        (cx + 22, cy + 16 + drop * 0.7), (cx - 26, cy + 32 + drop),
        (cx - 60, cy + 18 + drop),
    ]
    draw_shaded_poly(dr, torso, fur_mid, hi_edges=[(0, 1), (1, 2)], rim=fur_rim, rim_w=3)

    # 4. Near hind leg (classic canine digitigrade hock!)
    h_hip, h_knee, h_hock, h_paw = (cx + 52, cy - 2 + drop * 0.5), (cx + 34, cy + 26 + drop * 0.4), (cx + 60, cy + 48 + drop * 0.2), (cx + 48, 224)
    draw_thick_capsule(dr, h_hip[0], h_hip[1], h_knee[0], h_knee[1], 18, fur_mid, rim=fur_light)
    draw_thick_capsule(dr, h_knee[0], h_knee[1], h_hock[0], h_hock[1], 13, fur_mid, rim=fur_rim)
    draw_thick_capsule(dr, h_hock[0], h_hock[1], h_paw[0], h_paw[1], 10, fur_light, rim=fur_rim)
    dr.ellipse([h_paw[0] - 12, 218, h_paw[0] + 6, 228], fill=rgba(fur_light, 255))

    # 5. Near front leg with feathered elbow fur
    f_sh, f_el, f_paw = (cx - 40, cy - 2 + drop), (cx - 32, cy + 34 + drop * 0.4), (cx - 46, 224)
    draw_thick_capsule(dr, f_sh[0], f_sh[1], f_el[0], f_el[1], 17, fur_mid, rim=fur_rim)
    draw_thick_capsule(dr, f_el[0], f_el[1], f_paw[0], f_paw[1], 12, fur_light, rim=fur_rim)
    dr.polygon([(f_el[0] + 4, f_el[1] - 8), (f_el[0] + 18, f_el[1] + 4), (f_el[0] + 2, f_el[1] + 12)], fill=rgba(fur_light, 255))
    dr.ellipse([f_paw[0] - 13, 218, f_paw[0] + 7, 228], fill=rgba(fur_light, 255))

    # 6. Thick flowing silver-grey neck ruff framing head (darker inner tones so backlit silhouette pops!)
    hx = cx - 58 + head_yaw * 16
    hy = cy - 42 + drop * 1.1
    ruff = [
        (cx - 18, cy - 46 + drop), (cx - 42, cy - 50 + drop),
        (hx - 14, hy - 12), (hx - 16, hy + 20),
        (cx - 56, cy + 40 + drop), (cx - 30, cy + 26 + drop),
        (cx - 20, cy + 40 + drop), (cx - 8, cy + 20 + drop),
        (cx + 2, cy - 4 + drop),
    ]
    draw_shaded_poly(dr, ruff, fur_mid, hi_edges=[(0, 1), (1, 2), (2, 3), (3, 4)], rim=fur_rim, rim_w=3)

    # 7. Crisp backlit WOLF HEAD (tall twin pointed ears, proud brow, elongated muzzle, piercing cyan eye!)
    draw_shaded_poly(dr, [(hx - 6, hy - 16), (hx - 2, hy - 54), (hx + 10, hy - 20)], fur_dark, hi_edges=[(0, 1), (1, 2)], rim=fur_rim, rim_w=2)
    draw_shaded_poly(dr, [(hx + 6, hy - 14), (hx + 16, hy - 56), (hx + 26, hy - 12)], fur_dark, hi_edges=[(0, 1), (1, 2)], rim=fur_rim, rim_w=3)
    muzzle_x = hx - 48 + head_yaw * 10
    head_poly = [
        (hx + 24, hy - 8), (hx + 16, hy - 24),
        (hx - 6, hy - 22), (hx - 20, hy - 8),
        (muzzle_x, hy - 1), (muzzle_x + 4, hy + 9),
        (hx - 14, hy + 12), (hx + 8, hy + 16),
    ]
    draw_shaded_poly(dr, head_poly, fur_dark, hi_edges=[(1, 2), (2, 3), (3, 4), (4, 5)], rim=fur_rim, rim_w=3)
    dr.ellipse([muzzle_x - 2, hy - 4, muzzle_x + 6, hy + 4], fill=rgba((14, 20, 30), 255))
    dr.ellipse([hx - 12, hy - 13, hx - 4, hy - 7], fill=rgba((16, 22, 34), 255))
    dr.ellipse([hx - 10, hy - 12, hx - 6, hy - 9], fill=rgba((210, 248, 255), 255))

    # 8. Colossal Greatsword gripped horizontally in jaws — kept cleanly inside canvas!
    jaw_x, jaw_y = muzzle_x + 10, hy + 6
    hilt_p, tip_p = draw_greatsword(
        dr, jaw_x, jaw_y, sword_ang,
        blade_len=114.0, blade_w=11.0, guard_w=34.0,
        blade_col=(148, 182, 214), edge_col=(246, 252, 255), core_col=(210, 242, 255),
        hilt_col=(72, 92, 122), jagged=False, pommel_col=(196, 232, 252),
    )
    return hilt_p, tip_p


def build_sif() -> tuple[dict, list[tuple[str, list[Image.Image]]]]:
    print("Building 08_great_grey_wolf_sif...")
    bg_img = _darkroot_bg_layer()
    total_frames = 32
    frames_pil: list[Image.Image] = []
    durs: list[int] = []
    key_canvas: E.AsciiCanvas | None = None
    qa_imgs: list[Image.Image] = []

    for f in range(total_frames):
        t_phase = f * 0.36
        chromatic = 0
        shake_x = 0
        arc_data: tuple[tuple[float, float], tuple[float, float], tuple[float, float], float, float] | None = None
        moon_flash = 0.0

        if f <= 6:
            cx, cy = 248, 142 + math.sin(f * 0.8) * 1.8
            yaw, crouch, sw_ang = 0.0, 0.08, 3.06 + math.sin(f * 0.7) * 0.03
            dur = 95
        elif f <= 11:
            u = (f - 7) / 4.0
            cx, cy = E.lerp(248, 260, ease_in_out(u)), 146
            yaw = E.lerp(0.0, 0.65, ease_in_out(u))
            crouch = E.lerp(0.08, 0.72, ease_in_out(u))
            sw_ang = E.lerp(3.06, -0.32, ease_in_out(u))
            dur = 80
        elif f <= 14:
            u = (f - 12) / 2.0
            cx, cy = E.lerp(260, 226, ease_out_cubic(u)), 144
            yaw = E.lerp(0.65, -0.70, ease_out_cubic(u))
            crouch = E.lerp(0.72, 0.28, u)
            sw_ang = E.lerp(-0.32, 3.22, ease_out_cubic(u))
            arc_data = ((86, 15), (46, 25), (12, 13), min(1.0, 0.55 + u * 0.45), max(0.0, u - 0.52))
            if f == 13:
                chromatic = 1
                shake_x = -1
                moon_flash = 0.85
            elif f == 14:
                moon_flash = 0.50
            dur = [65, 150, 95][f - 12]
        elif f <= 19:
            u = (f - 15) / 4.0
            cx, cy = E.lerp(226, 224, u), 142
            yaw = E.lerp(-0.70, -0.30, ease_in_out(u))
            crouch = E.lerp(0.28, 0.16, u)
            sw_ang = E.lerp(3.22, 3.00, ease_in_out(u))
            arc_data = ((82, 15), (46, 24), (14, 13), 1.0, 0.45 + u * 0.50)
            moon_flash = max(0.0, 0.42 - u * 0.40)
            dur = 85
        elif f <= 25:
            u = (f - 20) / 5.0
            cx = E.lerp(224, 248, ease_in_out(u))
            cy = 142 - math.sin(u * math.pi) * 12.0
            yaw = E.lerp(-0.30, 0.0, ease_in_out(u))
            crouch = E.lerp(0.16, 0.08, u)
            sw_ang = E.lerp(3.00, 3.06, u)
            dur = 90
        else:
            cx, cy = 248, 142 + math.sin((f - 26) * 0.7) * 1.5
            yaw, crouch, sw_ang = 0.0, 0.08, 3.06
            dur = 95

        durs.append(dur)

        canvas = E.AsciiCanvas(COLS, ROWS, bg=(6, 12, 22), aspect=ASP)
        canvas.fill_gradient_v((6, 12, 24), (16, 30, 48), 0, 28)
        canvas.fill_gradient_v((14, 26, 40), (8, 12, 20), 28, ROWS)
        canvas.add_stars(f, count=22, color=(196, 232, 248), max_y=13, seed=808)

        canvas.composite_raster_ascii(
            bg_img, ramp=RAMP_BG, edge_chars=False,
            lum_floor=0.06, glow_thresh=0.66, glow_scale=0.35, bg_mix=0.34,
        )
        canvas.add_glow_radial(63.0, 10.1, 22.0, (192, 234, 250), strength=0.34 + moon_flash * 0.22, tint_bg=0.14)

        hero_img = Image.new("RGBA", (W_PX, H_PX), (0, 0, 0, 0))
        hilt_p, tip_p = _draw_sif(hero_img, cx, cy, t_phase, head_yaw=yaw, crouch=crouch, sword_ang=sw_ang)

        canvas.composite_raster_ascii(
            hero_img, ramp=RAMP_SOLID, edge_chars=True, edge_thresh=0.48,
            lum_floor=0.05, glow_thresh=0.58, glow_scale=0.58, bg_mix=0.50,
            x_off=shake_x,
        )

        if arc_data is not None:
            p0, p1, p2, prog, tail = arc_data
            if prog > tail + 0.02:
                canvas.draw_bezier_slash(
                    p0, p1, p2, color_outer=(126, 212, 246), color_core=(252, 254, 255),
                    max_width=2.4, progress=prog, tail=tail, glow=0.86,
                )

        canvas.add_glow_segment(
            hilt_p[0] / 4.0, hilt_p[1] / (4.0 * ASP),
            tip_p[0] / 4.0, tip_p[1] / (4.0 * ASP),
            radius=7.5, color=(188, 236, 255), strength=0.30 + moon_flash * 0.36, tint_bg=0.08,
        )

        # Gentle drifting pale silver-cyan Darkroot leaves
        rng_lf = random.Random(999)
        for i in range(20):
            bx = rng_lf.uniform(0, COLS)
            by = rng_lf.uniform(2, 29)
            lx = int((bx - f * rng_lf.uniform(0.5, 1.1)) % COLS)
            ly = int((by + math.sin(f * 0.35 + i) * 1.1 + f * rng_lf.uniform(0.1, 0.35)) % 29)
            if canvas.chars[ly, lx] == 32:
                canvas.set_cell(lx, ly, "~" if i % 3 == 0 else ".", (224, 244, 255), glow=0.26)

        draw_gothic_frame(canvas, accent=(178, 204, 218), dim=(82, 112, 134))
        draw_boss_bar(
            canvas, "GREAT GREY WOLF SIF",
            hp_ratio=0.62, chip_ratio=0.68 if f in (13, 14) else None,
            name_rgb=(242, 238, 212), border_rgb=(156, 168, 166),
            pulse=moon_flash * 0.50,
        )

        if f == 13:
            key_canvas = canvas.copy()

        im = E.render_canvas(
            canvas, font_size=FONT_SIZE, scanlines=0.12,
            bloom_strength=0.58, bloom_radius=7.8, chromatic=chromatic,
            vignette=0.28, grain=0.0, frame_seed=f,
            tint_rgb=(206, 242, 255) if moon_flash > 0.7 else None,
            tint_alpha=0.07 if moon_flash > 0.7 else 0.0,
        )
        frames_pil.append(im)
        if f in (2, 13, 21):
            qa_imgs.append(im)

    assert key_canvas is not None
    meta = E.export_piece(
        ROOT, "08_great_grey_wolf_sif",
        "Great Grey Wolf Sif",
        CATEGORY,
        "Great Grey Wolf Sif standing vigil before the huge cyan-white moon of Darkroot Garden, gripping Artorias's colossal greatsword horizontally in her jaws and sweeping gleaming moonlight arcs through drifting pale leaves.",
        frames_pil, key_canvas, durations_ms=durs, colors=160,
        tags=["sif", "great-grey-wolf", "darkroot", "moonlight", "boss", "dark-souls"],
    )
    return meta, [("08_wolf_sif", qa_imgs)]


def main() -> None:
    metas = []
    qa_all: list[tuple[str, list[Image.Image]]] = []
    for builder in (build_artorias, build_ornstein_smough, build_gwyn, build_sif):
        meta, qa = builder()
        metas.append(meta)
        qa_all.extend(qa)
        print(
            f"  -> {meta['id']}: {meta['frames']}f, {meta['duration_total_ms']}ms, "
            f"{meta['width']}x{meta['height']}, {meta['size_kb']} KB"
        )
    qa_path = os.path.join(ROOT, "_qa", "ds_pack_02.png")
    make_contact_sheet(qa_all, qa_path)
    print(f"QA contact sheet saved: {qa_path}")


if __name__ == "__main__":
    main()
