from seq3 import *
from flick import *
def crop(img,c,w):
 cx,cy,l=c[:3];rev=l<0;l=abs(l)
 n=img.shape[1]/480
 H=round(w*9/16)
 x0,y0=round((cx-l/2)*n),round((cy-l*9/32)*n)
 x1,y1=round((cx+l/2)*n),round((cy+l*9/32)*n)
 if x0<0 or y0<0 or x1>img.shape[1] or y1>img.shape[0]: raise ValueError((c,x0,y0,x1,y1))
 a=img[y0:y1,x0:x1]
 b=cv.resize(a,(w,H),interpolation=cv.INTER_CUBIC if w>1120 and w>a.shape[1]*1.07 else cv.INTER_LINEAR)
 return cv.flip(b,1) if rev else b

