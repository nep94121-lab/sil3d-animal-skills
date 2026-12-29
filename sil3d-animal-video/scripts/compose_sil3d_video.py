"""Sil 3D 2D overlay compositor: 2x-supersampled semantic callout pills + 5 vector 2D primitives
(arrow, red_x, callout_badge, caliper, zoom_ring) + karaoke captions + FFmpeg H.264 encode.

Usage:
  # Preview Vietnamese/Unicode typography & 2D overlays before encoding:
  python compose_sil3d_video.py --storyboard sb.json --timings timings.json --font BeVietnamPro-ExtraBold.ttf --preview-typo typo_preview.png

  # Full encode:
  python compose_sil3d_video.py --storyboard sb.json --timings timings.json --frames-dir frames/ --audio master_audio.wav --font BeVietnamPro-ExtraBold.ttf --output final.mp4
"""

from __future__ import annotations

import argparse
import json
import math
import os
import subprocess
from typing import Any, Dict, List, Optional, Sequence, Tuple

from PIL import Image, ImageDraw, ImageFont


INK_HEX = "#140703"

PILL_STYLE_PRESETS: Dict[str, Dict[str, str]] = {
    "default":   {"bg_hex": "#FEF2CF", "border_hex": "#080100", "text_hex": "#0E3334"},
    "cream":     {"bg_hex": "#FEF2CF", "border_hex": "#080100", "text_hex": "#0E3334"},
    "danger":    {"bg_hex": "#FDE1DD", "border_hex": "#B8221D", "text_hex": "#8C1612"},
    "solution":  {"bg_hex": "#FFF0B8", "border_hex": "#080100", "text_hex": "#0E3334"},
    "curiosity": {"bg_hex": "#EFE2FF", "border_hex": "#3A1966", "text_hex": "#3A1966"},
}


def hex_rgba(hex_color: str, alpha: int = 255) -> Tuple[int, int, int, int]:
    h = hex_color.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), max(0, min(255, int(alpha))))


def spring_scale(progress: float, start_scale: float = 0.75, overshoot: float = 1.04) -> float:
    """Snappy Sil 3D pop-in curve (start_scale -> overshoot -> 1.0)."""
    if progress <= 0.0:
        return start_scale
    if progress >= 1.0:
        return 1.0
    if progress < 0.65:
        u = progress / 0.65
        return start_scale + (overshoot - start_scale) * (1.0 - (1.0 - u) ** 2)
    u = (progress - 0.65) / 0.35
    return overshoot - (overshoot - 1.0) * u


def _resolve_xy(xy: Sequence[float], width: int, height: int) -> Tuple[float, float]:
    """Accept either pixel coordinates [x, y] or normalized [0..1, 0..1] coordinates."""
    x, y = float(xy[0]), float(xy[1])
    if 0.0 <= x <= 1.0 and 0.0 <= y <= 1.0:
        return x * width, y * height
    return x, y


def _resolve_scalar(val: float, ref_dim: int) -> float:
    v = float(val)
    if 0.0 <= v <= 1.0:
        return v * ref_dim
    return v


def _overlay_envelope(spec: Dict[str, Any], t_s: float, enter_s: float = 0.20, leave_s: float = 0.14) -> Optional[Tuple[float, float]]:
    """Return (enter_progress, alpha) if overlay is active at t_s, else None."""
    t0 = float(spec.get("start_s", 0.0))
    t1 = float(spec.get("end_s", 1e9))
    if t_s < t0 or t_s > t1:
        return None
    enter = min(1.0, max(0.0, (t_s - t0) / max(1e-4, enter_s)))
    leave = min(1.0, max(0.0, (t1 - t_s) / max(1e-4, leave_s)))
    alpha = min(enter * 1.6, leave, 1.0)
    if alpha <= 0.01:
        return None
    return enter, alpha


