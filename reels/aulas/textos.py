"""Letreiros das aulas (PIL): títulos, legendas, botões, cartela."""
import os,io,functools,numpy as np
from PIL import Image,ImageDraw,ImageFont
AQUI=os.path.dirname(os.path.abspath(__file__));AMB=(255,176,0);PAPEL=(239,230,210);TINTA=(11,9,6);LINHA=(58,46,28);APAG=(170,156,132)
ARQF=dict(h='chakra-petch-latin-700-normal',m='ibm-plex-mono-latin-500-normal',mb='ibm-plex-mono-latin-700-normal')
@functools.lru_cache(None)
def fonte(k,t):
    from fontTools.ttLib import TTFont
    f=TTFont(f'{AQUI}/../fonts/{ARQF[k]}.woff2');f.flavor=None;b=io.BytesIO();f.save(b);b.seek(0);return ImageFont.truetype(b,t)
def larg(s,k,t):return fonte(k,t).getlength(s)
def arr(im):
    a=np.asarray(im).astype(np.float32);a[...,:3]*=a[...,3:]/255;return a   # RGBA pré-multiplicado
@functools.lru_cache(None)
def linha(s,k,t,cor,contorno=0,sombra=True):
    f=fonte(k,t);w=int(f.getlength(s))+60;h=int(t*1.5);im=Image.new('RGBA',(w,h));d=ImageDraw.Draw(im)
    if sombra:
        from PIL import ImageFilter
        d.text((30,t*.12+4),s,font=f,fill=(*TINTA,235),stroke_width=max(4,contorno),stroke_fill=(*TINTA,235));im=im.filter(ImageFilter.GaussianBlur(9));d=ImageDraw.Draw(im)
    d.text((30,t*.12),s,font=f,fill=(*cor,255),stroke_width=contorno,stroke_fill=(*TINTA,255));return arr(im)
@functools.lru_cache(None)
def caixa(w,h,s,on):
    im=Image.new('RGBA',(w,h));d=ImageDraw.Draw(im);d.rounded_rectangle((1,1,w-2,h-2),12,fill=(*(AMB if on else (20,16,10)),255 if on else 225),outline=(*(AMB if on else LINHA),255),width=3);t=38
    while larg(s,'mb',t)>w-24:t-=2
    f=fonte('mb',t);d.text(((w-f.getlength(s))/2,h/2-t*.66),s,font=f,fill=(*(TINTA if on else PAPEL),255));return arr(im)
def cola(I,a,x,y,o=1.,s=1.):
    """cola a imagem pré-multiplicada em I (float, no lugar)"""
    if o<=.004:return
    if s!=1:
        import cv2;h,w=a.shape[:2];a=cv2.resize(a,(max(1,int(w*s)),max(1,int(h*s))));x+=(w-a.shape[1])/2;y+=(h-a.shape[0])/2
    x,y=int(round(x)),int(round(y));h,w=a.shape[:2];x0,y0=max(0,x),max(0,y);x1,y1=min(I.shape[1],x+w),min(I.shape[0],y+h)
    if x1<=x0 or y1<=y0:return
    a=a[y0-y:y1-y,x0-x:x1-x];r=I[y0:y1,x0:x1];r*=1-a[...,3:]*(o/255);r+=a[...,:3]*o
def quebra(s,mx=24):
    out=[''];
    for p in s.split():
        if out[-1] and len(out[-1])+len(p)+1>mx:
            u=out[-1].split();k=[]
            while len(u)>1 and len(u[-1])<=3 and u[-1][-1].isalpha():k.insert(0,u.pop())
            out[-1]=' '.join(u);out.append(' '.join(k))
        out[-1]=(out[-1]+' '+p).strip()
        if p[-1] in '.?!:' and len(out[-1])>5:out.append('')
    return [x for x in out if x]
