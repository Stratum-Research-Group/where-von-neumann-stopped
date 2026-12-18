#!/usr/bin/env python3
"""
Generate:
  1. The 7 core project logos (assets/logos/wvns_logo_01..07) + promote Concept 03
     (Von Neumann's 29-State Confluent & Missing CU) as the main repository logo:
     assets/logo.png, assets/logo.jpg, assets/where_von_neumann_stopped_logo.{png,jpg}.
  2. 38 distinct chapter logos (assets/chapters/ch01..ch38.{png,jpg}), one tailored
     specifically to the subject matter of each of the 38 chapters of
     where-von-neumann-stopped.md, with the chapter title as the headline and
     "Where Von Neumann Stopped / Stratum Research Group" (or matching Dioptra
     layout: Emblem | Chapter Title + Stratum Research Group) in exact 1376x768
     Dioptra studio line-art style.
"""

import math
import os
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

# Exact reference dimensions from /home/akarta/Projects/dioptra/assets/dioptra_logo.jpg
WIDTH = 1376
HEIGHT = 768
SCALE = 3  # 3x supersampling (4128x2304) for fast, razor-sharp anti-aliased rendering across 43 logos
W_S = WIDTH * SCALE
H_S = HEIGHT * SCALE

PAPER_RGBA = (232, 232, 230, 255)
INK = (0, 0, 0, 255)

# Layout anchors (1x coordinates matched to dioptra_logo.jpg)
DIVIDER_X = 632
DIVIDER_TOP = 185
DIVIDER_BOT = 582
DIVIDER_WIDTH = 9

TEXT_X = 688
SUB_X = 690

MAIN_TITLE_LINES = [
    "Where Von Neumann",
    "Stopped, A Visit",
    "Flips the Cell",
]
TITLE_SIZE = 60
TITLE_LEAD = 63
TITLE_Y0 = 171

SUB_LINES = [
    "Stratum",
    "Research",
    "Group",
]
SUB_SIZE = 54
SUB_LEAD = 58
SUB_Y0 = 402

EMBLEM_CX = 384
EMBLEM_CY = 384

ADWAITA_FONT = "/usr/share/fonts/Adwaita/AdwaitaSans-Regular.ttf"
FALLBACK_BOLD = "/usr/share/fonts/gsfonts/NimbusSans-Bold.otf"
FALLBACK_REG = "/usr/share/fonts/gsfonts/NimbusSans-Regular.otf"


def load_font(size_px: float, weight: int, scale: int):
    if os.path.exists(ADWAITA_FONT):
        f = ImageFont.truetype(ADWAITA_FONT, int(round(size_px * scale)))
        f.set_variation_by_axes([32, weight])
        return f
    path = FALLBACK_BOLD if weight >= 650 else FALLBACK_REG
    return ImageFont.truetype(path, int(round(size_px * scale)))


def create_studio_background(w: int, h: int, seed: int = 104) -> Image.Image:
    rng = np.random.default_rng(seed)
    y_grad = np.linspace(232.3, 230.8, h)[:, None]
    x_grad = np.linspace(231.9, 231.0, w)[None, :]
    base_luma = (y_grad + x_grad) / 2.0

    bg = np.zeros((h, w, 3), dtype=np.float32)
    bg[:, :, 0] = base_luma
    bg[:, :, 1] = base_luma
    bg[:, :, 2] = base_luma - 1.0

    noise = rng.normal(0.0, 1.15, size=(h, w, 3))
    bg = np.clip(bg + noise, 0, 255).astype(np.uint8)
    return Image.fromarray(bg)