def _draw_mini_tag(
    base: Image.Image,
    text: str,
    center_xy: Tuple[float, float],
    font_path: str,
    font_size: int = 30,
    bg_hex: str = "#FEF2CF",
    text_hex: str = "#0E3334",
    border_hex: str = INK_HEX,
    alpha: float = 1.0,
    scale: float = 1.0,
) -> None:
    if not text or alpha <= 0.01:
        return
    ss = 2
    f_ss = ImageFont.truetype(font_path, max(12, int(round(font_size * ss))))
    tmp = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    bb = tmp.textbbox((0, 0), text, font=f_ss)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    pad_x, pad_y = 18 * ss, 10 * ss
    border = 4 * ss
    cw = tw + pad_x * 2 + border * 4
    ch = th + pad_y * 2 + border * 4
    canvas = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    d = ImageDraw.Draw(canvas)
    x0, y0 = border * 2, border * 2
    x1, y1 = cw - border * 2, ch - border * 2
    d.rounded_rectangle(
        [x0, y0, x1, y1],
        radius=16 * ss,
        fill=hex_rgba(bg_hex, int(255 * alpha)),
        outline=hex_rgba(border_hex, int(255 * alpha)),
        width=border,
    )
    tx = (cw - tw) // 2 - bb[0]
    ty = (ch - th) // 2 - bb[1]
    d.text((tx, ty), text, font=f_ss, fill=hex_rgba(text_hex, int(255 * alpha)))

    out_w = max(1, int(round((cw / ss) * scale)))
    out_h = max(1, int(round((ch / ss) * scale)))
    tag = canvas.resize((out_w, out_h), Image.Resampling.LANCZOS)
    px = int(round(center_xy[0] - out_w / 2.0))
    py = int(round(center_xy[1] - out_h / 2.0))
    px = max(12, min(base.width - out_w - 12, px))
    py = max(12, min(base.height - out_h - 12, py))
    base.alpha_composite(tag, (px, py))


