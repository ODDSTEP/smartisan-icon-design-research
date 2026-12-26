# -*- coding: utf-8 -*-
"""公共工具：预乘 alpha 的高质量缩放 / 归一化 / 保存 512。"""
import io
import numpy as np
from PIL import Image


def to_premul(im):
    a = np.array(im.convert("RGBA")).astype(np.float32)
    a[..., :3] *= a[..., 3:4] / 255.0
    return a


def from_premul(a):
    out = a.copy()
    al = np.clip(out[..., 3:4], 1, 255)
    out[..., :3] = np.clip(out[..., :3] * 255.0 / al, 0, 255)
    out[..., 3] = np.clip(out[..., 3], 0, 255)
    out[out[..., 3] <= 0, :3] = 0
    # 半透明边缘里极暗的“脏色”清掉
    return Image.fromarray(out.astype(np.uint8), "RGBA")


def crop_alpha(im, thr=12):
    a = np.array(im.getchannel("A"))
    ys, xs = np.where(a > thr)
    if len(xs) == 0:
        return im
    return im.crop((int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1))


def resize_premul(im, w, h):
    p = to_premul(im)
    chans = [Image.fromarray(p[..., i].astype(np.float32), "F").resize((w, h), Image.LANCZOS) for i in range(4)]
    out = np.stack([np.array(c) for c in chans], axis=-1)
    out[..., 3] = np.clip(out[..., 3], 0, 255)
    out[..., :3] = np.clip(out[..., :3], 0, 255 * out[..., 3:4] / 255.0 + 0.5)
    return from_premul(out)


def normalize(im, size=2048, fill=0.99):
    """裁到内容，长边占画布 fill，居中。"""
    c = crop_alpha(im)
    cw, ch = c.size
    sc = size * fill / max(cw, ch)
    nw, nh = max(1, round(cw * sc)), max(1, round(ch * sc))
    r = resize_premul(c, nw, nh)
    canvas = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    canvas.paste(r, ((size - nw) // 2, (size - nh) // 2))
    return canvas


def save512(im, max_bytes=512 * 1024):
    s = resize_premul(im, 512, 512)
    b = io.BytesIO(); s.save(b, "PNG", optimize=True, compress_level=9)
    if b.tell() <= max_bytes:
        return b.getvalue(), "rgba"
    s2 = s.convert("RGBA").quantize(colors=256, method=Image.FASTOCTREE, dither=Image.FLOYDSTEINBERG)
    b = io.BytesIO(); s2.save(b, "PNG", optimize=True, compress_level=9)
    if b.tell() <= max_bytes:
        return b.getvalue(), "q256"
    s3 = s.convert("RGBA").quantize(colors=128, method=Image.FASTOCTREE, dither=Image.FLOYDSTEINBERG)
    b = io.BytesIO(); s3.save(b, "PNG", optimize=True, compress_level=9)
    return b.getvalue(), "q128"