def render_project_typography(draw: ImageDraw.ImageDraw, scale: int = SCALE) -> None:
    """Render standard main project right-side stack (Project Name + Stratum Research Group)."""
    div_x = DIVIDER_X * scale
    div_w = DIVIDER_WIDTH * scale
    draw.rectangle([div_x - div_w // 2, DIVIDER_TOP * scale, div_x + div_w // 2, DIVIDER_BOT * scale], fill=INK)

    font_title = load_font(TITLE_SIZE, 750, scale)
    font_sub = load_font(SUB_SIZE, 470, scale)

    for i, line in enumerate(MAIN_TITLE_LINES):
        ty = (TITLE_Y0 + i * TITLE_LEAD) * scale
        draw.text((int(TEXT_X * scale), int(ty)), line, font=font_title, fill=INK)

    for j, line in enumerate(SUB_LINES):
        sy = (SUB_Y0 + j * SUB_LEAD) * scale
        draw.text((int(SUB_X * scale), int(sy)), line, font=font_sub, fill=INK)


# ---------------------------------------------------------------------------
# PRECISION VECTOR PRIMITIVES
# ---------------------------------------------------------------------------

def draw_line(draw: ImageDraw.ImageDraw, p0, p1, width: float, color=INK) -> None:
    w = max(1, int(round(width)))
    draw.line([p0, p1], fill=color, width=w)
    r = w / 2.0
    for px, py in (p0, p1):
        draw.ellipse([px - r, py - r, px + r, py + r], fill=color)


def draw_polyline(draw: ImageDraw.ImageDraw, pts, width: float, color=INK, closed: bool = False) -> None:
    n = len(pts)
    limit = n if closed else n - 1
    for i in range(limit):
        draw_line(draw, pts[i], pts[(i + 1) % n], width, color=color)


def draw_dashed_line(draw: ImageDraw.ImageDraw, p0, p1, width: float, dash: float, gap: float, color=INK) -> None:
    dx = p1[0] - p0[0]
    dy = p1[1] - p0[1]
    dist = math.hypot(dx, dy)
    if dist < 1e-6:
        return
    ux, uy = dx / dist, dy / dist
    pos = 0.0
    while pos < dist:
        end = min(pos + dash, dist)
        q0 = (p0[0] + ux * pos, p0[1] + uy * pos)
        q1 = (p0[0] + ux * end, p0[1] + uy * end)
        draw_line(draw, q0, q1, width, color=color)
        pos += dash + gap


def draw_arrow_head(draw: ImageDraw.ImageDraw, tip, angle_rad: float, size: float, width: float = 0, filled: bool = True, color=INK) -> None:
    back_x = tip[0] - size * math.cos(angle_rad)
    back_y = tip[1] - size * math.sin(angle_rad)
    wing = size * 0.54
    perp_x = -math.sin(angle_rad)
    perp_y = math.cos(angle_rad)
    p_left = (back_x + wing * perp_x, back_y + wing * perp_y)
    p_right = (back_x - wing * perp_x, back_y - wing * perp_y)
    if filled:
        draw.polygon([tip, p_left, p_right], fill=color)
    else:
        draw_line(draw, p_left, tip, width, color=color)
        draw_line(draw, p_right, tip, width, color=color)


def draw_arrow(draw: ImageDraw.ImageDraw, p0, p1, width: float, head_size: float, color=INK) -> None:
    ang = math.atan2(p1[1] - p0[1], p1[0] - p0[0])
    shaft_end = (p1[0] - head_size * 0.55 * math.cos(ang), p1[1] - head_size * 0.55 * math.sin(ang))
    draw_line(draw, p0, shaft_end, width, color=color)
    draw_arrow_head(draw, p1, ang, head_size, filled=True, color=color)


def draw_node(draw: ImageDraw.ImageDraw, center, radius: float, filled: bool = True, stroke_w: float = 0) -> None:
    cx, cy = center
    box = [cx - radius, cy - radius, cx + radius, cy + radius]
    if filled:
        draw.ellipse(box, fill=INK)
    else:
        draw.ellipse(box, fill=PAPER_RGBA)
        w = max(1, int(round(stroke_w)))
        draw.ellipse(box, outline=INK, width=w)


def draw_rounded_box(draw: ImageDraw.ImageDraw, box, radius: float, stroke_w: float, fill=None, outline=INK) -> None:
    draw.rounded_rectangle(
        box,
        radius=int(round(radius)),
        fill=fill,
        outline=outline,
        width=max(1, int(round(stroke_w))),
    )


def draw_cross_mark(draw: ImageDraw.ImageDraw, center, arm: float, width: float, color=INK) -> None:
    cx, cy = center
    draw_line(draw, (cx - arm, cy - arm), (cx + arm, cy + arm), width, color=color)
    draw_line(draw, (cx - arm, cy + arm), (cx + arm, cy - arm), width, color=color)


# ---------------------------------------------------------------------------
# THE 7 MAIN PROJECT LOGOS
# ---------------------------------------------------------------------------

def draw_concept_01_destructive_flip(overlay: Image.Image, cx: float, cy: float, s: int) -> None:
    draw = ImageDraw.Draw(overlay)
    cell = 92 * s
    half = 1.5 * cell
    x0, y0 = cx - half, cy - half
    x1, y1 = cx + half, cy + half

    draw_rounded_box(draw, [x0, y0, x1, y1], radius=10 * s, stroke_w=7.5 * s, fill=None)
    for k in (1, 2):
        gx = x0 + k * cell
        gy = y0 + k * cell
        draw_line(draw, (gx, y0), (gx, y1), 4.5 * s)
        draw_line(draw, (x0, gy), (x1, gy), 4.5 * s)

    tick = 14 * s
    for tx in (x0 + cell, x0 + 2 * cell):
        draw_line(draw, (tx, y0 - tick), (tx, y0), 4.5 * s)
        draw_line(draw, (tx, y1), (tx, y1 + tick), 4.5 * s)
    for ty in (y0 + cell, y0 + 2 * cell):
        draw_line(draw, (x0 - tick, ty), (x0, ty), 4.5 * s)
        draw_line(draw, (x1, ty), (x1 + tick, ty), 4.5 * s)

    c_x0, c_y0 = cx - cell / 2, cy - cell / 2
    c_x1, c_y1 = cx + cell / 2, cy + cell / 2
    inset = 3 * s
    draw.polygon(
        [(c_x0 + inset, c_y1 - inset), (c_x1 - inset, c_y1 - inset), (c_x1 - inset, c_y0 + inset)],
        fill=INK,
    )
    draw_line(draw, (c_x0 + 2 * s, c_y1 - 2 * s), (c_x1 - 2 * s, c_y0 + 2 * s), 6.5 * s)
    draw_node(draw, (cx + cell, cy), 14 * s, filled=False, stroke_w=5.5 * s)

    w_start = (x0 - 38 * s, cy)
    n_end = (cx, y0 - 40 * s)
    draw_line(draw, w_start, (cx, cy), 15 * s, color=PAPER_RGBA)
    draw_line(draw, (cx, cy), (cx, n_end[1] + 18 * s), 15 * s, color=PAPER_RGBA)

    draw_line(draw, w_start, (cx, cy), 8.5 * s, color=INK)
    draw_line(draw, (cx, cy), (cx, n_end[1] + 12 * s), 8.5 * s, color=INK)
    draw_arrow_head(draw, n_end, -math.pi / 2, 26 * s, filled=True)

    draw_node(draw, w_start, 9.5 * s, filled=True)
    draw_node(draw, (cx, cy), 17 * s, filled=False, stroke_w=7 * s)
    draw_node(draw, (cx, cy), 6.5 * s, filled=True)


def draw_concept_02_highway_corridor(overlay: Image.Image, cx: float, cy: float, s: int) -> None:
    draw = ImageDraw.Draw(overlay)
    inv_rt2 = 1.0 / math.sqrt(2.0)
    ux, uy = inv_rt2, -inv_rt2
    nx, ny = inv_rt2, inv_rt2

    def pt(u_coord: float, n_coord: float):
        return (cx + (u_coord * ux + n_coord * nx) * s, cy + (u_coord * uy + n_coord * ny) * s)

    half_len = 138.0
    half_w = 68.0
    draw_line(draw, pt(-half_len, -half_w), pt(half_len, -half_w), 7 * s)
    draw_line(draw, pt(-half_len, half_w), pt(half_len, half_w), 7 * s)
    draw_dashed_line(draw, pt(-half_len - 10, 0), pt(half_len - 12, 0), 3.8 * s, 11 * s, 9 * s)

    sq = 24.0 * s
    for u_c, n_c, is_filled in [
        (-86, -24, True), (-54, 24, False), (-22, -24, True),
        (10, 24, False), (42, -24, True), (74, 24, False),
    ]:
        px, py = pt(u_c, n_c)
        box = [px - sq / 2, py - sq / 2, px + sq / 2, py + sq / 2]
        if is_filled:
            draw.rectangle(box, fill=INK)
        else:
            draw.rectangle(box, fill=PAPER_RGBA, outline=INK, width=int(4.5 * s))

    stair = [pt(-118, 18)]
    curr_x, curr_y = stair[0]
    step_px = 45.0 * s
    for _ in range(4):
        curr_y -= step_px
        stair.append((curr_x, curr_y))
        curr_x += step_px
        stair.append((curr_x, curr_y))

    draw_polyline(draw, stair, 8 * s)
    tip = (curr_x + 20 * s, curr_y)
    draw_line(draw, stair[-1], (tip[0] - 10 * s, tip[1]), 8 * s)
    draw_arrow_head(draw, tip, 0.0, 24 * s, filled=True)
    draw_node(draw, stair[0], 9 * s, filled=True)

    cal_u = -half_len - 22
    c_top = pt(cal_u, -half_w)
    c_bot = pt(cal_u, half_w)
    draw_line(draw, c_top, c_bot, 5 * s)
    for base_pt in (c_top, c_bot):
        draw_line(
            draw,
            (base_pt[0] - 10 * ux * s, base_pt[1] - 10 * uy * s),
            (base_pt[0] + 10 * ux * s, base_pt[1] + 10 * uy * s),
            5.5 * s,
        )


def draw_concept_03_von_neumann_confluent(overlay: Image.Image, cx: float, cy: float, s: int) -> None:
    draw = ImageDraw.Draw(overlay)
    cell = 84 * s
    ccx = cx - 16 * s
    ccy = cy + 16 * s
    half = cell / 2

    cu_box = [ccx - half, cy - 150 * s, ccx + half + 108 * s, cy - 86 * s]
    corners = [(cu_box[0], cu_box[1]), (cu_box[2], cu_box[1]), (cu_box[2], cu_box[3]), (cu_box[0], cu_box[3])]
    for i in range(4):
        draw_dashed_line(draw, corners[i], corners[(i + 1) % 4], 5 * s, 13 * s, 9 * s)
    feed_x = ccx
    draw_line(draw, (feed_x, cu_box[3]), (feed_x, ccy - half - 18 * s), 7 * s)
    draw_arrow_head(draw, (feed_x, ccy - half - 4 * s), math.pi / 2, 21 * s, filled=True)

    left_start = (cx - 164 * s, ccy)
    draw_line(draw, left_start, (ccx - half - 18 * s, ccy), 7.5 * s)
    draw_arrow_head(draw, (ccx - half - 4 * s, ccy), 0.0, 22 * s, filled=True)
    draw_node(draw, left_start, 9 * s, filled=True)

    draw_rounded_box(draw, [ccx - half, ccy - half, ccx + half, ccy + half], radius=8 * s, stroke_w=8 * s, fill=PAPER_RGBA)
    in_h = half - 16 * s
    draw.rectangle([ccx - in_h, ccy - in_h, ccx + in_h, ccy + in_h], outline=INK, width=int(5 * s))
    draw_node(draw, (ccx, ccy), 10 * s, filled=True)

    out_start_x = ccx + half
    target_cx = ccx + half + 108 * s
    target_half = 34 * s
    out_end_x = target_cx - target_half - 6 * s

    draw_line(draw, (out_start_x, ccy), (out_end_x - 16 * s, ccy), 8 * s)
    draw_arrow_head(draw, (out_end_x, ccy), 0.0, 22 * s, filled=True)
    draw_arrow_head(draw, (out_end_x - 17 * s, ccy), 0.0, 22 * s, filled=True)

    t_box = [target_cx - target_half, ccy - target_half, target_cx + target_half, ccy + target_half]
    draw_rounded_box(draw, t_box, radius=6 * s, stroke_w=7 * s, fill=PAPER_RGBA)
    arm = 13 * s
    draw_line(draw, (target_cx - arm, ccy), (target_cx + arm, ccy), 5.5 * s)
    draw_line(draw, (target_cx, ccy - arm), (target_cx, ccy + arm), 5.5 * s)

    base_y = ccy + half + 38 * s
    draw_line(draw, (cx - 148 * s, base_y), (target_cx + target_half, base_y), 5 * s)
    for bx in np.linspace(cx - 130 * s, target_cx + 16 * s, 5):
        draw_line(draw, (bx, base_y), (bx, base_y + 12 * s), 4.5 * s)


def draw_concept_04_parity_gate_chain(overlay: Image.Image, cx: float, cy: float, s: int) -> None:
    draw = ImageDraw.Draw(overlay)
    gx0 = cx - 72 * s
    gx1 = cx + 108 * s

    and_y0, and_y1 = cy - 148 * s, cy - 64 * s
    draw_rounded_box(draw, [gx0, and_y0, gx1, and_y1], radius=8 * s, stroke_w=7.5 * s, fill=PAPER_RGBA)
    for ix in (gx0 + 48 * s, gx0 + 132 * s):
        draw_line(draw, (ix, and_y0 - 24 * s), (ix, and_y0), 6.5 * s)
        draw_node(draw, (ix, and_y0 - 24 * s), 7.5 * s, filled=True)

    reg_w = 34 * s
    reg_h = 30 * s
    reg_cx = (gx0 + gx1) / 2
    r_left = [reg_cx - reg_w, cy - reg_h / 2, reg_cx, cy + reg_h / 2]
    r_right = [reg_cx, cy - reg_h / 2, reg_cx + reg_w, cy + reg_h / 2]
    draw.rectangle(r_left, fill=INK, outline=INK, width=int(5.5 * s))
    draw.rectangle(r_right, fill=PAPER_RGBA, outline=INK, width=int(5.5 * s))
    draw_dashed_line(draw, (reg_cx, and_y1), (reg_cx, cy - reg_h / 2), 4.5 * s, 9 * s, 7 * s)

    not_y0, not_y1 = cy + 54 * s, cy + 132 * s
    draw_rounded_box(draw, [gx0, not_y0, gx1, not_y1], radius=8 * s, stroke_w=7.5 * s, fill=PAPER_RGBA)
    draw_dashed_line(draw, (reg_cx, cy + reg_h / 2), (reg_cx, not_y0), 4.5 * s, 9 * s, 7 * s)

    arch_r = 20 * s
    acx, acy = reg_cx, (and_y0 + and_y1) / 2
    draw_line(draw, (acx - 18 * s, acy - arch_r), (acx - 18 * s, acy + arch_r), 5.5 * s)
    draw_line(draw, (acx - 18 * s, acy - arch_r), (acx, acy - arch_r), 5.5 * s)
    draw_line(draw, (acx - 18 * s, acy + arch_r), (acx, acy + arch_r), 5.5 * s)
    draw.arc([acx - arch_r, acy - arch_r, acx + arch_r, acy + arch_r], start=-90, end=90, fill=INK, width=int(5.5 * s))

    ncx, ncy = reg_cx - 4 * s, (not_y0 + not_y1) / 2
    tri = [(ncx - 18 * s, ncy - 18 * s), (ncx - 18 * s, ncy + 18 * s), (ncx + 14 * s, ncy)]
    draw_polyline(draw, tri, 5.5 * s, closed=True)
    draw_node(draw, (ncx + 24 * s, ncy), 6.5 * s, filled=False, stroke_w=5 * s)

    entry_y = (and_y0 + and_y1) / 2
    not_entry_y = (not_y0 + not_y1) / 2
    draw_line(draw, (gx0 - 44 * s, entry_y), (gx0, entry_y), 7.5 * s)
    draw_node(draw, (gx0 - 44 * s, entry_y), 8.5 * s, filled=True)

    wrap_x_right = gx1 + 26 * s
    wrap_y_bot = not_y1 + 28 * s
    wrap_x_left = gx0 - 44 * s
    wrap_pts = [
        (gx1, entry_y), (wrap_x_right, entry_y), (wrap_x_right, wrap_y_bot),
        (wrap_x_left, wrap_y_bot), (wrap_x_left, not_entry_y), (gx0 - 12 * s, not_entry_y),
    ]
    draw_polyline(draw, wrap_pts, 7.5 * s)
    draw_arrow_head(draw, (gx0, not_entry_y), 0.0, 20 * s, filled=True)

    out_tip = (wrap_x_right + 42 * s, not_entry_y)
    draw_line(draw, (wrap_x_right - 12 * s, not_entry_y), (wrap_x_right + 12 * s, not_entry_y), 16 * s, color=PAPER_RGBA)
    draw_line(draw, (gx1, not_entry_y), (out_tip[0] - 12 * s, not_entry_y), 7.5 * s)
    draw_arrow_head(draw, out_tip, 0.0, 22 * s, filled=True)


def draw_concept_05_exponential_tree(overlay: Image.Image, cx: float, cy: float, s: int) -> None:
    draw = ImageDraw.Draw(overlay)
    y_in = cy + 154 * s
    y_lvl0 = cy + 92 * s
    y_lvl1 = cy + 12 * s
    y_lvl2 = cy - 68 * s
    y_leaf = cy - 138 * s

    draw_line(draw, (cx, y_in), (cx, y_lvl0), 8.5 * s)
    draw_node(draw, (cx, y_in), 10 * s, filled=True)

    dx1 = 78 * s
    draw_line(draw, (cx - dx1, y_lvl0), (cx + dx1, y_lvl0), 8 * s)
    for sx in (-1, 1):
        x1 = cx + sx * dx1
        draw_line(draw, (x1, y_lvl0), (x1, y_lvl1), 7.5 * s)
        dx2 = 39 * s
        draw_line(draw, (x1 - dx2, y_lvl1), (x1 + dx2, y_lvl1), 7 * s)
        for sx2 in (-1, 1):
            x2 = x1 + sx2 * dx2
            draw_line(draw, (x2, y_lvl1), (x2, y_lvl2), 6.5 * s)
            dx3 = 19.5 * s
            draw_line(draw, (x2 - dx3, y_lvl2), (x2 + dx3, y_lvl2), 6 * s)
            for sx3 in (-1, 1):
                x3 = x2 + sx3 * dx3
                draw_line(draw, (x3, y_lvl2), (x3, y_leaf + 10 * s), 5.5 * s)
                draw_arrow_head(draw, (x3, y_leaf - 4 * s), -math.pi / 2, 16 * s, filled=True)

    sq = 11 * s
    draw_node(draw, (cx, y_lvl0), 14 * s, filled=False, stroke_w=6.5 * s)
    draw_node(draw, (cx, y_lvl0), 5.5 * s, filled=True)
    for idx, sx in enumerate((-1, 1)):
        x1 = cx + sx * dx1
        box = [x1 - sq, y_lvl1 - sq, x1 + sq, y_lvl1 + sq]
        if idx == 0:
            draw.rectangle(box, fill=PAPER_RGBA, outline=INK, width=int(5.5 * s))
        else:
            draw.rectangle(box, fill=INK)

    sq2 = 8.5 * s
    for sx in (-1, 1):
        for idx2, sx2 in enumerate((-1, 1)):
            x2 = cx + sx * dx1 + sx2 * (39 * s)
            box = [x2 - sq2, y_lvl2 - sq2, x2 + sq2, y_lvl2 + sq2]
            if idx2 == 0:
                draw.rectangle(box, fill=PAPER_RGBA, outline=INK, width=int(4.8 * s))
            else:
                draw.rectangle(box, fill=INK)


def draw_concept_06_3d_layer_bridge(overlay: Image.Image, cx: float, cy: float, s: int) -> None:
    draw = ImageDraw.Draw(overlay)

    def iso(ix: float, iy: float, iz: float):
        px = cx + (ix - iy) * 0.866 * s
        py = cy + ((ix + iy) * 0.46 - iz) * s
        return (px, py)

    R = 108.0
    z_low = -64.0
    z_high = 58.0

    low_corners = [iso(-R, -R, z_low), iso(R, -R, z_low), iso(R, R, z_low), iso(-R, R, z_low)]
    draw_polyline(draw, low_corners, 6 * s, closed=True)
    draw_line(draw, iso(-R, 0, z_low), iso(R, 0, z_low), 3.2 * s)
    draw_line(draw, iso(0, -R, z_low), iso(0, R, z_low), 3.2 * s)
    draw_dashed_line(draw, iso(0, -R - 26, z_low), iso(0, R + 26, z_low), 6.5 * s, 12 * s, 9 * s)
    for wy in (-48, 0, 48):
        draw_node(draw, iso(0, wy, z_low), 7.5 * s, filled=False, stroke_w=4.5 * s)

    high_corners = [iso(-R, -R, z_high), iso(R, -R, z_high), iso(R, R, z_high), iso(-R, R, z_high)]
    for i in range(4):
        draw_line(draw, high_corners[i], high_corners[(i + 1) % 4], 13 * s, color=PAPER_RGBA)
    draw_polyline(draw, high_corners, 6.5 * s, closed=True)

    for lc, hc in zip(low_corners, high_corners):
        draw_dashed_line(draw, lc, hc, 3.5 * s, 8 * s, 8 * s)

    p_in = iso(-R - 28, 0, z_low)
    p_climb_b = iso(-56, 0, z_low)
    p_climb_t = iso(-56, 0, z_high)
    p_desc_t = iso(56, 0, z_high)
    p_desc_b = iso(56, 0, z_low)
    p_out = iso(R + 34, 0, z_low)

    bridge = [p_in, p_climb_b, p_climb_t, p_desc_t, p_desc_b]
    for i in range(len(bridge) - 1):
        draw_line(draw, bridge[i], bridge[i + 1], 14 * s, color=PAPER_RGBA)
    draw_polyline(draw, bridge, 8.5 * s)

    ang_out = math.atan2(p_out[1] - p_desc_b[1], p_out[0] - p_desc_b[0])
    p_out_shaft = (p_out[0] - 14 * s * math.cos(ang_out), p_out[1] - 14 * s * math.sin(ang_out))
    draw_line(draw, p_desc_b, p_out_shaft, 8.5 * s)
    draw_arrow_head(draw, p_out, ang_out, 23 * s, filled=True)

    draw_node(draw, p_in, 9 * s, filled=True)
    draw_node(draw, p_climb_b, 10 * s, filled=False, stroke_w=5.5 * s)
    draw_node(draw, p_climb_t, 11 * s, filled=True)
    draw_node(draw, p_desc_t, 11 * s, filled=True)
    draw_node(draw, p_desc_b, 10 * s, filled=False, stroke_w=5.5 * s)


def draw_concept_07_dimensional_horizon(overlay: Image.Image, cx: float, cy: float, s: int) -> None:
    draw = ImageDraw.Draw(overlay)
    r_outer = 148 * s
    r_inner = 104 * s
    draw.ellipse([cx - r_outer, cy - r_outer, cx + r_outer, cy + r_outer], outline=INK, width=int(7.5 * s))

    verts = []
    for k in range(8):
        ang = -math.pi / 2 + k * (math.pi / 4)
        verts.append((cx + r_outer * math.cos(ang), cy + r_outer * math.sin(ang)))

    chords = [(0, 3), (3, 6), (6, 1), (1, 4), (4, 7), (7, 2), (2, 5), (5, 0)]
    for i, j in chords:
        draw_line(draw, verts[i], verts[j], 3.8 * s)

    curve_pts = []
    n_pts = 36
    x_start = cx - 84 * s
    x_end = cx + 84 * s
    v_max = 1.1369 - 0.15266 * math.log(3.0)
    v_min = 1.1369 - 0.15266 * math.log(76.0)
    for idx in range(n_pts + 1):
        t = idx / n_pts
        d_val = 3.0 + t * 73.0
        val = (1.1369 - 0.15266 * math.log(d_val) - v_min) / (v_max - v_min)
        px = x_start + t * (x_end - x_start)
        py = (cy + 20 * s) - val * (84 * s)
        curve_pts.append((px, py))

    draw_dashed_line(draw, (cx - r_inner - 8 * s, cy + 20 * s), (cx + r_inner + 8 * s, cy + 20 * s), 4.8 * s, 11 * s, 8 * s)
    draw_polyline(draw, curve_pts, 15 * s, color=PAPER_RGBA)
    draw_polyline(draw, curve_pts, 8 * s, color=INK)

    for frac in (0.0, 0.15, 0.48, 1.0):
        idx = int(round(frac * n_pts))
        draw_node(draw, curve_pts[idx], 8.5 * s, filled=True)

    for k, (vx, vy) in enumerate(verts):
        if k % 2 == 0:
            draw_node(draw, (vx, vy), 12 * s, filled=True)
        else:
            draw_node(draw, (vx, vy), 12 * s, filled=False, stroke_w=6 * s)


MAIN_CONCEPTS = [
    ("wvns_logo_01_destructive_cell_flip", "The Destructive Cell Flip", draw_concept_01_destructive_flip),
    ("wvns_logo_02_self_restoring_highway", "The Self-Restoring Highway", draw_concept_02_highway_corridor),
    ("wvns_logo_03_von_neumann_confluent", "Von Neumann's 29-State Confluent & Missing CU", draw_concept_03_von_neumann_confluent),
    ("wvns_logo_04_parity_gate_chain", "The Read-Once NAND Gate Chain", draw_concept_04_parity_gate_chain),
    ("wvns_logo_05_writeback_lookup_tree", "The 2^N Write-Back Lookup Tree", draw_concept_05_exponential_tree),
    ("wvns_logo_06_3d_phase_clock_bridge", "The 3D Phase-Clock Bridge", draw_concept_06_3d_layer_bridge),
    ("wvns_logo_07_dimensional_settling_horizon", "The Dimensional Settling Horizon", draw_concept_07_dimensional_horizon),
]


# ---------------------------------------------------------------------------
# 36 DISTINCT CHAPTER EMBLEMS & CHAPTER TYPOGRAPHY
# ---------------------------------------------------------------------------

def wrap_chapter_title(title_text: str, font, max_w_px: float):
    words = title_text.split()
    lines = []
    curr = []
    for w in words:
        trial = " ".join(curr + [w])
        bbox = font.getbbox(trial)
        if (bbox[2] - bbox[0]) <= max_w_px or not curr:
            curr.append(w)
        else:
            lines.append(" ".join(curr))
            curr = [w]
    if curr:
        lines.append(" ".join(curr))
    return lines


def render_chapter_typography(draw: ImageDraw.ImageDraw, ch_num: int, ch_title: str, scale: int = SCALE) -> None:
    """
    Exact Dioptra right-side layout adapted per chapter:
      - Vertical divider at x=632, y=185..582
      - Small uppercase chapter tag: CHAPTER 01
      - Bold geometric chapter title (1 to 3 lines, auto-sized to fit cleanly <= x=1325)
      - Below:
          Stratum
          Research
          Group
    """
    div_x = DIVIDER_X * scale
    div_w = DIVIDER_WIDTH * scale
    draw.rectangle([div_x - div_w // 2, DIVIDER_TOP * scale, div_x + div_w // 2, DIVIDER_BOT * scale], fill=INK)

    # Kicker tag aligned to top of divider
    font_kicker = load_font(23, 680, scale)
    kicker = f"CHAPTER {ch_num:02d}"
    draw.text((int(TEXT_X * scale), int(182 * scale)), kicker, font=font_kicker, fill=INK)

    # Auto-fit chapter title in 1-3 lines within max width 635px (x=688..1323)
    max_w = 635 * scale
    chosen_font = None
    chosen_lines = None
    chosen_sz = 54
    for sz in (60, 56, 52, 48, 44):
        f_try = load_font(sz, 750, scale)
        lines = wrap_chapter_title(ch_title, f_try, max_w)
        if len(lines) <= 2 and sz >= 52:
            chosen_font, chosen_lines, chosen_sz = f_try, lines, sz
            break
        if len(lines) <= 3 and sz <= 52:
            chosen_font, chosen_lines, chosen_sz = f_try, lines, sz
            break
    if chosen_font is None:
        chosen_sz = 42
        chosen_font = load_font(chosen_sz, 750, scale)
        chosen_lines = wrap_chapter_title(ch_title, chosen_font, max_w)[:3]

    lead = int(round(chosen_sz * 1.08))
    title_y_start = 216 if len(chosen_lines) == 3 else (224 if len(chosen_lines) == 2 else 238)
    for idx, line in enumerate(chosen_lines):
        draw.text((int(TEXT_X * scale), int((title_y_start + idx * lead) * scale)), line, font=chosen_font, fill=INK)

    # Subtitle stack anchored identically at bottom (Group descender at y=582)
    font_sub = load_font(52, 470, scale)
    sub_y0 = 408
    sub_lead = 56
    for j, sline in enumerate(SUB_LINES):
        draw.text((int(SUB_X * scale), int((sub_y0 + j * sub_lead) * scale)), sline, font=font_sub, fill=INK)


# --- 36 Unique Mathematical Emblem Generators (ch01..ch36) ---

def ch01_emblem(ov, cx, cy, s):
    """Ch 1: Cells, quiescence, update — Finite active core inside quiescent grid U vs single walker."""
    d = ImageDraw.Draw(ov)
    step = 66 * s
    for i in range(-2, 3):
        draw_line(d, (cx - 2 * step, cy + i * step), (cx + 2 * step, cy + i * step), (6 if abs(i) == 2 else 4) * s)
        draw_line(d, (cx + i * step, cy - 2 * step), (cx + i * step, cy + 2 * step), (6 if abs(i) == 2 else 4) * s)
    # Active non-quiescent central cluster (3 cells) + resting quiescent dots around
    for gx, gy in ((-1, 0), (0, 0), (0, -1)):
        x0 = cx + gx * step + 5 * s
        y0 = cy + gy * step + 5 * s
        d.rectangle([x0, y0, x0 + step - 10 * s, y0 + step - 10 * s], fill=INK)
    for gx, gy in ((-2, -2), (1, -2), (-2, 1), (1, 1)):
        draw_node(d, (cx + (gx + 0.5) * step, cy + (gy + 0.5) * step), 5 * s, filled=True)
    # Synchronous pulse wave circle expanding around center
    r = 158 * s
    d.arc([cx - r, cy - r, cx + r, cy + r], start=-40, end=50, fill=INK, width=int(6 * s))
    d.arc([cx - r, cy - r, cx + r, cy + r], start=140, end=230, fill=INK, width=int(6 * s))


def ch02_emblem(ov, cx, cy, s):
    """Ch 2: Transmission states, ordinary and special — Two orthogonal classes bridged only by Confluent C."""
    d = ImageDraw.Draw(ov)
    # Left: Ordinary channel (single arrow); Right: Special channel (double arrow); Center: Confluent diamond/box
    r_box = 48 * s
    draw_rounded_box(d, [cx - r_box, cy - r_box, cx + r_box, cy + r_box], 8 * s, 7.5 * s, fill=PAPER_RGBA)
    d.polygon([(cx, cy - 28 * s), (cx + 28 * s, cy), (cx, cy + 28 * s), (cx - 28 * s, cy)], outline=INK, width=int(5 * s))
    draw_node(d, (cx, cy), 8 * s, filled=True)
    # Two ordinary inputs (top and left, conjoining)
    draw_arrow(d, (cx - 155 * s, cy), (cx - r_box - 6 * s, cy), 7.5 * s, 22 * s)
    draw_arrow(d, (cx, cy - 155 * s), (cx, cy - r_box - 6 * s), 7.5 * s, 22 * s)
    draw_node(d, (cx - 155 * s, cy), 8 * s, filled=True)
    draw_node(d, (cx, cy - 155 * s), 8 * s, filled=True)
    # Special output (right, double chevron)
    draw_line(d, (cx + r_box, cy), (cx + 135 * s, cy), 8 * s)
    draw_arrow_head(d, (cx + 158 * s, cy), 0.0, 23 * s, filled=True)
    draw_arrow_head(d, (cx + 138 * s, cy), 0.0, 23 * s, filled=True)
    # Non-crossing barrier line below showing ordinary != special
    draw_dashed_line(d, (cx - 120 * s, cy + 96 * s), (cx + 120 * s, cy + 96 * s), 4.5 * s, 12 * s, 9 * s)
    draw_cross_mark(d, (cx, cy + 96 * s), 15 * s, 6 * s)


def ch03_emblem(ov, cx, cy, s):
    """Ch 3: The growth rule: nine cases, confirmed twice — Binary decision tree branching to 8 directed states + 1111 confluent."""
    d = ImageDraw.Draw(ov)
    # Binary tree from left to right ending in 9 terminals (4 ordinary, 4 special, 1 confluent)
    x0, x1, x2, x3 = cx - 145 * s, cx - 55 * s, cx + 35 * s, cx + 125 * s
    draw_node(d, (x0, cy), 11 * s, filled=True)
    # Split 0 (ordinary, top) vs 1 (special, bottom)
    for s1, y1 in ((-1, cy - 72 * s), (1, cy + 72 * s)):
        draw_line(d, (x0, cy), (x1, y1), 7 * s)
        draw_node(d, (x1, y1), 9 * s, filled=(s1 == 1), stroke_w=5 * s)
        for s2, dy2 in ((-1, -36 * s), (1, 36 * s)):
            y2 = y1 + dy2
            draw_line(d, (x1, y1), (x2, y2), 5.5 * s)
            draw_node(d, (x2, y2), 7 * s, filled=True)
            for s3, dy3 in ((-1, -16 * s), (1, 16 * s)):
                y3 = y2 + dy3
                draw_line(d, (x2, y2), (x3, y3), 4.5 * s)
                draw_node(d, (x3, y3), 6 * s, filled=(s1 == 1), stroke_w=4 * s)
    # 9th branch: 1111 Confluent spur at bottom right
    y_conf = cy + 146 * s
    draw_line(d, (x2, cy + 108 * s), (x3, y_conf), 5.5 * s)
    d.rectangle([x3 - 11 * s, y_conf - 11 * s, x3 + 11 * s, y_conf + 11 * s], fill=PAPER_RGBA, outline=INK, width=int(5 * s))
    draw_node(d, (x3, y_conf), 4.5 * s, filled=True)


def ch04_emblem(ov, cx, cy, s):
    """Ch 4: Colour count, and what a read costs — 3-colour minimum triad (straight wire, left turn 0, right turn 1) inside cyclic ring."""
    d = ImageDraw.Draw(ov)
    r = 136 * s
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=INK, width=int(6.5 * s))
    # 3 role stations at 120 deg intervals + central 3-way routing fork
    for k in range(3):
        ang = -math.pi / 2 + k * (2 * math.pi / 3)
        px, py = cx + r * math.cos(ang), cy + r * math.sin(ang)
        if k == 0:
            draw_node(d, (px, py), 16 * s, filled=True)  # straight wire
        elif k == 1:
            draw_node(d, (px, py), 16 * s, filled=False, stroke_w=6.5 * s)  # left turn
        else:
            d.rectangle([px - 15 * s, py - 15 * s, px + 15 * s, py + 15 * s], fill=PAPER_RGBA, outline=INK, width=int(6.5 * s))
            draw_node(d, (px, py), 6 * s, filled=True)
    # Central cell with 3 orthogonal exit arrows (straight N, left W, right E)
    draw_line(d, (cx, cy + 82 * s), (cx, cy), 8 * s)
    draw_arrow(d, (cx, cy), (cx, cy - 82 * s), 7.5 * s, 20 * s)
    draw_arrow(d, (cx, cy), (cx - 86 * s, cy), 7.5 * s, 20 * s)
    draw_arrow(d, (cx, cy), (cx + 86 * s, cy), 7.5 * s, 20 * s)
    draw_node(d, (cx, cy), 12 * s, filled=False, stroke_w=6 * s)


def ch05_emblem(ov, cx, cy, s):
    """Ch 5: Dimension — 4D tesseract projection + log(d) settling horizon."""
    draw_concept_07_dimensional_horizon(ov, cx, cy, s)


def ch06_emblem(ov, cx, cy, s):
    """Ch 6: What the substrate will not do — Ten closed routes: octagonal barrier frame sealing an impossible cyclic double-read loop."""
    d = ImageDraw.Draw(ov)
    r = 144 * s
    pts = []
    for k in range(8):
        ang = math.pi / 8 + k * (math.pi / 4)
        pts.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
    draw_polyline(d, pts, 8 * s, closed=True)
    # Inside: cell square + attempted return loop blocked by crisp metrological stop bar
    sq = 38 * s
    d.rectangle([cx - sq, cy - sq, cx + sq, cy + sq], fill=PAPER_RGBA, outline=INK, width=int(6.5 * s))
    r_loop = 82 * s
    d.arc([cx - r_loop, cy - r_loop, cx + r_loop, cy + r_loop], start=35, end=315, fill=INK, width=int(6.5 * s))
    # Diagonal prohibition slash across the impossible re-read
    draw_line(d, (cx - 98 * s, cy + 98 * s), (cx + 98 * s, cy - 98 * s), 16 * s, color=PAPER_RGBA)
    draw_line(d, (cx - 102 * s, cy + 102 * s), (cx + 102 * s, cy - 102 * s), 8.5 * s, color=INK)


def ch07_emblem(ov, cx, cy, s):
    """Ch 7: The rule, the ant, and the conventions — White->Right, Black->Left compass & N=0,E=1,S=2,W=3 convention cross."""
    d = ImageDraw.Draw(ov)
    # Two adjacent cells: Left white cell turning Right, Right black cell turning Left
    w = 104 * s
    d.rectangle([cx - w, cy - w / 2, cx, cy + w / 2], fill=PAPER_RGBA, outline=INK, width=int(7 * s))
    d.rectangle([cx, cy - w / 2, cx + w, cy + w / 2], fill=INK, outline=INK, width=int(7 * s))
    # Left cell: enters from bottom, turns right (East)
    lx = cx - w / 2
    draw_line(d, (lx, cy + w / 2 + 46 * s), (lx, cy), 7.5 * s)
    draw_arrow(d, (lx, cy), (lx + 38 * s, cy), 7.5 * s, 19 * s)
    # Right cell (knocked out in white ink!): enters from bottom, turns left (West)
    rx = cx + w / 2
    draw_line(d, (rx, cy + w / 2 + 46 * s), (rx, cy + w / 2), 7.5 * s, color=INK)
    draw_line(d, (rx, cy + w / 2 - 4 * s), (rx, cy), 7.5 * s, color=PAPER_RGBA)
    draw_arrow(d, (rx, cy), (rx - 38 * s, cy), 7.5 * s, 19 * s, color=PAPER_RGBA)
    # Top heading parity compass ticks (N=0, E=1, S=2, W=3)
    draw_line(d, (cx, cy - w / 2 - 58 * s), (cx, cy - w / 2 - 22 * s), 6 * s)
    draw_node(d, (cx, cy - w / 2 - 58 * s), 8.5 * s, filled=True)


def ch08_emblem(ov, cx, cy, s):
    """Ch 8: The drawn library — Four digitised vector gates (AND, NOT, Copy, Cross) in a 2x2 precision blueprint grid."""
    d = ImageDraw.Draw(ov)
    gap = 18 * s
    bw = 118 * s
    bh = 98 * s
    boxes = [
        (cx - gap - bw, cy - gap - bh, "AND"),
        (cx + gap, cy - gap - bh, "NOT"),
        (cx - gap - bw, cy + gap, "COPY"),
        (cx + gap, cy + gap, "CROSS"),
    ]
    for x0, y0, kind in boxes:
        x1, y1 = x0 + bw, y0 + bh
        draw_rounded_box(d, [x0, y0, x1, y1], 8 * s, 6.5 * s, fill=PAPER_RGBA)
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2
        if kind == "AND":
            r = 22 * s
            draw_line(d, (mx - 18 * s, my - r), (mx - 18 * s, my + r), 5.5 * s)
            draw_line(d, (mx - 18 * s, my - r), (mx, my - r), 5.5 * s)
            draw_line(d, (mx - 18 * s, my + r), (mx, my + r), 5.5 * s)
            d.arc([mx - r, my - r, mx + r, my + r], -90, 90, fill=INK, width=int(5.5 * s))
        elif kind == "NOT":
            tri = [(mx - 20 * s, my - 20 * s), (mx - 20 * s, my + 20 * s), (mx + 12 * s, my)]
            draw_polyline(d, tri, 5.5 * s, closed=True)
            draw_node(d, (mx + 22 * s, my), 6 * s, filled=False, stroke_w=4.8 * s)
        elif kind == "COPY":
            draw_line(d, (mx, my - 26 * s), (mx, my + 26 * s), 5.5 * s)
            draw_node(d, (mx, my - 26 * s), 7.5 * s, filled=True)
            draw_node(d, (mx, my + 26 * s), 7.5 * s, filled=False, stroke_w=5 * s)
        elif kind == "CROSS":
            draw_line(d, (mx - 24 * s, my - 22 * s), (mx + 24 * s, my + 22 * s), 5.5 * s)
            draw_line(d, (mx - 8 * s, my + 8 * s), (mx + 8 * s, my - 8 * s), 13 * s, color=PAPER_RGBA)
            draw_line(d, (mx - 24 * s, my + 22 * s), (mx + 24 * s, my - 22 * s), 5.5 * s)


def ch09_emblem(ov, cx, cy, s):
    """Ch 9: Chaining: the parity invariant, and the chain that computes — Continuous-ant NAND chain."""
    draw_concept_04_parity_gate_chain(ov, cx, cy, s)


def ch10_emblem(ov, cx, cy, s):
    """Ch 10: The column tape — Five stacked 2-cell registers in a vertical column connected by 4 one-shot hops."""
    d = ImageDraw.Draw(ov)
    rw, rh = 38 * s, 26 * s
    ys = [cy + (i - 2) * 68 * s for i in range(5)]
    for idx, ry in enumerate(ys):
        # Left cell & right cell of register pair
        is_spent = idx < 4  # top 4 flipped/consumed behind the moving bit, 5th holds arrived value
        d.rectangle([cx - rw, ry - rh / 2, cx, ry + rh / 2], fill=(PAPER_RGBA if is_spent else INK), outline=INK, width=int(5.5 * s))
        d.rectangle([cx, ry - rh / 2, cx + rw, ry + rh / 2], fill=PAPER_RGBA, outline=INK, width=int(5.5 * s))
        if is_spent:
            # Diagonal spent mark inside consumed registers
            draw_line(d, (cx - rw + 5 * s, ry + rh / 2 - 5 * s), (cx - 5 * s, ry - rh / 2 + 5 * s), 4 * s)
        if idx < 4:
            ny = ys[idx + 1]
            # Right-hand hop arc carrying bit downward
            arc_box = [cx + rw + 10 * s, ry, cx + rw + 66 * s, ny]
            draw_line(d, (cx + rw, ry), (cx + rw + 36 * s, ry), 5.5 * s)
            draw_line(d, (cx + rw + 36 * s, ry), (cx + rw + 36 * s, ny), 5.5 * s)
            draw_arrow(d, (cx + rw + 36 * s, ny), (cx + rw + 4 * s, ny), 5.5 * s, 16 * s)


def ch11_emblem(ov, cx, cy, s):
    """Ch 11: The Cross gate, and the sideways tape that does not exist — Crossing wires X inside port-offset frame blocking sideways chain."""
    d = ImageDraw.Draw(ov)
    bw, bh = 180 * s, 190 * s
    x0, y0 = cx - bw / 2, cy - bh / 2
    x1, y1 = cx + bw / 2, cy + bh / 2
    draw_rounded_box(d, [x0, y0, x1, y1], 10 * s, 7 * s, fill=PAPER_RGBA)
    # Input ports at top (cols 8..9 and 36..37) crossing cleanly to row 31 (above bottom!)
    in_l, in_r = cx - 52 * s, cx + 52 * s
    port_y = y1 - 38 * s  # Row 31 of 37: recessed inside body, causing collision!
    draw_line(d, (in_l, y0 - 28 * s), (in_l, y0 + 18 * s), 7 * s)
    draw_line(d, (in_r, y0 - 28 * s), (in_r, y0 + 18 * s), 7 * s)
    draw_line(d, (in_l, y0 + 18 * s), (in_r, port_y), 7 * s)
    draw_line(d, (cx - 12 * s, (y0 + 18 * s + port_y) / 2 + 10 * s), (cx + 12 * s, (y0 + 18 * s + port_y) / 2 - 10 * s), 15 * s, color=PAPER_RGBA)
    draw_line(d, (in_r, y0 + 18 * s), (in_l, port_y), 7 * s)
    draw_node(d, (in_l, port_y), 9 * s, filled=True)
    draw_node(d, (in_r, port_y), 9 * s, filled=True)
    # Dashed blocked sideways arrow to right
    draw_dashed_line(d, (x1 + 14 * s, cy), (x1 + 78 * s, cy), 6 * s, 11 * s, 8 * s)
    draw_cross_mark(d, (x1 + 52 * s, cy), 16 * s, 6.5 * s)


def ch12_emblem(ov, cx, cy, s):
    """Ch 12: The accumulator — Cascaded k-stage NAND fold ladder with fresh primary inputs entering each stage."""
    d = ImageDraw.Draw(ov)
    stages = 4
    sy0 = cy - 135 * s
    dy = 86 * s
    for i in range(stages):
        y = sy0 + i * dy
        box = [cx - 46 * s, y - 24 * s, cx + 64 * s, y + 24 * s]
        draw_rounded_box(d, box, 6 * s, 6.5 * s, fill=PAPER_RGBA)
        # Fresh primary input entering from left
        draw_arrow(d, (cx - 132 * s, y), (cx - 50 * s, y), 6 * s, 17 * s)
        draw_node(d, (cx - 132 * s, y), 7.5 * s, filled=True)
        # Running accumulator fold down to next stage
        if i < stages - 1:
            draw_arrow(d, (cx + 10 * s, y + 24 * s), (cx + 10 * s, y + dy - 28 * s), 6.5 * s, 17 * s)
        else:
            draw_arrow(d, (cx + 64 * s, y), (cx + 132 * s, y), 7.5 * s, 20 * s)


def ch13_emblem(ov, cx, cy, s):
    """Ch 13: The programmable fold — 4-stage vertical program bus toggling A (21-row compact) vs N (33-row inverted) stages."""
    d = ImageDraw.Draw(ov)
    # 4 stages: A, N, A, N with distinct pitches and toggle inverter nodes
    specs = [("A", -128, 36, False), ("N", -52, 52, True), ("A", 28, 36, False), ("N", 108, 52, True)]
    prev_bot = None
    for label, yc, h, has_not in specs:
        y0 = cy + (yc - h / 2) * s
        y1 = cy + (yc + h / 2) * s
        draw_rounded_box(d, [cx - 70 * s, y0, cx + 70 * s, y1], 6 * s, 6.5 * s, fill=(INK if has_not else PAPER_RGBA))
        # Program selector bit rail on right
        px = cx + 122 * s
        py = (y0 + y1) / 2
        draw_dashed_line(d, (cx + 70 * s, py), (px, py), 4.5 * s, 8 * s, 6 * s)
        draw_node(d, (px, py), 10 * s, filled=has_not, stroke_w=5.5 * s)
        if prev_bot is not None:
            draw_line(d, (cx, prev_bot), (cx, y0), 7 * s)
        prev_bot = y1
    draw_arrow(d, (cx, prev_bot), (cx, cy + 168 * s), 7.5 * s, 19 * s)


def ch14_emblem(ov, cx, cy, s):
    """Ch 14: The ceiling — Hard horizontal ceiling bar capping upward paths (8 of 65,536 functions, no fan-out)."""
    d = ImageDraw.Draw(ov)
    ceil_y = cy - 68 * s
    # Heavy ceiling beam with structural hatch ticks above
    draw_line(d, (cx - 150 * s, ceil_y), (cx + 150 * s, ceil_y), 10 * s)
    for hx in np.linspace(cx - 135 * s, cx + 115 * s, 8):
        draw_line(d, (hx, ceil_y), (hx + 20 * s, ceil_y - 26 * s), 4.5 * s)
    # Attempted fan-out below: single register trying to split into two branches, colliding with ceiling
    reg_y = cy + 92 * s
    d.rectangle([cx - 34 * s, reg_y - 16 * s, cx, reg_y + 16 * s], fill=INK, outline=INK, width=int(5 * s))
    d.rectangle([cx, reg_y - 16 * s, cx + 34 * s, reg_y + 16 * s], fill=PAPER_RGBA, outline=INK, width=int(5 * s))
    # Left branch reaches consumer; right fan-out branch is blocked at ceiling
    draw_line(d, (cx, reg_y - 16 * s), (cx, cy + 18 * s), 7.5 * s)
    draw_line(d, (cx, cy + 18 * s), (cx - 76 * s, cy + 18 * s), 7.5 * s)
    draw_arrow(d, (cx - 76 * s, cy + 18 * s), (cx - 76 * s, ceil_y + 14 * s), 7.5 * s, 20 * s)
    draw_dashed_line(d, (cx, cy + 18 * s), (cx + 76 * s, cy + 18 * s), 6 * s, 10 * s, 8 * s)
    draw_dashed_line(d, (cx + 76 * s, cy + 18 * s), (cx + 76 * s, ceil_y + 18 * s), 6 * s, 10 * s, 8 * s)
    draw_cross_mark(d, (cx + 76 * s, cy - 22 * s), 16 * s, 6.5 * s)


def ch15_emblem(ov, cx, cy, s):
    """Ch 15: Many ants — Two ant trajectories meeting at a shared approach cell; first passes, second deflected away."""
    d = ImageDraw.Draw(ov)
    # Central shared register/approach cell
    sq = 32 * s
    d.rectangle([cx - sq, cy - sq, cx + sq, cy + sq], fill=INK)
    # Ant 1: enters from West, reads & flips cell, exits North cleanly
    draw_line(d, (cx - 148 * s, cy - 10 * s), (cx - sq, cy - 10 * s), 8 * s)
    draw_node(d, (cx - 148 * s, cy - 10 * s), 9 * s, filled=True)
    draw_arrow(d, (cx, cy - sq), (cx, cy - 150 * s), 8 * s, 22 * s)
    # Ant 2 (dashed/hollow): arrives on parallel/delayed corridor from South, deflected East into stray drift!
    draw_line(d, (cx, cy + 150 * s), (cx, cy + sq + 12 * s), 7 * s)
    draw_node(d, (cx, cy + 150 * s), 9 * s, filled=False, stroke_w=5.5 * s)
    # Deflection turn before/at flipped cell
    pts_deflect = [(cx, cy + sq + 12 * s), (cx + 68 * s, cy + sq + 12 * s), (cx + 132 * s, cy + 108 * s)]
    draw_polyline(d, pts_deflect, 7 * s)
    ang = math.atan2(pts_deflect[2][1] - pts_deflect[1][1], pts_deflect[2][0] - pts_deflect[1][0])
    draw_arrow_head(d, (cx + 142 * s, cy + 118 * s), ang, 21 * s, filled=True)


def ch16_emblem(ov, cx, cy, s):
    """Ch 16: The machine lifted: three dimensions — Isometric two-layer phase-clock bridge."""
    draw_concept_06_3d_layer_bridge(ov, cx, cy, s)


def ch17_emblem(ov, cx, cy, s):
    """Ch 17: What a tape has to do — Three horizontal tiers comparing Register Pair (1-shot), 2^N Tree, and Self-Restoring Highway."""
    d = ImageDraw.Draw(ov)
    # Tier 1 (top): 2-cell register pair (one-shot)
    y1 = cy - 104 * s
    d.rectangle([cx - 110 * s, y1 - 22 * s, cx - 60 * s, y1 + 22 * s], fill=INK, outline=INK, width=int(5 * s))
    d.rectangle([cx - 60 * s, y1 - 22 * s, cx - 10 * s, y1 + 22 * s], fill=PAPER_RGBA, outline=INK, width=int(5 * s))
    draw_arrow(d, (cx + 10 * s, y1), (cx + 120 * s, y1), 6.5 * s, 18 * s)
    draw_cross_mark(d, (cx + 65 * s, y1), 13 * s, 5.5 * s)

    # Tier 2 (middle): Forking 2^N lookup tree branches
    y2 = cy
    draw_line(d, (cx - 110 * s, y2), (cx - 35 * s, y2), 7 * s)
    draw_node(d, (cx - 110 * s, y2), 8 * s, filled=True)
    for dy in (-28 * s, 28 * s):
        draw_line(d, (cx - 35 * s, y2), (cx + 25 * s, y2 + dy), 6 * s)
        for dy2 in (-14 * s, 14 * s):
            draw_arrow(d, (cx + 25 * s, y2 + dy), (cx + 120 * s, y2 + dy + dy2), 5 * s, 14 * s)

    # Tier 3 (bottom): Self-restoring periodic highway loop
    y3 = cy + 108 * s
    draw_rounded_box(d, [cx - 110 * s, y3 - 24 * s, cx + 116 * s, y3 + 24 * s], 24 * s, 7 * s, fill=None)
    draw_arrow_head(d, (cx + 12 * s, y3 - 24 * s), 0.0, 19 * s, filled=True)
    draw_arrow_head(d, (cx - 12 * s, y3 + 24 * s), math.pi, 19 * s, filled=True)


def ch18_emblem(ov, cx, cy, s):
    """Ch 18: Encoding and reading — The 2^N write-back lookup tree & 2^N/4 injection floor."""
    draw_concept_05_exponential_tree(ov, cx, cy, s)


def ch19_emblem(ov, cx, cy, s):
    """Ch 19: The destructive read, in tape terms — Destructive cell flip."""
    draw_concept_01_destructive_flip(ov, cx, cy, s)


def ch20_emblem(ov, cx, cy, s):
    """Ch 20: The highway as the one self-restoring tape — 104-step periodic highway corridor."""
    draw_concept_02_highway_corridor(ov, cx, cy, s)


def ch21_emblem(ov, cx, cy, s):
    """Ch 21: What the road needs, and what a visit costs it — Perturbed single cell breaking highway phase into divergent drift."""
    d = ImageDraw.Draw(ov)
    # Clean incoming 45-deg highway from bottom-left hitting a flipped defect cell at center, scattering phase!
    p_start = (cx - 135 * s, cy + 125 * s)
    draw_line(d, p_start, (cx - 24 * s, cy + 14 * s), 9 * s)
    draw_node(d, p_start, 9 * s, filled=True)
    # Parallel corridor rails up to defect
    draw_line(d, (cx - 155 * s, cy + 95 * s), (cx - 35 * s, cy - 25 * s), 5 * s)
    draw_line(d, (cx - 105 * s, cy + 145 * s), (cx + 15 * s, cy + 25 * s), 5 * s)
    # Single perturbed load-bearing cell at center
    sq = 26 * s
    d.rectangle([cx - sq, cy - sq, cx + sq, cy + sq], fill=INK)
    d.rectangle([cx - sq - 10 * s, cy - sq - 10 * s, cx + sq + 10 * s, cy + sq + 10 * s], outline=INK, width=int(4.5 * s))
    # Original unperturbed phase (faint dashed 45-deg continuation)
    draw_dashed_line(d, (cx + 22 * s, cy - 22 * s), (cx + 135 * s, cy - 135 * s), 4.5 * s, 10 * s, 9 * s)
    # Phase-shifted recovery highway offset sideways
    pts_shift = [(cx + sq, cy), (cx + 76 * s, cy + 32 * s), (cx + 148 * s, cy - 40 * s)]
    draw_polyline(d, pts_shift, 8.5 * s)
    ang = math.atan2(pts_shift[2][1] - pts_shift[1][1], pts_shift[2][0] - pts_shift[1][0])
    draw_arrow_head(d, (cx + 156 * s, cy - 48 * s), ang, 22 * s, filled=True)


def ch22_emblem(ov, cx, cy, s):
    """Ch 22: The 29-state machine — 3x3 memoised block-stepper neighborhood & 4-cell period-4 excitation loop."""
    d = ImageDraw.Draw(ov)
    # Outer 3x3 memoised block neighborhood
    span = 138 * s
    draw_rounded_box(d, [cx - span, cy - span, cx + span, cy + span], 12 * s, 7.5 * s, fill=None)
    step = (2 * span) / 3.0
    for k in (1, 2):
        p = -span + k * step
        draw_dashed_line(d, (cx + p, cy - span), (cx + p, cy + span), 3.8 * s, 9 * s, 7 * s)
        draw_dashed_line(d, (cx - span, cy + p), (cx + span, cy + p), 3.8 * s, 9 * s, 7 * s)
    # Central 4-cell circulating pulse loop (validation V5, period 4)
    r_loop = 48 * s
    corners = [(cx - r_loop, cy - r_loop), (cx + r_loop, cy - r_loop), (cx + r_loop, cy + r_loop), (cx - r_loop, cy + r_loop)]
    for i in range(4):
        p0 = corners[i]
        p1 = corners[(i + 1) % 4]
        draw_arrow(d, p0, p1, 7.5 * s, 18 * s)
    for idx, pt in enumerate(corners):
        draw_node(d, pt, 10 * s, filled=(idx == 0), stroke_w=5.5 * s)


def ch23_emblem(ov, cx, cy, s):
    """Ch 23: The organ inventory, and the layer table — Stratified 4-tier architectural fidelity pyramid (Cells -> Hybrids -> Schematics -> Missing CU)."""
    d = ImageDraw.Draw(ov)
    tiers = [
        (-126, 76, True, False),    # Top: Block diagram CU (dashed, not printed)
        (-44, 104, True, True),     # Schematics (organ-level boxes)
        (38, 132, False, False),    # Parametric & Hybrid (periphery + sub-blocks)
        (120, 158, False, True),    # Bottom foundation: Cell-level fixed & reproduced (solid grid)
    ]
    bh = 52 * s
    for yc, half_w, is_dashed, has_detail in tiers:
        y0, y1 = cy + yc * s - bh / 2, cy + yc * s + bh / 2
        x0, x1 = cx - half_w * s, cx + half_w * s
        if is_dashed and not has_detail:
            pts = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
            for i in range(4):
                draw_dashed_line(d, pts[i], pts[(i + 1) % 4], 5.5 * s, 12 * s, 8 * s)
        else:
            draw_rounded_box(d, [x0, y0, x1, y1], 6 * s, 6.5 * s, fill=PAPER_RGBA)
            if is_dashed and has_detail:
                draw_dashed_line(d, (cx, y0), (cx, y1), 4.5 * s, 8 * s, 6 * s)
            elif not is_dashed and not has_detail:
                d.rectangle([cx - 34 * s, y0 + 12 * s, cx + 34 * s, y1 - 12 * s], outline=INK, width=int(4.5 * s))
            elif not is_dashed and has_detail:
                # Cell-level grid ticks across bottom foundation
                for gx in np.linspace(x0 + 38 * s, x1 - 38 * s, 6):
                    draw_line(d, (gx, y0), (gx, y1), 4.2 * s)


def ch24_emblem(ov, cx, cy, s):
    """Ch 24: The arm, as printed and as reproduced — Constructing arm head (2x5 special+ordinary rows advancing 1 cell right)."""
    d = ImageDraw.Draw(ov)
    # 2 rows x 4 cols arm head + newly grown 5th column on right
    cw = 58 * s
    x_start = cx - 150 * s
    y_top = cy - cw
    # Top row: special-right (double arrows); Bottom row: ordinary-right (single arrows) turning up at head
    for col in range(4):
        x0 = x_start + col * cw
        d.rectangle([x0, y_top, x0 + cw, cy], fill=PAPER_RGBA, outline=INK, width=int(6 * s))
        d.rectangle([x0, cy, x0 + cw, cy + cw], fill=PAPER_RGBA, outline=INK, width=int(6 * s))
        # Mini arrows inside cells
        mx = x0 + cw / 2
        draw_arrow(d, (mx - 14 * s, y_top + cw / 2), (mx + 16 * s, y_top + cw / 2), 4.5 * s, 12 * s)
        draw_arrow(d, (mx - 14 * s, cy + cw / 2), (mx + 16 * s, cy + cw / 2), 4.5 * s, 12 * s)
    # Advanced head column (col 4, dashed/highlighted growth step from 11101101110000)
    hx0 = x_start + 4 * cw + 14 * s
    d.rectangle([hx0, y_top, hx0 + cw, cy], fill=INK, outline=INK, width=int(6 * s))
    d.rectangle([hx0, cy, hx0 + cw, cy + cw], fill=PAPER_RGBA, outline=INK, width=int(6 * s))
    # Stimulus input ports s and o on left
    draw_arrow(d, (x_start - 42 * s, cy + cw / 2), (x_start - 4 * s, cy + cw / 2), 7 * s, 18 * s)


def ch25_emblem(ov, cx, cy, s):
    """Ch 25: The construction algorithm, printed in full — Secondary quadrant rectangle (alpha x beta at x1,y1) swept by boustrophedon arm scan."""
    d = ImageDraw.Draw(ov)
    # First-quadrant axes from origin at bottom-left
    ox, oy = cx - 136 * s, cy + 132 * s
    draw_arrow(d, (ox, oy), (cx + 152 * s, oy), 6.5 * s, 19 * s)
    draw_arrow(d, (ox, oy), (ox, cy - 152 * s), 6.5 * s, 19 * s)
    draw_node(d, (ox, oy), 8.5 * s, filled=True)
    # Secondary target automaton box (width alpha, height beta)
    bx0, by0 = cx - 64 * s, cy - 118 * s
    bx1, by1 = cx + 118 * s, cy + 48 * s
    draw_rounded_box(d, [bx0, by0, bx1, by1], 6 * s, 6.5 * s, fill=PAPER_RGBA)
    # Raster horizontal advance / retreat rows inside target box
    for idx, ry in enumerate(np.linspace(by0 + 28 * s, by1 - 28 * s, 4)):
        if idx % 2 == 0:
            draw_arrow(d, (bx0 + 20 * s, ry), (bx1 - 20 * s, ry), 5.5 * s, 15 * s)
        else:
            draw_arrow(d, (bx1 - 20 * s, ry), (bx0 + 20 * s, ry), 5.5 * s, 15 * s)
    # Arm extension stem from origin up to upper-left corner
    draw_dashed_line(d, (ox + 26 * s, oy), (ox + 26 * s, by0 + 28 * s), 5 * s, 10 * s, 7 * s)
    draw_dashed_line(d, (ox + 26 * s, by0 + 28 * s), (bx0 + 20 * s, by0 + 28 * s), 5 * s, 10 * s, 7 * s)


def ch26_emblem(ov, cx, cy, s):
    """Ch 26: What the construction unit must do, and what is missing — Main Confluent & Missing CU diagram."""
    draw_concept_03_von_neumann_confluent(ov, cx, cy, s)


def ch27_emblem(ov, cx, cy, s):
    """Ch 27: The dataset and its family — Six geometric cloud families (square cloud, disc, annulus, triangle, two discs, wall) around ant start."""
    d = ImageDraw.Draw(ov)
    # Concentric annulus + square cloud frame + central ant start crosshairs
    sq = 132 * s
    draw_rounded_box(d, [cx - sq, cy - sq, cx + sq, cy + sq], 10 * s, 7 * s, fill=None)
    r1, r2 = 96 * s, 52 * s
    d.ellipse([cx - r1, cy - r1, cx + r1, cy + r1], outline=INK, width=int(6 * s))
    d.ellipse([cx - r2, cy - r2, cx + r2, cy + r2], outline=INK, width=int(5 * s))
    # Random 50%-density cloud sample dots in the annulus ring
    rng = np.random.default_rng(27)
    for ang in np.linspace(0, 2 * math.pi, 16, endpoint=False):
        rr = 74 * s
        if rng.random() > 0.35:
            draw_node(d, (cx + rr * math.cos(ang), cy + rr * math.sin(ang)), 5.5 * s, filled=True)
    # Central ant starting point + escape vector
    draw_node(d, (cx, cy), 10 * s, filled=True)
    draw_arrow(d, (cx, cy), (cx + 154 * s, cy - 154 * s), 7.5 * s, 22 * s)


def ch28_emblem(ov, cx, cy, s):
    """Ch 28: The distribution, and the prelude that is real and useless — Right-skewed 10,000-run onset density curve (p99 = 6.7x median) & noisy envelope."""
    d = ImageDraw.Draw(ov)
    ax0, ay0 = cx - 144 * s, cy + 112 * s
    ax1, ay1 = cx + 150 * s, cy - 124 * s
    # Axes
    draw_line(d, (ax0, ay0), (ax1, ay0), 7 * s)
    draw_line(d, (ax0, ay0), (ax0, ay1), 7 * s)
    # Right-skewed log-normal-like onset density curve
    pts = []
    for i in range(45):
        t = i / 44.0
        x = ax0 + 10 * s + t * (276 * s)
        # Sharp rise, peak around t=0.22, long heavy right tail
        u = max(1e-3, t * 4.2)
        y_val = (1.0 / u) * math.exp(-((math.log(u) - 0.1) ** 2) / 0.42)
        y_norm = min(1.0, y_val / 1.32)
        pts.append((x, ay0 - y_norm * 205 * s))
    draw_polyline(d, pts, 8 * s)
    # Vertical median & 99th-percentile ticks
    med_x = ax0 + 72 * s
    p99_x = ax0 + 236 * s
    draw_dashed_line(d, (med_x, ay0), (med_x, ay0 - 196 * s), 5 * s, 10 * s, 7 * s)
    draw_dashed_line(d, (p99_x, ay0), (p99_x, ay0 - 75 * s), 4.5 * s, 8 * s, 7 * s)
    draw_node(d, (med_x, ay0), 8 * s, filled=True)
    draw_node(d, (p99_x, ay0), 8 * s, filled=False, stroke_w=5 * s)


def ch29_emblem(ov, cx, cy, s):
    """Ch 29: The slope wave, and the infinite cloud — Smooth k^2 + lag curve cutting cleanly through phantom pilot wave + outside-cloud exit."""
    d = ImageDraw.Draw(ov)
    ax0, ay0 = cx - 142 * s, cy + 118 * s
    ax1, ay1 = cx + 146 * s, cy - 124 * s
    draw_line(d, (ax0, ay0), (ax1, ay0), 7 * s)
    draw_line(d, (ax0, ay0), (ax0, ay1), 7 * s)
    # Phantom oscillating pilot slope wave (dashed)
    wave_pts = []
    smooth_pts = []
    for i in range(36):
        t = i / 35.0
        px = ax0 + 14 * s + t * 264 * s
        sy = ay0 - (24 + 178 * (t ** 1.35)) * s
        wy = sy + math.sin(t * 3.2 * math.pi) * 34 * s
        smooth_pts.append((px, sy))
        wave_pts.append((px, wy))
    for i in range(len(wave_pts) - 1):
        if i % 2 == 0:
            draw_line(d, wave_pts[i], wave_pts[i + 1], 4.2 * s)
    # True 500-run k^2 + flat lag curve (bold solid with 5 measured size checkpoints)
    draw_polyline(d, smooth_pts, 8.5 * s)
    for frac in (0.08, 0.28, 0.50, 0.74, 0.96):
        idx = int(round(frac * 35))
        draw_node(d, smooth_pts[idx], 8.5 * s, filled=True)


def ch30_emblem(ov, cx, cy, s):
    """Ch 30: The extra battery, and what broke — Pre-registered hash-locked prediction shield subjected to falsification stress split (4 broke / 4 held)."""
    d = ImageDraw.Draw(ov)
    # Hexagonal metrological test anvil/frame split diagonally: 4 intact nodes vs 4 fractured nodes
    r = 142 * s
    hex_pts = []
    for k in range(6):
        ang = -math.pi / 2 + k * (math.pi / 3)
        hex_pts.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
    draw_polyline(d, hex_pts, 8 * s, closed=True)
    # Diagonal stress fault line
    draw_line(d, (cx - 115 * s, cy + 85 * s), (cx + 115 * s, cy - 85 * s), 7 * s)
    # Upper-left 4 surviving invariants (solid locked nodes)
    for px, py in ((cx - 64 * s, cy - 54 * s), (cx - 22 * s, cy - 82 * s), (cx - 82 * s, cy - 6 * s), (cx - 34 * s, cy - 22 * s)):
        draw_node(d, (px, py), 9.5 * s, filled=True)
    # Lower-right 4 broken claims (hollow / crossed nodes)
    for px, py in ((cx + 34 * s, cy + 22 * s), (cx + 82 * s, cy + 6 * s), (cx + 22 * s, cy + 82 * s), (cx + 64 * s, cy + 54 * s)):
        draw_node(d, (px, py), 10.5 * s, filled=False, stroke_w=5 * s)


def ch31_emblem(ov, cx, cy, s):
    """Ch 31: The bounded active core is false — Unbounded dependency cone widening behind the ant frontier (A ~ onset^0.541)."""
    d = ImageDraw.Draw(ov)
    # Ant frontier tip at top-right; widening dependency cone stretching infinitely back to bottom-left
    tip = (cx + 126 * s, cy - 112 * s)
    c_top = (cx - 146 * s, cy - 12 * s)
    c_bot = (cx - 36 * s, cy + 146 * s)
    draw_line(d, tip, c_top, 7.5 * s)
    draw_line(d, tip, c_bot, 7.5 * s)
    # Hypothesized false bounded-core cutoff (dashed arc with X showing dependency reaches past it)
    r_false = 128 * s
    d.arc([tip[0] - r_false, tip[1] - r_false, tip[0] + r_false, tip[1] + r_false], start=105, end=190, fill=INK, width=int(5.5 * s))
    # Deep dependency rays reaching far past the false cutoff
    for t in (0.28, 0.52, 0.76):
        bx = c_top[0] * (1 - t) + c_bot[0] * t
        by = c_top[1] * (1 - t) + c_bot[1] * t
        draw_dashed_line(d, tip, (bx, by), 4.5 * s, 11 * s, 7 * s)
        draw_node(d, (bx, by), 8 * s, filled=True)
    draw_node(d, tip, 13 * s, filled=True)
    draw_arrow(d, tip, (tip[0] + 34 * s, tip[1] - 34 * s), 8 * s, 21 * s)


def ch32_emblem(ov, cx, cy, s):
    """Ch 32: The lag, the threshold sweep, and the certificate's rate — Torus corridor sweep sigmoid threshold & 21-period certificate check."""
    d = ImageDraw.Draw(ov)
    # Frame representing corridor width m on horizontal axis vs highway formation probability 0 -> 1
    x0, y0 = cx - 140 * s, cy + 114 * s
    x1, y1 = cx + 144 * s, cy - 114 * s
    draw_line(d, (x0, y0), (x1, y0), 7 * s)
    draw_line(d, (x0, y1), (x1, y1), 4 * s)  # p = 1.0 ceiling line
    # Proved 10.0-cell hard vertical lower bound + 19-cell six-pair detector midpoint
    x_bound = x0 + 82 * s
    x_mid = x0 + 152 * s
    draw_line(d, (x_bound, y0 + 14 * s), (x_bound, y1 - 14 * s), 6 * s)
    draw_dashed_line(d, (x_mid, y0), (x_mid, y1), 4.5 * s, 10 * s, 8 * s)
    # Sigmoid transition curve rising from 0 (after x_bound) to 1
    sig_pts = []
    for i in range(40):
        t = i / 39.0
        px = x0 + t * (x1 - x0)
        z = (px - x_mid) / (22.0 * s)
        val = 1.0 / (1.0 + math.exp(-z)) if px >= x_bound - 10 * s else 0.0
        py = y0 - val * (y0 - y1)
        sig_pts.append((px, py))
    draw_polyline(d, sig_pts, 8.5 * s)
    draw_node(d, (x_mid, (y0 + y1) / 2), 10 * s, filled=False, stroke_w=6 * s)
    draw_node(d, (x_bound, y0), 9 * s, filled=True)


def ch33_emblem(ov, cx, cy, s):
    """Ch 33: Yesterday's findings under today's conditions — Byte-for-byte replication balance / twin overlapping verification rings + 4x4 exhaustive grid."""
    d = ImageDraw.Draw(ov)
    # Two interlocking verification circles (Day 1 vs Day 2 hardware re-run) centered on an exact 4x4 population grid
    r = 104 * s
    off = 48 * s
    d.ellipse([cx - off - r, cy - r, cx - off + r, cy + r], outline=INK, width=int(7 * s))
    d.ellipse([cx + off - r, cy - r, cx + off + r, cy + r], outline=INK, width=int(7 * s))
    # Central exact 4x4 population grid (65,536 configurations) in the intersection lens
    g = 48 * s
    d.rectangle([cx - g, cy - g, cx + g, cy + g], fill=PAPER_RGBA, outline=INK, width=int(6 * s))
    step = (2 * g) / 4.0
    for k in (1, 2, 3):
        p = -g + k * step
        draw_line(d, (cx + p, cy - g), (cx + p, cy + g), 3.5 * s)
        draw_line(d, (cx - g, cy + p), (cx + g, cy + p), 3.5 * s)
    # Exact match center seal
    draw_node(d, (cx, cy), 9 * s, filled=True)


def ch34_emblem(ov, cx, cy, s):
    """Ch 34: Open problems — Unclosed precision compass ring with measured gap & target coordinate crosshairs."""
    d = ImageDraw.Draw(ov)
    r = 138 * s
    # Open arc leaving a deliberate 65-degree unclosed frontier gap at top-right
    d.arc([cx - r, cy - r, cx + r, cy + r], start=20, end=305, fill=INK, width=int(8.5 * s))
    # End-cap terminals on the open gap
    for deg in (20, 305):
        rad = math.radians(deg)
        px, py = cx + r * math.cos(rad), cy + r * math.sin(rad)
        draw_node(d, (px, py), 11 * s, filled=False, stroke_w=6 * s)
    # Target frontier crosshairs pointing through the open gap
    draw_dashed_line(d, (cx - 86 * s, cy), (cx + 86 * s, cy), 4.5 * s, 10 * s, 8 * s)
    draw_dashed_line(d, (cx, cy - 86 * s), (cx, cy + 86 * s), 4.5 * s, 10 * s, 8 * s)
    draw_node(d, (cx, cy), 10 * s, filled=True)
    gap_rad = math.radians(-27.5)
    draw_arrow(d, (cx, cy), (cx + 154 * s * math.cos(gap_rad), cy + 154 * s * math.sin(gap_rad)), 7.5 * s, 22 * s)


def ch35_emblem(ov, cx, cy, s):
    """Ch 35: Corrections — Falsified dashed trajectory struck & superseded by verified solid trajectory (Claim -> Refuted -> Replaced)."""
    d = ImageDraw.Draw(ov)
    p_origin = (cx - 138 * s, cy + 24 * s)
    # Old refuted claim path curving upward (dashed + clean strike mark)
    old_pts = [p_origin, (cx - 42 * s, cy - 86 * s), (cx + 108 * s, cy - 86 * s)]
    for i in range(len(old_pts) - 1):
        draw_dashed_line(d, old_pts[i], old_pts[i + 1], 6 * s, 12 * s, 9 * s)
    draw_cross_mark(d, (cx + 36 * s, cy - 86 * s), 18 * s, 7 * s)
    # Verified replacement trajectory holding level/true on measured data
    new_pts = [p_origin, (cx - 24 * s, cy + 24 * s), (cx + 42 * s, cy + 78 * s), (cx + 142 * s, cy + 78 * s)]
    draw_polyline(d, new_pts[:-1], 8.5 * s)
    draw_arrow(d, new_pts[-2], new_pts[-1], 8.5 * s, 23 * s)
    draw_node(d, p_origin, 11 * s, filled=True)
    draw_node(d, new_pts[1], 9 * s, filled=False, stroke_w=5.5 * s)
    draw_node(d, new_pts[2], 9 * s, filled=True)


def ch36_emblem(ov, cx, cy, s):
    """Ch 36: Reproduction, and the record — Provenance ledger seal: deterministic hash tree & three-check verification triad."""
    d = ImageDraw.Draw(ov)
    # Outer circular archive ledger ring
    r = 142 * s
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=INK, width=int(7.5 * s))
    # Inner equilateral triangle connecting the 3 primary checker reproduction gates (Gate truth tables, NAND chain, 104-phase read set)
    r_tri = 88 * s
    t_pts = []
    for k in range(3):
        ang = -math.pi / 2 + k * (2 * math.pi / 3)
        t_pts.append((cx + r_tri * math.cos(ang), cy + r_tri * math.sin(ang)))
    draw_polyline(d, t_pts, 7 * s, closed=True)
    # Spokes to central SHA/archive root node
    for pt in t_pts:
        draw_line(d, (cx, cy), pt, 5 * s)
        draw_node(d, pt, 13 * s, filled=False, stroke_w=6.5 * s)
        draw_node(d, pt, 5 * s, filled=True)
    draw_node(d, (cx, cy), 15 * s, filled=True)


def ch37_emblem(ov, cx, cy, s):
    """Ch 37: The controller, and the chain that runs — one hot phase on an eight-node ring, and a write outside it."""
    d = ImageDraw.Draw(ov)
    r = 122 * s
    pts = []
    for k in range(8):
        ang = -math.pi / 2 + k * (2 * math.pi / 8)
        pts.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=INK, width=int(6 * s))
    for k, p in enumerate(pts):
        if k == 1:
            draw_node(d, p, 15 * s, filled=True)
        else:
            draw_node(d, p, 9.5 * s, filled=False, stroke_w=5 * s)
    # the tape: a line of five cells entering from the left, ticks below it
    x0 = cx - r - 118 * s
    x1 = cx - r
    draw_line(d, (x0, cy), (x1, cy), 6 * s)
    for k in range(5):
        tx = x0 + k * 18 * s
        draw_line(d, (tx, cy), (tx, cy + 18 * s), 5 * s)
    # the arm: from the one hot phase, out and down, writing two cells
    hx, hy = pts[1]
    ax = cx + 182 * s
    draw_line(d, (hx, hy), (ax, hy), 7 * s)
    draw_line(d, (ax, hy), (ax, hy + 94 * s), 7 * s)
    for k in range(2):
        bx = ax - 22 * s + k * 40 * s
        d.rectangle([bx, hy + 94 * s, bx + 26 * s, hy + 120 * s], outline=INK, width=int(6 * s))


def ch38_emblem(ov, cx, cy, s):
    """Ch 38: What this opens, and what it does not — one origin, three departures: opened, barred, unresolved."""
    d = ImageDraw.Draw(ov)
    ox, oy = cx - 78 * s, cy + 6 * s
    draw_node(d, (ox, oy), 17 * s, filled=True)
    draw_arrow(d, (ox + 22 * s, oy - 14 * s), (ox + 208 * s, oy - 98 * s), 7.5 * s, 26 * s)
    draw_line(d, (ox + 22 * s, oy), (ox + 204 * s, oy), 7.5 * s)
    draw_line(d, (ox + 204 * s, oy - 30 * s), (ox + 204 * s, oy + 30 * s), 7.5 * s)
    p1 = (ox + 186 * s, oy + 100 * s)
    draw_dashed_line(d, (ox + 22 * s, oy + 14 * s), p1, 6.5 * s, 12 * s, 9 * s)
    draw_node(d, (p1[0] + 18 * s, p1[1] + 9 * s), 14 * s, filled=False, stroke_w=6 * s)


CHAPTERS = [
    (1, "Cells, quiescence, update", ch01_emblem),
    (2, "Transmission states, ordinary and special, and why they exist", ch02_emblem),
    (3, "The growth rule: nine cases, confirmed twice", ch03_emblem),
    (4, "Colour count, and what a read costs", ch04_emblem),
    (5, "Dimension", ch05_emblem),
    (6, "What the substrate will not do", ch06_emblem),
    (7, "The rule, the ant, and the conventions", ch07_emblem),
    (8, "The drawn library", ch08_emblem),
    (9, "Chaining: the parity invariant, and the chain that computes", ch09_emblem),
    (10, "The column tape", ch10_emblem),
    (11, "The Cross gate, and the sideways tape that does not exist", ch11_emblem),
    (12, "The accumulator", ch12_emblem),
    (13, "The programmable fold", ch13_emblem),
    (14, "The ceiling", ch14_emblem),
    (15, "Many ants", ch15_emblem),
    (16, "The machine lifted: three dimensions", ch16_emblem),
    (17, "What a tape has to do", ch17_emblem),
    (18, "Encoding and reading", ch18_emblem),
    (19, "The destructive read, in tape terms", ch19_emblem),
    (20, "The highway as the one self-restoring tape", ch20_emblem),
    (21, "What the road needs, and what a visit costs it", ch21_emblem),
    (22, "The 29-state machine", ch22_emblem),
    (23, "The organ inventory, and the layer table", ch23_emblem),
    (24, "The arm, as printed and as reproduced", ch24_emblem),
    (25, "The construction algorithm, printed in full", ch25_emblem),
    (26, "What the construction unit must do, and what is missing", ch26_emblem),
    (27, "The dataset and its family", ch27_emblem),
    (28, "The distribution, and the prelude that is real and useless", ch28_emblem),
    (29, "The slope wave, and the infinite cloud", ch29_emblem),
    (30, "The extra battery, and what broke", ch30_emblem),
    (31, "The bounded active core is false", ch31_emblem),
    (32, "The lag, the threshold sweep, and the certificate's rate", ch32_emblem),
    (33, "Yesterday's findings under today's conditions", ch33_emblem),
    (34, "Open problems", ch34_emblem),
    (35, "Corrections", ch35_emblem),
    (36, "Reproduction, and the record", ch36_emblem),
    (37, "The controller, and the chain that runs", ch37_emblem),
    (38, "What this opens, and what it does not", ch38_emblem),
]


def save_logo(overlay: Image.Image, base_bg: Image.Image, png_path: Path, jpg_path: Path) -> Image.Image:
    overlay_1x = overlay.resize((WIDTH, HEIGHT), Image.Resampling.LANCZOS)
    comp = base_bg.copy()
    comp.paste(overlay_1x, (0, 0), overlay_1x)
    comp.save(jpg_path, quality=95, subsampling=0)
    comp.save(png_path)
    return comp


def main() -> None:
    repo_root = Path(__file__).resolve().parent.parent
    assets_dir = repo_root / "assets"
    logos_dir = assets_dir / "logos"
    chapters_dir = assets_dir / "chapters"
    logos_dir.mkdir(parents=True, exist_ok=True)
    chapters_dir.mkdir(parents=True, exist_ok=True)

    base_bg = create_studio_background(WIDTH, HEIGHT, seed=104)

    print(f"[*] Building 7 core project logos + promoting Concept 03 as main repo logo...")
    for cid, title, fn in MAIN_CONCEPTS:
        ov = Image.new("RGBA", (W_S, H_S), (0, 0, 0, 0))
        fn(ov, EMBLEM_CX * SCALE, EMBLEM_CY * SCALE, SCALE)
        render_project_typography(ImageDraw.Draw(ov), scale=SCALE)
        comp = save_logo(ov, base_bg, logos_dir / f"{cid}.png", logos_dir / f"{cid}.jpg")

        if cid == "wvns_logo_03_von_neumann_confluent":
            for stem in ("logo", "where_von_neumann_stopped_logo"):
                comp.save(assets_dir / f"{stem}.jpg", quality=98, subsampling=0)
                comp.save(assets_dir / f"{stem}.png")
            print("    -> Promoted Von Neumann's 29-State Confluent & Missing CU to assets/logo.{png,jpg}")

    print(f"[*] Building {len(CHAPTERS)} chapter-specific logos in {chapters_dir}...")
    for ch_num, ch_title, fn in CHAPTERS:
        ov = Image.new("RGBA", (W_S, H_S), (0, 0, 0, 0))
        fn(ov, EMBLEM_CX * SCALE, EMBLEM_CY * SCALE, SCALE)
        render_chapter_typography(ImageDraw.Draw(ov), ch_num, ch_title, scale=SCALE)
        slug = f"ch{ch_num:02d}"
        save_logo(ov, base_bg, chapters_dir / f"{slug}.png", chapters_dir / f"{slug}.jpg")
        print(f"    [{ch_num:02d}/{len(CHAPTERS)}] {slug}.jpg — {ch_title}")

    print(f"[+] Complete: main repo logo + 7 project logos + {len(CHAPTERS)} chapter logos generated.")


if __name__ == "__main__":
    main()