def draw_callout_pill(
    base: Image.Image,
    text: str,
    cfg: Dict,
    font: ImageFont.FreeTypeFont,
    scale: float = 1.0,
    alpha: float = 1.0,
    style: Optional[str] = None,
    overrides: Optional[Dict[str, str]] = None,
) -> None:
    if not text or alpha <= 0.01:
        return
    eff_cfg = dict(cfg)
    if style and style in PILL_STYLE_PRESETS:
        eff_cfg.update(PILL_STYLE_PRESETS[style])
    if overrides:
        for k in ("bg_hex", "border_hex", "text_hex"):
            if overrides.get(k):
                eff_cfg[k] = overrides[k]

    ss = 2  # 2x supersampling for razor-sharp rounded corners & Vietnamese diacritics
    w_pad = 36 * ss
    h_px = int(eff_cfg.get("height_px", 92)) * ss
    radius = int(eff_cfg.get("radius_px", 24)) * ss
    border = int(eff_cfg.get("border_px", 5)) * ss

    f_ss = ImageFont.truetype(font.path, font.size * ss)
    tmp_draw = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    bbox = tmp_draw.textbbox((0, 0), text, font=f_ss)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    pw = max(240 * ss, tw + w_pad * 2)
    canvas = Image.new("RGBA", (pw + border * 4, h_px + border * 4), (0, 0, 0, 0))
    d = ImageDraw.Draw(canvas)
    x0, y0 = border * 2, border * 2
    x1, y1 = x0 + pw, y0 + h_px
    d.rounded_rectangle(
        [x0, y0, x1, y1],
        radius=radius,
        fill=hex_rgba(eff_cfg.get("bg_hex", "#FEF2CF"), int(255 * alpha)),
        outline=hex_rgba(eff_cfg.get("border_hex", "#080100"), int(255 * alpha)),
        width=border,
    )
    tx = (canvas.width - tw) // 2 - bbox[0]
    ty = (canvas.height - th) // 2 - bbox[1]
    d.text((tx, ty), text, font=f_ss, fill=hex_rgba(eff_cfg.get("text_hex", "#0E3334"), int(255 * alpha)))

    tw_out = max(1, int(round((canvas.width / ss) * scale)))
    th_out = max(1, int(round((canvas.height / ss) * scale)))
    pill = canvas.resize((tw_out, th_out), Image.Resampling.LANCZOS)
    y_top = int(eff_cfg.get("y_top_px", 234))
    cx = base.width // 2
    cy = y_top + int(eff_cfg.get("height_px", 92)) // 2
    base.alpha_composite(pill, (cx - tw_out // 2, cy - th_out // 2))


def draw_overlay_arrow(base: Image.Image, spec: Dict[str, Any], t_s: float, font_path: str) -> None:
    """Primitive 1: Outlined vector pointer arrow with animated draw-in and optional label."""
    env = _overlay_envelope(spec, t_s, enter_s=0.22)
    if env is None:
        return
    enter, alpha = env
    p0 = _resolve_xy(spec["from_xy"], base.width, base.height)
    p1 = _resolve_xy(spec["to_xy"], base.width, base.height)
    color_hex = spec.get("color_hex", "#E0342A")
    width_px = float(spec.get("width_px", 12))
    curve_px = float(spec.get("curve_px", 0.0))

    # Ease-out draw progress from p0 -> p1
    u_draw = 1.0 - (1.0 - enter) ** 2
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    dist = math.hypot(dx, dy)
    if dist < 4.0:
        return
    ux, uy = dx / dist, dy / dist
    nx, ny = -uy, ux

    # Quadratic Bezier points along shaft
    ctrl = ((p0[0] + p1[0]) * 0.5 + nx * curve_px, (p0[1] + p1[1]) * 0.5 + ny * curve_px)
    n_seg = 24
    pts: List[Tuple[float, float]] = []
    max_t = max(0.08, u_draw)
    for k in range(n_seg + 1):
        tt = (k / float(n_seg)) * max_t
        omt = 1.0 - tt
        px = omt * omt * p0[0] + 2 * omt * tt * ctrl[0] + tt * tt * p1[0]
        py = omt * omt * p0[1] + 2 * omt * tt * ctrl[1] + tt * tt * p1[1]
        pts.append((px, py))

    tip = pts[-1]
    prev = pts[-2]
    tdx, tdy = tip[0] - prev[0], tip[1] - prev[1]
    tlen = math.hypot(tdx, tdy) + 1e-6
    tux, tuy = tdx / tlen, tdy / tlen
    tnx, tny = -tuy, tux

    head_len = max(26.0, width_px * 2.5) * spring_scale(min(1.0, enter * 1.2), 0.55, 1.12)
    head_half_w = max(17.0, width_px * 1.65) * spring_scale(min(1.0, enter * 1.2), 0.55, 1.12)
    base_pt = (tip[0] - tux * head_len * 0.82, tip[1] - tuy * head_len * 0.82)
    left_pt = (base_pt[0] + tnx * head_half_w, base_pt[1] + tny * head_half_w)
    right_pt = (base_pt[0] - tnx * head_half_w, base_pt[1] - tny * head_half_w)

    # Bounding box for local 2x-supersampled crop
    all_x = [p[0] for p in pts] + [tip[0], left_pt[0], right_pt[0]]
    all_y = [p[1] for p in pts] + [tip[1], left_pt[1], right_pt[1]]
    pad = int(width_px * 3 + 24)
    bx0 = max(0, int(math.floor(min(all_x))) - pad)
    by0 = max(0, int(math.floor(min(all_y))) - pad)
    bx1 = min(base.width, int(math.ceil(max(all_x))) + pad)
    by1 = min(base.height, int(math.ceil(max(all_y))) + pad)
    if bx1 <= bx0 or by1 <= by0:
        return

    ss = 2
    cw, ch = (bx1 - bx0) * ss, (by1 - by0) * ss
    layer = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)

    def to_local(pt: Tuple[float, float]) -> Tuple[float, float]:
        return ((pt[0] - bx0) * ss, (pt[1] - by0) * ss)

    # Trim shaft slightly before arrowhead tip so tip stays crisp
    shaft_pts = [to_local(p) for p in pts[:-2]] + [to_local(base_pt)]
    tri_pts = [to_local(tip), to_local(left_pt), to_local(right_pt)]
    ink_w = int(round((width_px + 10.0) * ss))
    white_w = int(round((width_px + 4.0) * ss))
    fill_w = int(round(width_px * ss))

    # Outer dark ink stroke + white pop rim + colored arrow shaft & head
    def _stroke_polyline(col, w_px):
        if len(shaft_pts) >= 2:
            d.line(shaft_pts, fill=col, width=w_px, joint="curve")
        r = w_px * 0.5
        d.ellipse([shaft_pts[0][0] - r, shaft_pts[0][1] - r, shaft_pts[0][0] + r, shaft_pts[0][1] + r], fill=col)

    def _draw_head_expanded(col, expand_px: float):
        e_tip = (tip[0] + tux * expand_px * 1.4, tip[1] + tuy * expand_px * 1.4)
        e_l = (left_pt[0] - tux * expand_px * 0.7 + tnx * expand_px * 1.2, left_pt[1] - tuy * expand_px * 0.7 + tny * expand_px * 1.2)
        e_r = (right_pt[0] - tux * expand_px * 0.7 - tnx * expand_px * 1.2, right_pt[1] - tuy * expand_px * 0.7 - tny * expand_px * 1.2)
        d.polygon([to_local(e_tip), to_local(e_l), to_local(e_r)], fill=col)

    a_int = int(255 * alpha)
    _stroke_polyline(hex_rgba(INK_HEX, a_int), ink_w)
    _draw_head_expanded(hex_rgba(INK_HEX, a_int), 5.5)
    _stroke_polyline(hex_rgba("#FFFFFF", a_int), white_w)
    _draw_head_expanded(hex_rgba("#FFFFFF", a_int), 2.5)
    _stroke_polyline(hex_rgba(color_hex, a_int), fill_w)
    d.polygon(tri_pts, fill=hex_rgba(color_hex, a_int))

    out_im = layer.resize((bx1 - bx0, by1 - by0), Image.Resampling.LANCZOS)
    base.alpha_composite(out_im, (bx0, by0))

    label = spec.get("label")
    if label:
        lbl_xy = (p0[0] - ux * 18.0, p0[1] - uy * 18.0 - 30.0)
        _draw_mini_tag(
            base,
            str(label),
            lbl_xy,
            font_path=font_path,
            font_size=int(spec.get("label_size_px", 28)),
            bg_hex=spec.get("label_bg_hex", "#FEF2CF"),
            text_hex=spec.get("label_text_hex", "#0E3334"),
            alpha=alpha,
            scale=spring_scale(enter, 0.8, 1.05),
        )


def draw_overlay_red_x(base: Image.Image, spec: Dict[str, Any], t_s: float) -> None:
    """Primitive 2: Bold rounded red X stamp with white sticker border + dark ink outline & snappy bounce."""
    env = _overlay_envelope(spec, t_s, enter_s=0.22)
    if env is None:
        return
    enter, alpha = env
    cx, cy = _resolve_xy(spec["center_xy"], base.width, base.height)
    size_px = float(spec.get("size_px", 160))
    color_hex = spec.get("color_hex", "#E0342A")
    sc = spring_scale(enter, start_scale=0.35, overshoot=1.26)

    ss = 2
    box = int(math.ceil(size_px * 1.45)) * ss
    layer = Image.new("RGBA", (box, box), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    mid = box * 0.5
    arm = size_px * 0.38 * ss
    a_int = int(255 * alpha)

    bar_w = max(14, int(round(size_px * 0.17 * ss)))
    white_w = bar_w + 14 * ss
    ink_w = white_w + 10 * ss

    def _draw_x_stroke(col, w_px):
        r = w_px * 0.5
        for sgn in (1.0, -1.0):
            x0, y0 = mid - arm, mid - arm * sgn
            x1, y1 = mid + arm, mid + arm * sgn
            d.line([(x0, y0), (x1, y1)], fill=col, width=w_px)
            d.ellipse([x0 - r, y0 - r, x0 + r, y0 + r], fill=col)
            d.ellipse([x1 - r, y1 - r, x1 + r, y1 + r], fill=col)

    _draw_x_stroke(hex_rgba(INK_HEX, a_int), ink_w)
    _draw_x_stroke(hex_rgba("#FFFFFF", a_int), white_w)
    _draw_x_stroke(hex_rgba(color_hex, a_int), bar_w)

    out_dim = max(4, int(round((box / ss) * sc)))
    stamp = layer.resize((out_dim, out_dim), Image.Resampling.LANCZOS)
    base.alpha_composite(stamp, (int(round(cx - out_dim / 2.0)), int(round(cy - out_dim / 2.0))))


def draw_overlay_callout_badge(base: Image.Image, spec: Dict[str, Any], t_s: float, font_path: str) -> None:
    """Primitive 3: Numbered circular callout badge (cream/yellow fill + dark ink outline)."""
    env = _overlay_envelope(spec, t_s, enter_s=0.18)
    if env is None:
        return
    enter, alpha = env
    cx, cy = _resolve_xy(spec["center_xy"], base.width, base.height)
    txt = str(spec.get("number", spec.get("text", "1")))
    radius_px = float(spec.get("radius_px", 34))
    bg_hex = spec.get("bg_hex", "#FFF0B8")
    text_hex = spec.get("text_hex", INK_HEX)
    border_hex = spec.get("border_hex", INK_HEX)
    sc = spring_scale(enter, start_scale=0.55, overshoot=1.18)

    ss = 2
    pad = 12 * ss
    diam = int(round(radius_px * 2 * ss))
    dim = diam + pad * 2
    layer = Image.new("RGBA", (dim, dim), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    a_int = int(255 * alpha)
    b_w = max(4, int(round(4.5 * ss)))

    # Subtle white halo outside dark ink ring so badge pops on dark/busy backgrounds
    d.ellipse([pad - 3 * ss, pad - 3 * ss, pad + diam + 3 * ss, pad + diam + 3 * ss], fill=hex_rgba("#FFFFFF", int(210 * alpha)))
    d.ellipse(
        [pad, pad, pad + diam, pad + diam],
        fill=hex_rgba(bg_hex, a_int),
        outline=hex_rgba(border_hex, a_int),
        width=b_w,
    )
    f_size = int(round(radius_px * (1.15 if len(txt) <= 2 else 0.78) * ss))
    f_ss = ImageFont.truetype(font_path, max(16, f_size))
    bb = d.textbbox((0, 0), txt, font=f_ss)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    d.text(((dim - tw) // 2 - bb[0], (dim - th) // 2 - bb[1]), txt, font=f_ss, fill=hex_rgba(text_hex, a_int))

    out_dim = max(4, int(round((dim / ss) * sc)))
    badge = layer.resize((out_dim, out_dim), Image.Resampling.LANCZOS)
    base.alpha_composite(badge, (int(round(cx - out_dim / 2.0)), int(round(cy - out_dim / 2.0))))

    if spec.get("label"):
        _draw_mini_tag(
            base,
            str(spec["label"]),
            (cx, cy + radius_px + 32.0),
            font_path=font_path,
            font_size=26,
            bg_hex=bg_hex,
            text_hex=text_hex,
            alpha=alpha,
            scale=sc,
        )


def draw_overlay_caliper(base: Image.Image, spec: Dict[str, Any], t_s: float, font_path: str) -> None:
    """Primitive 4: Vertical height comparison bracket/ruler with cream measurement tag."""
    env = _overlay_envelope(spec, t_s, enter_s=0.25)
    if env is None:
        return
    enter, alpha = env
    x = _resolve_scalar(spec["x"], base.width)
    y_top = _resolve_scalar(spec["y_top"], base.height)
    y_bot = _resolve_scalar(spec["y_bot"], base.height)
    if y_bot < y_top:
        y_top, y_bot = y_bot, y_top
    color_hex = spec.get("color_hex", INK_HEX)
    tag_bg = spec.get("tag_bg_hex", "#FEF2CF")
    tag_txt = spec.get("tag_text_hex", "#0E3334")
    side = str(spec.get("side", "right")).lower()

    # Animate outward expansion from vertical center
    u = 1.0 - (1.0 - enter) ** 2
    y_mid = (y_top + y_bot) * 0.5
    half_h = max(8.0, (y_bot - y_top) * 0.5 * u)
    yt = y_mid - half_h
    yb = y_mid + half_h

    tick_half = float(spec.get("tick_px", 24.0))
    pad = int(tick_half + 24)
    bx0 = max(0, int(math.floor(x)) - pad)
    bx1 = min(base.width, int(math.ceil(x)) + pad)
    by0 = max(0, int(math.floor(yt)) - 24)
    by1 = min(base.height, int(math.ceil(yb)) + 24)
    if bx1 <= bx0 or by1 <= by0:
        return

    ss = 2
    layer = Image.new("RGBA", ((bx1 - bx0) * ss, (by1 - by0) * ss), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    lx = (x - bx0) * ss
    lyt = (yt - by0) * ss
    lyb = (yb - by0) * ss
    th = tick_half * ss
    a_int = int(255 * alpha)
    white_col = hex_rgba("#FFFFFF", int(235 * alpha))
    ink_col = hex_rgba(color_hex, a_int)

    # Dashed vertical line + crisp top/bottom endcaps with white halo for visibility
    dash_px = 18 * ss
    gap_px = 10 * ss
    yy = lyt
    while yy < lyb:
        y_end = min(lyb, yy + dash_px)
        d.line([(lx, yy), (lx, y_end)], fill=white_col, width=11 * ss)
        d.line([(lx, yy), (lx, y_end)], fill=ink_col, width=6 * ss)
        yy += dash_px + gap_px

    for cap_y in (lyt, lyb):
        d.line([(lx - th, cap_y), (lx + th, cap_y)], fill=white_col, width=12 * ss)
        d.line([(lx - th, cap_y), (lx + th, cap_y)], fill=ink_col, width=6 * ss)

    # Small inward arrow heads at top and bottom caps
    ah = 11 * ss
    aw = 9 * ss
    for tri in (
        [(lx, lyt), (lx - aw, lyt + ah), (lx + aw, lyt + ah)],
        [(lx, lyb), (lx - aw, lyb - ah), (lx + aw, lyb - ah)],
    ):
        d.polygon(tri, fill=ink_col)

    out_im = layer.resize((bx1 - bx0, by1 - by0), Image.Resampling.LANCZOS)
    base.alpha_composite(out_im, (bx0, by0))

    label = spec.get("label")
    if label:
        offset_x = 115.0 if side != "left" else -115.0
        _draw_mini_tag(
            base,
            str(label),
            (x + offset_x, y_mid),
            font_path=font_path,
            font_size=int(spec.get("label_size_px", 30)),
            bg_hex=tag_bg,
            text_hex=tag_txt,
            border_hex=color_hex,
            alpha=alpha,
            scale=spring_scale(enter, 0.78, 1.06),
        )


def draw_overlay_zoom_ring(base: Image.Image, spec: Dict[str, Any], t_s: float, font_path: str) -> None:
    """Primitive 5: Pulsing coral/blue concentric highlight circle with optional leader & label."""
    env = _overlay_envelope(spec, t_s, enter_s=0.22)
    if env is None:
        return
    enter, alpha = env
    cx, cy = _resolve_xy(spec["center_xy"], base.width, base.height)
    radius_px = float(spec.get("radius_px", 85))
    color_hex = spec.get("color_hex", "#FF5A4E")
    t0 = float(spec.get("start_s", 0.0))
    sc = spring_scale(enter, start_scale=0.60, overshoot=1.10)

    # Continuous pulsing concentric ripple at 1.6 Hz
    phase = ((t_s - t0) * 1.6) % 1.0
    r_main = radius_px * sc
    r_pulse = r_main * (1.0 + 0.38 * phase)
    pulse_alpha = alpha * (1.0 - phase) * 0.85

    max_r = int(math.ceil(radius_px * 1.55)) + 20
    bx0 = max(0, int(math.floor(cx)) - max_r)
    by0 = max(0, int(math.floor(cy)) - max_r)
    bx1 = min(base.width, int(math.ceil(cx)) + max_r)
    by1 = min(base.height, int(math.ceil(cy)) + max_r)
    if bx1 <= bx0 or by1 <= by0:
        return

    ss = 2
    layer = Image.new("RGBA", ((bx1 - bx0) * ss, (by1 - by0) * ss), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    lcx, lcy = (cx - bx0) * ss, (cy - by0) * ss

    # Expanding outer ripple rings (dual staggered phase so ripple is always visible)
    for phase_off in (0.0, 0.5):
        ph = (phase + phase_off) % 1.0
        rp = r_main * (1.06 + 0.36 * ph) * ss
        p_alpha = alpha * (1.0 - ph) * 0.78
        if p_alpha > 0.05:
            d.ellipse(
                [lcx - rp, lcy - rp, lcx + rp, lcy + rp],
                outline=hex_rgba(color_hex, int(255 * p_alpha)),
                width=5 * ss,
            )

    # Main concentric highlight circle (symmetrically layered: outer dark ink -> white -> bold color -> inner dark ink)
    rm = r_main * ss
    d.ellipse([lcx - rm, lcy - rm, lcx + rm, lcy + rm], fill=hex_rgba(color_hex, int(24 * alpha)))
    ro_ink = rm + 5 * ss
    d.ellipse([lcx - ro_ink, lcy - ro_ink, lcx + ro_ink, lcy + ro_ink], outline=hex_rgba(INK_HEX, int(255 * alpha)), width=4 * ss)
    ro_w = rm + 2 * ss
    d.ellipse([lcx - ro_w, lcy - ro_w, lcx + ro_w, lcy + ro_w], outline=hex_rgba("#FFFFFF", int(255 * alpha)), width=4 * ss)
    d.ellipse([lcx - rm, lcy - rm, lcx + rm, lcy + rm], outline=hex_rgba(color_hex, int(255 * alpha)), width=7 * ss)
    ri_ink = max(4.0, rm - 7 * ss)
    d.ellipse([lcx - ri_ink, lcy - ri_ink, lcx + ri_ink, lcy + ri_ink], outline=hex_rgba(INK_HEX, int(220 * alpha)), width=2 * ss)

    out_im = layer.resize((bx1 - bx0, by1 - by0), Image.Resampling.LANCZOS)
    base.alpha_composite(out_im, (bx0, by0))

    label = spec.get("label")
    if label:
        if spec.get("leader_to_xy"):
            lxy = _resolve_xy(spec["leader_to_xy"], base.width, base.height)
        else:
            lxy = (cx, max(80.0, cy - r_main - 46.0))
        _draw_mini_tag(
            base,
            str(label),
            lxy,
            font_path=font_path,
            font_size=int(spec.get("label_size_px", 28)),
            bg_hex=spec.get("label_bg_hex", "#EFE2FF"),
            text_hex=spec.get("label_text_hex", "#3A1966"),
            border_hex=INK_HEX,
            alpha=alpha,
            scale=sc,
        )


def collect_overlays_2d(sb: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Collect optional 2D vector overlays from both top-level storyboard and per-shot arrays."""
    collected: List[Dict[str, Any]] = []
    for ov in sb.get("overlays_2d", []) or []:
        if isinstance(ov, dict):
            collected.append(dict(ov))
    for shot in sb.get("shots", []) or []:
        for ov in shot.get("overlays_2d", []) or []:
            if not isinstance(ov, dict):
                continue
            item = dict(ov)
            item.setdefault("start_s", shot.get("start_s", 0.0))
            item.setdefault("end_s", shot.get("end_s", 1e9))
            collected.append(item)
    return collected


def draw_overlays_2d(base: Image.Image, overlays: Sequence[Dict[str, Any]], t_s: float, font_path: str) -> None:
    """Render all active 2D Sil 3D graphic primitives at timestamp t_s."""
    for spec in overlays:
        otype = str(spec.get("type", "")).strip().lower()
        if otype == "arrow":
            draw_overlay_arrow(base, spec, t_s, font_path)
        elif otype == "red_x":
            draw_overlay_red_x(base, spec, t_s)
        elif otype == "callout_badge":
            draw_overlay_callout_badge(base, spec, t_s, font_path)
        elif otype == "caliper":
            draw_overlay_caliper(base, spec, t_s, font_path)
        elif otype == "zoom_ring":
            draw_overlay_zoom_ring(base, spec, t_s, font_path)


def draw_karaoke_caption(base: Image.Image, chunk: Dict, t_s: float, cfg: Dict, font: ImageFont.FreeTypeFont) -> None:
    words = chunk.get("words") or []
    if not words:
        words = [{"word": chunk["text"], "start_s": chunk["start_s"], "end_s": chunk["end_s"]}]
    ss = 2
    f_ss = ImageFont.truetype(font.path, font.size * ss)
    stroke = int(cfg.get("stroke_px", 7)) * ss
    fill_norm = hex_rgba(cfg.get("fill_hex", "#FFFBFA"))
    fill_active = hex_rgba(cfg.get("active_hex", "#FBDA70"))
    stroke_col = hex_rgba(cfg.get("stroke_hex", "#100909"))

    tmp = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    space_w = tmp.textbbox((0, 0), " ", font=f_ss)[2]
    widths = []
    max_h = 0
    for w in words:
        bb = tmp.textbbox((0, 0), w["word"], font=f_ss, stroke_width=stroke)
        widths.append(bb[2] - bb[0])
        max_h = max(max_h, bb[3] - bb[1])

    total_w = sum(widths) + space_w * max(0, len(words) - 1) + stroke * 4
    canvas = Image.new("RGBA", (total_w, max_h + stroke * 4), (0, 0, 0, 0))
    d = ImageDraw.Draw(canvas)
    x = stroke * 2
    y = stroke * 2
    for w, ww in zip(words, widths):
        active = w["start_s"] <= t_s <= w["end_s"] + 0.05
        d.text(
            (x, y),
            w["word"],
            font=f_ss,
            fill=fill_active if active else fill_norm,
            stroke_width=stroke,
            stroke_fill=stroke_col,
        )
        x += ww + space_w

    out_im = canvas.resize((canvas.width // ss, canvas.height // ss), Image.Resampling.LANCZOS)
    y_center = int(cfg.get("y_center_px", 1420))
    base.alpha_composite(out_im, (base.width // 2 - out_im.width // 2, y_center - out_im.height // 2))


def find_active_pill(shots, t_s: float) -> Optional[Dict]:
    for s in shots:
        pill = s.get("callout_pill")
        if not pill or not pill.get("text"):
            continue
        p0 = float(pill.get("start_s", s["start_s"]))
        p1 = float(pill.get("end_s", s["end_s"]))
        if p0 <= t_s <= p1:
            enter = min(1.0, (t_s - p0) / 0.18)
            leave = min(1.0, (p1 - t_s) / 0.14)
            return {
                "text": pill["text"],
                "style": pill.get("style"),
                "overrides": {k: pill[k] for k in ("bg_hex", "border_hex", "text_hex") if k in pill},
                "scale": spring_scale(enter),
                "alpha": min(enter * 1.4, leave, 1.0),
            }
    return None


def find_active_chunk(chunks, t_s: float) -> Optional[Dict]:
    for c in chunks:
        if c["start_s"] - 0.03 <= t_s <= c["end_s"] + 0.06:
            return c
    return None


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--storyboard", required=True)
    p.add_argument("--timings", required=True)
    p.add_argument("--font", required=True)
    p.add_argument("--frames-dir", default="")
    p.add_argument("--audio", default="")
    p.add_argument("--output", default="")
    p.add_argument("--preview-typo", default="")
    p.add_argument("--preview-time", type=float, default=1.0)
    args = p.parse_args()

    with open(args.storyboard, "r", encoding="utf-8") as f:
        sb = json.load(f)
    with open(args.timings, "r", encoding="utf-8") as f:
        timings = json.load(f)

    meta = sb["meta"]
    w, h, fps = int(meta["width"]), int(meta["height"]), int(meta["fps"])
    n_frames = int(meta["total_frames"])
    pill_cfg = sb.get("typography", {}).get("callout_pill", {})
    cap_cfg = sb.get("typography", {}).get("caption", {})
    overlays = collect_overlays_2d(sb)

    f_pill = ImageFont.truetype(args.font, int(pill_cfg.get("font_size_px", 44)))
    f_cap = ImageFont.truetype(args.font, int(cap_cfg.get("font_size_px", 72)))

    if args.preview_typo:
        preview = Image.new("RGBA", (w, h), hex_rgba("#A6A08D"))
        active_pill = find_active_pill(sb.get("shots", []), args.preview_time)
        if active_pill:
            draw_callout_pill(
                preview,
                active_pill["text"],
                pill_cfg,
                f_pill,
                scale=active_pill["scale"],
                alpha=active_pill["alpha"],
                style=active_pill.get("style"),
                overrides=active_pill.get("overrides"),
            )
        else:
            draw_callout_pill(preview, "1. Hai vùng ẩm • Độ ẩm 100%", pill_cfg, f_pill)
        if overlays:
            draw_overlays_2d(preview, overlays, args.preview_time, args.font)
        demo_chunk = find_active_chunk(timings.get("chunks", []), args.preview_time) or {
            "text": "đừng để ngạt thở!",
            "start_s": 0.0,
            "end_s": 2.0,
            "words": [
                {"word": "đừng", "start_s": 0.0, "end_s": 0.5},
                {"word": "để", "start_s": 0.5, "end_s": 1.0},
                {"word": "ngạt", "start_s": 1.0, "end_s": 1.5},
                {"word": "thở!", "start_s": 1.5, "end_s": 2.0},
            ],
        }
        draw_karaoke_caption(preview, demo_chunk, args.preview_time, cap_cfg, f_cap)
        os.makedirs(os.path.dirname(os.path.abspath(args.preview_typo)), exist_ok=True)
        preview.convert("RGB").save(args.preview_typo)
        print("TYPO_PREVIEW_OK:", args.preview_typo)
        if not args.output:
            return

    os.makedirs(os.path.dirname(os.path.abspath(args.output)), exist_ok=True)
    cmd = [
        "ffmpeg", "-y",
        "-f", "rawvideo", "-vcodec", "rawvideo",
        "-s", f"{w}x{h}", "-pix_fmt", "rgb24", "-r", str(fps), "-i", "-",
        "-i", args.audio,
        "-c:v", "libx264", "-profile:v", "high", "-preset", "medium", "-crf", "18",
        "-pix_fmt", "yuv420p", "-movflags", "+faststart",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
        "-shortest",
        args.output,
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    assert proc.stdin is not None

    chunks = timings.get("chunks", [])
    shots = sb.get("shots", [])
    for idx in range(1, n_frames + 1):
        fp = os.path.join(args.frames_dir, f"frame_{idx:04d}.png")
        im = Image.open(fp).convert("RGBA")
        t_s = (idx - 1) / fps
        if overlays:
            draw_overlays_2d(im, overlays, t_s, args.font)
        pill = find_active_pill(shots, t_s)
        if pill:
            draw_callout_pill(
                im,
                pill["text"],
                pill_cfg,
                f_pill,
                scale=pill["scale"],
                alpha=pill["alpha"],
                style=pill.get("style"),
                overrides=pill.get("overrides"),
            )
        chunk = find_active_chunk(chunks, t_s)
        if chunk:
            draw_karaoke_caption(im, chunk, t_s, cap_cfg, f_cap)
        proc.stdin.write(im.convert("RGB").tobytes())

    proc.stdin.close()
    rc = proc.wait()
    if rc != 0:
        raise RuntimeError(f"FFmpeg encode failed with code {rc}")
    print("VIDEO_ENCODED:", args.output, "BYTES:", os.path.getsize(args.output))


if __name__ == "__main__":
    main()
