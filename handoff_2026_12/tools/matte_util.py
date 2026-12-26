import sys
from common import save512
# -*- coding: utf-8 -*-
import numpy as np
from PIL import Image
from scipy import ndimage

def matte_bg(im, tol=15, min_area=300):
    """去掉生成器纯色背景（自动取四角中位色），连通域只保留外部背景，内部洞保留为透明候选"""
    arr=np.array(im.convert("RGBA")).astype(np.float32)
    # 若本身四角已透明，直接用原 alpha 处理外影即可
    if min(arr[0,0,3],arr[0,-1,3],arr[-1,0,3],arr[-1,-1,3])<10:
        return clean_existing_alpha(im)
    rgb=arr[...,:3]
    k=max(6,im.size[0]//100)
    ring=np.concatenate([rgb[:k].reshape(-1,3),rgb[-k:].reshape(-1,3),rgb[:,:k].reshape(-1,3),rgb[:,-k:].reshape(-1,3)])
    bgc=np.median(ring,axis=0)
    diff=np.abs(rgb-bgc).max(axis=2)
    bg_like=diff<=tol
    lab,n=ndimage.label(bg_like)
    edge=set(lab[0,:].tolist())|set(lab[-1,:].tolist())|set(lab[:,0].tolist())|set(lab[:,-1].tolist()); edge.discard(0)
    bg=np.isin(lab,list(edge))
    fg=~bg
    # 去掉孤立小噪点
    lab3,n3=ndimage.label(fg)
    if n3>1:
        sizes=np.bincount(lab3.ravel())
        small=np.where(sizes<min_area)[0]; small=small[small!=0]
        if len(small): fg[np.isin(lab3,small)]=False
    # 不自动把内部 bg_like 洞全挖掉（防误伤本体），内孔单独处理
    # 边缘去底色（defringe）：用 fg 内部最近像素颜色填充外缘 2px 带
    d_out=ndimage.distance_transform_edt(fg)
    alpha=np.clip((d_out+0.5)/2.0,0,1)*255.0
    alpha[~fg]=0
    # 内孔（bg_like 但不与外部连通）不填色：若与 bgc 非常接近且面积>500，才考虑镂空，默认保留并交人工看
    # 提取最近前景色消除边缘灰蓝边
    seed=d_out>=3.0
    if not seed.any(): seed=fg
    _,(iy,ix)=ndimage.distance_transform_edt(~seed,return_indices=True)
    out_rgb=rgb.copy()
    near_edge=(d_out<3.0)&fg
    out_rgb[near_edge]=rgb[iy,ix][near_edge]*0.6+rgb[near_edge]*0.4
    out=np.dstack([np.clip(out_rgb,0,255),np.clip(alpha,0,255)]).astype(np.uint8)
    return Image.fromarray(out,"RGBA")

def clean_existing_alpha(im):
    arr=np.array(im.convert("RGBA")).astype(np.float32)
    rgb,al=arr[...,:3],arr[...,3]
    # 半透明外圈灰雾清理：alpha<100 且低饱和的像素削弱
    mx=rgb.max(2); mn=rgb.min(2); sat=np.where(mx>1,(mx-mn)/np.maximum(mx,1),0)
    haze=(al>3)&(al<110)&(sat<0.12)&(rgb.mean(2)>110)
    al[haze]=al[haze]*0.3
    out=np.dstack([rgb,al]).astype(np.uint8)
    return Image.fromarray(out,"RGBA")

def crop_alpha(im, pad_ratio=0.006):
    a=np.array(im.getchannel("A"))
    ys,xs=np.where(a>10)
    if len(xs)==0: return im
    x0,x1,y0,y1=xs.min(),xs.max()+1,ys.min(),ys.max()+1
    return im.crop((x0,y0,x1,y1))

def fit_square(im, out_size=2048, fill=0.96):
    cr=crop_alpha(im)
    w,h=cr.size
    target=int(out_size*fill)
    s=target/max(w,h)
    nw,nh=max(1,round(w*s)),max(1,round(h*s))
    cr=cr.resize((nw,nh),Image.LANCZOS)
    canvas=Image.new("RGBA",(out_size,out_size),(0,0,0,0))
    canvas.paste(cr,((out_size-nw)//2,(out_size-nh)//2))
    return canvas
