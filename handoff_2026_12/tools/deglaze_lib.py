# -*- coding: utf-8 -*-
"""保形去釉（白色实体保护版）、外雾清理、2048 归一化与 512 导出工具。
依赖: numpy, scipy, Pillow 以及同目录 common.py
"""
import numpy as np, os
from PIL import Image
from scipy import ndimage
from common import save512

def normalize_canvas(im, size=2048, fill=0.96):
    a=np.array(im.getchannel("A"))
    ys,xs=np.where(a>16)
    if len(xs)==0: return im.resize((size,size))
    cr=im.crop((xs.min(),ys.min(),xs.max()+1,ys.max()+1))
    w,h=cr.size; s=(size*fill)/max(w,h)
    nw,nh=max(1,round(w*s)),max(1,round(h*s))
    cr=cr.resize((nw,nh),Image.LANCZOS)
    cv=Image.new("RGBA",(size,size),(0,0,0,0))
    cv.paste(cr,((size-nw)//2,(size-nh)//2))
    return cv

def save_pair(im2048, d2048, d512, filename):
    os.makedirs(d2048,exist_ok=True); os.makedirs(d512,exist_ok=True)
    im2048.save(f"{d2048}/{filename}","PNG")
    b512=im2048.resize((512,512),Image.LANCZOS)
    data,mode=save512(b512)
    open(f"{d512}/{filename}","wb").write(data)
    return len(data)//1024

def deglaze_pro(im, rim_px=26, strength=1.0, protect_white=True):
    """保形去釉（白色实体保护版）：外圈油亮倒角釉边用内缩 26px 本体色替换；彩色面釉斑柔化；纯白本体不动"""
    a=np.array(im.convert("RGBA")).astype(np.float32)/255.0
    rgb,al=a[...,:3],a[...,3]
    m=al>0.5
    d=ndimage.distance_transform_edt(m)
    H,W=m.shape
    lum=rgb.mean(2); mx=rgb.max(2); mn=rgb.min(2)
    sat=np.where(mx>1e-6,(mx-mn)/np.maximum(mx,1e-6),0)

    # 1) 外圈釉亮边：参考内区色（距离 >= rim_px 的最近内部像素颜色）
    inner=m&(d>=rim_px)
    if not inner.any():
        inner=m
    _,(iy,ix)=ndimage.distance_transform_edt(~inner,return_indices=True)
    inner_rgb=rgb[iy,ix]
    inner_lum=inner_rgb.mean(2)
    # 判断是否外圈亮边：比内区参考明显更亮，或低饱和亮边贴边（且内区参考本身不是白色）
    rim_zone=m&(d<rim_px)
    brighter=(lum>inner_lum+0.05)|((sat<0.22)&(inner_sat_check(rgb,inner_rgb)<0.22)&(lum>inner_lum-0.05)&(d<rim_px*0.7))
    inner_not_white=inner_lum<0.84  # 内区参考不是白色本体，说明外圈白亮环是釉边而非白图案延伸
    replace_mask=rim_zone & brighter & inner_not_white
    w=np.clip((rim_px-d)/rim_px,0,1)**1.2*0.88
    w=np.where(replace_mask, w, 0.0)
    out=rgb*(1-w[...,None])+inner_rgb*w[...,None]

    # 2) 彩色面高光斑柔化（只对饱和度>0.18 的彩色像素做，保护一切白色/浅色实体块）
    sm_l=ndimage.gaussian_filter(out.mean(2),10)
    # 局部中位参考（大窗口高斯近似底色）
    base_l=ndimage.gaussian_filter(out.mean(2),40)
    colored=(sat>0.18)&m
    # 高光超过底色一定幅度的彩色像素，向底色温和回落（保留材质明暗，不拉平成死板一块）
    over=np.clip((sm_l-(base_l+0.09))/np.maximum(sm_l,1e-3),0,1)
    scale=np.where(colored, 1.0-over*strength*0.55, 1.0)
    scale=np.clip(scale,0.78,1.05)
    out=np.clip(out*scale[...,None],0,1)

    # 3) 外部半透明雾圈清理
    mx2=out.max(2); mn2=out.min(2); s2=np.where(mx2>1e-6,(mx2-mn2)/np.maximum(mx2,1e-6),0)
    haze=(al>0.01)&(al<0.75)&(s2<0.14)
    # 仅外圈 d_out 区域内
    d_out=ndimage.distance_transform_edt(~m)
    haze=haze&(d_out>1)
    al[haze]=al[haze]*0.25
    al=ndimage.gaussian_filter(al,0.5)
    al[al<0.03]=0
    return Image.fromarray(np.dstack([np.clip(out,0,1)*255,np.clip(al,0,1)*255]).astype(np.uint8),"RGBA")

def inner_sat_check(rgb, inner_rgb):
    mx=rgb.max(2); mn=rgb.min(2)
    return np.where(mx>1e-6,(mx-mn)/np.maximum(mx,1e-6),0)

def clear_outer_shadow(im, max_ring=28):
    """清除外轮廓外圈半透明的灰/白色投影环（不动内部白灰块）"""
    a=np.array(im.convert("RGBA")).astype(np.float32)
    rgb,al=a[...,:3],a[...,3]/255.0
    # 用 alpha 高阈值定本体
    solid=al>0.75
    if solid.sum()<100: return im
    d_out=ndimage.distance_transform_edt(~solid)  # 到实心本体的距离
    mx=rgb.max(2); mn=rgb.min(2); sat=np.where(mx>1,(mx-mn)/np.maximum(mx,1),0)
    # 外环距本体 0~max_ring 像素内、低饱和偏白/偏灰的雾影
    ring=(d_out>0)&(d_out<max_ring)
    shadow=ring&(sat<0.14)&((rgb.mean(2)>165)|(rgb.mean(2)<95))
    # 逐步平滑衰减，再强硬去除离本体较远的
    alpha=np.where(shadow, al*np.clip((d_out/ max_ring)**1.5,0,0.6), al)
    # 更干净：凡是 ring 内非本体的低饱和半透明像素直接衰减 80%
    far=(d_out>2.5)&(d_out<max_ring*1.6)&(sat<0.18)
    alpha=np.where(far, alpha*0.15, alpha)
    alpha[alpha<0.04]=0
    out=np.dstack([rgb,np.clip(alpha,0,1)*255]).astype(np.uint8)
    return Image.fromarray(out,"RGBA")

def matte_fill(mask, top_col, bot_col=None, edge_light=0.0, size=2048):
    """给二值/浮点蒙版渲染哑光色（线性柔和渐变，无高光斑）"""
    m=np.asarray(mask).astype(np.float32)
    if m.max()>1.0: m=m/255.0
    H,W=m.shape
    top=np.array(top_col,dtype=np.float32).reshape(1,1,3)
    bot=np.array(bot_col if bot_col is not None else top_col,dtype=np.float32).reshape(1,1,3)
    t=np.linspace(0,1,H,dtype=np.float32)[:,None,None]
    grad=top[None,None,:]*(1-t)+bot[None,None,:]*t
    col=np.broadcast_to(grad,(H,W,3)).copy()
    if edge_light!=0:
        # 边缘微暗或微亮（窄倒角）
        mb=m>0.5
        dist=ndimage.distance_transform_edt(mb)
        w=np.clip(1-dist/8.0,0,1)
        col=col*(1+edge_light*w[...,None])
    return np.clip(col*m[...,None],0,255), m
