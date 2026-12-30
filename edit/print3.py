import cv2 as cv,numpy as np
from PIL import ImageFont,Image,ImageDraw
from functools import lru_cache
cv.setNumThreads(1)
def glyph(s,w,h,jp=False,stroke=7):
 f=ImageFont.truetype(('fonts/NotoSansCJK-Bold.ttc' if __import__('os').path.exists('fonts/NotoSansCJK-Bold.ttc') else '/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc') if jp else 'fonts/Oswald_700Bold.ttf',310)
 a,b,c,d=f.getbbox(s,stroke_width=stroke)
 im=Image.new('L',(c-a+8,d-b+8))
 ImageDraw.Draw(im).text((4-a,4-b),s,fill=255,font=f,stroke_width=stroke)
 return np.array(im.crop(im.getbbox()).resize((w,h),Image.Resampling.LANCZOS))
titles={2786:('TRAILS OF','COLD STEEL'),3083:('TRAILS OF','COLD STEEL II'),3376:('TRAILS OF','COLD STEEL III'),3509:('TRAILS OF','COLD STEEL IV'),3677:('TRAILS BEYOND','THE HORIZON')}
@lru_cache(None)
def title(num):
 # All alpha comes from the outlined type in lettering/. The type is pure white.
 plate=cv.imread('plates/era%d.png'%num,cv.IMREAD_UNCHANGED)
 assert plate.shape==(1080,1920,4),num
 m=plate[:,:,3]
 sh=cv.GaussianBlur(cv.dilate(m,cv.getStructuringElement(cv.MORPH_ELLIPSE,(13,13))),(0,0),4.5)
 wide=cv.GaussianBlur(cv.resize(m,(480,270),interpolation=cv.INTER_AREA),(0,0),7.0)
 shadow=cv.addWeighted(sh,.48,cv.resize(wide,(1920,1080)),.64,0)
 alpha=cv.multiply(255-m,255-shadow,scale=1/255)
 return cv.cvtColor(m,cv.COLOR_GRAY2BGR),cv.cvtColor(alpha,cv.COLOR_GRAY2BGR)
def game(im,num):
 text,scale=title(num)
 return cv.add(cv.multiply(im,scale,scale=1/255),text)
# Measured on the supplied reference, normalized to the held studio card.
def marklevel(i):
 pts=[0,3,8,13,18,23,28,33,38,43,48,53,58,63,68,73,78,83,88]
 levels=[.320,.746,1.066,1.296,1.476,1.632,1.762,1.9,2.004,2.11,2.206,2.302,2.464,2.481,2.562,2.632,2.702,2.772,2.816]
 return float(np.interp(i/2,pts,levels)/levels[-1])
def brand():
 a=cv.imread('plates/falcom.png',cv.IMREAD_UNCHANGED)
 assert a.shape==(140,600,4)
 # Preserve the supplied logo colors and aspect, including registration mark.
 bg=np.zeros((1080,1920,3),np.uint8)
 bg[470:610,660:1260]=((a[:,:,:3].astype(np.uint16)*a[:,:,3:4]+127)//255).astype(np.uint8)
 return bg
