# -*- coding: utf-8 -*-
"""
确定性图层合成与内孔处理工具（本次终版12 实测验证过的核心函数，已参数化输入/输出路径）。
依赖: numpy, scipy, Pillow
"""
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage


def rgba_over(dst, src):
    """标准 premultiplied alpha 合成：dst、src 均为 (H,W,4) float32 (0~255)，src 在上层。"""
    d = dst.astype(np.float32) / 255.0
    s = src.astype(np.float32) / 255.0
    da = d[..., 3:4]; sa = s[..., 3:4]
    oa = sa + da * (1 - sa)
    orc = (s[..., :3] * sa + d[..., :3] * da * (1 - sa)) / np.maximum(oa, 1e-6)
    out = np.concatenate([np.clip(orc, 0, 1) * 255, np.clip(oa, 0, 1) * 255], axis=2)
    return out


def matte_lin(H, W, top_rgb, bot_rgb=None):
    """哑光垂直微渐变颜色场 (H,W,3)，top_rgb/bot_rgb 为 0~255 整数三元组。"""
    if bot_rgb is None:
        bot_rgb = top_rgb
    t = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
    c = np.array(top_rgb, dtype=np.float32)[None, None, :] * (1 - t) + np.array(bot_rgb, dtype=np.float32)[None, None, :] * t
    return np.broadcast_to(c, (H, W, 3)).copy()


def aa_circle(H, W, cx, cy, R):
    """抗锯齿圆蒙版 (0~1)。"""
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    return np.clip(R + 0.5 - np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2), 0, 1)


def fit_circle_upper_points(alpha01, y_ratio_max=0.80):
    """只用上 80% 外边界点拟合外圆（避开 AI 底部灰影对 bbox 的拉偏）。"""
    m = alpha01 > 0.5
    er = m & ~ndimage.binary_erosion(m)
    yy, xx = np.where(er)
    H = m.shape[0]
    sel = yy < H * y_ratio_max
    X, Y = xx[sel].astype(float), yy[sel].astype(float)
    A = np.c_[2 * X, 2 * Y, np.ones_like(X)]
    sol, _, _, _ = np.linalg.lstsq(A, X ** 2 + Y ** 2, rcond=None)
    cx, cy = sol[0], sol[1]
    R = float(np.sqrt(sol[2] + cx ** 2 + cy ** 2))
    return cx, cy, R


def carve_holes_by_bgcolor(im_rgba, bg_rgb=(220, 227, 236), tol=28, y_max_ratio=1.0, min_area=300):
    """AI 常把提手洞/圆孔涂成不透明的背景色。找出被前景包围且不与画布四边连通的背景色封闭域，alpha 清 0。
    返回 PIL RGBA 图像。"""
    a = np.array(im_rgba.convert("RGBA")).astype(np.float32)
    rgb, al = a[..., :3], a[..., 3]
    S = im_rgba.size[0]
    is_bg = np.abs(rgb - np.array(bg_rgb, dtype=np.float32)).max(axis=2) < tol
    fg = (~is_bg) & (al > 80)
    fg_closed = ndimage.binary_closing(fg, structure=np.ones((7, 7)))
    lab_bg, _ = ndimage.label(is_bg)
    border_ids = set(lab_bg[0, :].tolist()) | set(lab_bg[-1, :].tolist()) | set(lab_bg[:, 0].tolist()) | set(lab_bg[:, -1].tolist())
    border_ids.discard(0)
    enclosed_bg = is_bg & ~np.isin(lab_bg, list(border_ids))
    yy = np.arange(S)[:, None] * np.ones((1, S))
    lab_h, nh = ndimage.label(enclosed_bg)
    clear = np.zeros_like(enclosed_bg)
    for k in range(1, nh + 1):
        mk = lab_h == k
        if mk.sum() < min_area:
            continue
        if yy[mk].mean() / S < y_max_ratio:
            clear |= mk
    clear_d = ndimage.binary_dilation(clear, iterations=2)
    new_al = al.copy()
    new_al[clear_d] = 0
    sm_al = ndimage.gaussian_filter(new_al, 0.8)
    edge_zone = ndimage.binary_dilation(clear, iterations=4) & ndimage.binary_dilation(~clear, iterations=4)
    new_al[edge_zone] = sm_al[edge_zone]
    return Image.fromarray(np.dstack([np.clip(rgb, 0, 255), np.clip(new_al, 0, 255)]).astype(np.uint8), "RGBA")


def render_mobo_layered(src_rgba, S=1024):
    """moboplayer 三层确定性重绘（绿环+白盘+双竖缝绿标志，竖缝透下层白盘色，圆内 alpha 恒不透明）。
    src_rgba: 图8 同款绿环白盘源图（如终版3 的 com.clov4r.android.nil 2048）。"""
    im = src_rgba.convert("RGBA").resize((S, S), Image.LANCZOS)
    a = np.array(im).astype(np.float32)
    al = a[..., 3] / 255.0; rgb = a[..., :3]
    cx, cy, R = fit_circle_upper_points(al)
    white = (rgb.mean(2) > 200) & (al > 0.8)
    row = white[int(round(cy)), :]
    xs = np.where(row)[0]
    R_in = np.clip((xs.max() - xs.min()) / 2 if len(xs) > 10 else R * 0.78, R * 0.74, R * 0.84)
    al_ring = aa_circle(S, S, cx, cy, R)
    al_disk = aa_circle(S, S, cx, cy, R_in)
    G, Rc = rgb[..., 1], rgb[..., 0]
    yy, xx = np.mgrid[0:S, 0:S]
    rr = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2)
    green = (G - Rc > 22) & (G > 90) & (al > 0.5) & (rr < R_in * 0.93)
    green = ndimage.binary_closing(green, structure=np.ones((5, 5)))
    g_alpha = ndimage.gaussian_filter(green.astype(np.float32), 1.0)
    ring_rgb = matte_lin(S, S, (82, 206, 142), (58, 184, 120))
    disk_rgb = matte_lin(S, S, (252, 252, 252), (244, 244, 242))
    sym_rgb = matte_lin(S, S, (76, 200, 134), (64, 190, 122))
    comp = np.concatenate([ring_rgb, (al_ring * 255)[..., None]], axis=2)
    comp = rgba_over(comp, np.concatenate([disk_rgb, (al_disk * 255)[..., None]], axis=2))
    comp = rgba_over(comp, np.concatenate([sym_rgb, (g_alpha * 255)[..., None]], axis=2))
    return Image.fromarray(comp.astype(np.uint8), "RGBA")
