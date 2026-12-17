# Vẽ biểu tượng app Máy Tính Đời Sống (chạy: python3 tools/make-icons.py)
from PIL import Image, ImageDraw, ImageFont
import glob
TEAL=(11,122,117); DARK=(7,94,90); ORANGE=(247,159,31); WHITE=(255,255,255)
fp=glob.glob('/usr/share/fonts/**/DejaVuSans-Bold.ttf',recursive=True) or [None]
def font(sz): return ImageFont.truetype(fp[0],sz) if fp[0] else ImageFont.load_default()
def mark(d,cx,cy,S,mono=False):
    w,h=S*0.56,S*0.72; x0,y0=cx-w/2,cy-h/2
    body=WHITE
    d.rounded_rectangle([x0,y0,x0+w,y0+h],radius=S*0.07,fill=body)
    # màn hình
    sx0,sy0=x0+S*0.06,y0+S*0.06
    d.rounded_rectangle([sx0,sy0,x0+w-S*0.06,sy0+S*0.17],radius=S*0.03,fill=(DARK if not mono else (0,0,0,0)))
    f=font(int(S*0.11)); t='đ'
    bb=d.textbbox((0,0),t,font=f); d.text((x0+w-S*0.09-(bb[2]-bb[0]),sy0+S*0.085-(bb[3]+bb[1])/2),t,font=f,fill=(ORANGE if not mono else (0,0,0,0)))
    # phím 3x3
    kw=(w-S*0.12-S*0.06)/3; kh=S*0.1
    for r in range(3):
        for c in range(3):
            kx=sx0+c*(kw+S*0.03); ky=sy0+S*0.22+r*(kh+S*0.025)
            col=(ORANGE if (r==2 and c==2) else TEAL) if not mono else (0,0,0,0)
            d.rounded_rectangle([kx,ky,kx+kw,ky+kh],radius=S*0.025,fill=col)
def full(S):
    im=Image.new('RGBA',(S,S),TEAL+(255,)); d=ImageDraw.Draw(im); mark(d,S/2,S/2,S); return im
full(1024).save('assets/icon.png'); full(512).save('assets/play-icon-512.png'); full(48).save('assets/favicon.png')
fg=Image.new('RGBA',(1024,1024),(0,0,0,0)); mark(ImageDraw.Draw(fg),512,512,1024*0.6); fg.save('assets/android-icon-foreground.png')
mo=Image.new('RGBA',(1024,1024),(0,0,0,0)); mark(ImageDraw.Draw(mo),512,512,1024*0.6,mono=True); mo.save('assets/android-icon-monochrome.png')
sp=Image.new('RGBA',(1024,1024),(0,0,0,0)); mark(ImageDraw.Draw(sp),512,512,640); sp.save('assets/splash-icon.png')
g=Image.new('RGB',(1024,500),TEAL); d=ImageDraw.Draw(g); mark(d,190,250,330)
d.text((360,120),'Máy Tính Đời Sống',font=font(60),fill=WHITE)
d.text((364,215),'Lương Net · Tiền điện · Trả góp · Vàng',font=font(27),fill=(205,238,234))
d.text((364,258),'Chia tiền · Sào đất · Gạch sơn · BMI',font=font(27),fill=(205,238,234))
d.text((364,380),'Không cần mạng · AL Group',font=font(26),fill=ORANGE)
g.save('assets/feature-graphic-1024x500.png')
print('ok')
