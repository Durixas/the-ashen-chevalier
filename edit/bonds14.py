"""Same-camera clean stock for the top of each shot. The actors' eyes, expressions and hands are all from the running frames."""
import av,cv2 as cv,numpy as np
from functools import lru_cache
from flick import path
# key, clean source PTS, x1, x2, bottom of UI, hair motion anchors (native pixels).
cases={
 8369:('n26',38.830,690,1570,237,[934,1070,1220,1300]),
 8386:('n27',80.472,645,1145,191,[753,850,974,1094]),
 8403:('n28',84.743,620,1100,194,[709,789,893,1014]),
 8422:('n29',42.801,620,1460,232,[867,978,1078,1205])}
@lru_cache(4)
def plate(a):
 k,t,lo,hi,base,pts=cases[a]
 with av.open(path(k))as f:
  v=f.streams.video[0];v.codec_context.thread_count=2
  f.seek(int((t-.03)/v.time_base),stream=v)
  r=next(z for z in f.decode(v) if z.time>=t-.005)
  assert abs(r.time-t)<.005
  im=r.reformat(format='bgr24',src_colorspace='ITU709').to_ndarray()[:440].copy()
 return im
def park(im):
 # Continue the planter along the terrace, behind the flowerbed.
 y,x=np.mgrid[:224,1090:1370].astype(np.float32)
 left=np.clip((x-1159)/25,0,1)
 right=np.clip((1308-x)/28,0,1)
 end=np.minimum(175,164-.84*(x-1249))
 mask=left*right*np.clip((end-y)/14,0,1)
 repl=cv.remap(im[:240],np.float32(1148+.37*(x-1159)),y,cv.INTER_CUBIC)
 roi=im[:224,1090:1370]
 cv.blendLinear(repl,roi,mask,1-mask,roi)
def restore(a,frame):
 n=frame.shape[1];src=plate(a)
 if n!=1920:raise ValueError('The bonding clips use 1080p source geometry')
 k,t,lo,hi,base,pts=cases[a]
 clean=cv.cvtColor(src,cv.COLOR_BGR2GRAY);g=cv.cvtColor(frame[:440],cv.COLOR_BGR2GRAY)
 # Follow the ribbon, hairline and hair tips independently using the visible strip under the UI.
 moves=[]
 for x in pts:
  y=base+26
  block=clean[y:y+78,x-45:x+45]
  scores=cv.matchTemplate(g[y-24:y+78+24,x-45-24:x+45+24],block,cv.TM_CCOEFF_NORMED)
  _,conf,_,(i,j)=cv.minMaxLoc(scores)
  def sub(v):
   if v.size<3:return 0.
   c,h,d=map(float,v)
   return np.clip(.5*(d-c)/max(1e-5,2*h-c-d),-.5,.5)
  moves.append((i-24+sub(scores[j,i-1:i+2]),j-24+sub(scores[j-1:j+2,i]),conf))
 shifts=np.float32(moves)[:,:2]
 med=np.median(shifts,axis=0)
 shifts=np.where((np.abs(shifts-med)<5)&(np.float32(moves)[:,2:]>0.83),shifts,med)
 grid=pts[:]
 if a==8403:
  # Do not move the bars on the wall along with the outline of Laura's hair.
  shifts=np.tile(med,(len(pts),1))
 y,x=np.mgrid[:base+44,lo:hi].astype('float32')
 dx,dy=[np.interp(x,grid,row).astype('float32') for row in shifts.T]
 if a in outlines:
  back,m=separate(a)
  # Keep the background still and reproject only the hair.
  xx=x-dx;yy=y-dy
  obj=cv.remap(src,xx,yy,cv.INTER_CUBIC,borderMode=cv.BORDER_REPLICATE)
  hair=cv.remap(m,xx,yy,cv.INTER_LINEAR)
  patch=cv.blendLinear(obj,back[:base+44,lo:hi],hair,1-hair)
 else:
  fade=48
  follow=np.clip((x-grid[0]+fade*1.9)/fade,0,1)*np.clip((grid[-1]+fade*1.9-x)/fade,0,1)
  patch=cv.remap(src,x-dx*follow,y-dy*follow,cv.INTER_CUBIC,borderMode=cv.BORDER_REPLICATE)
 alpha=np.clip((base+38-y)/36,0,1)*np.clip((x-lo)/22,0,1)*np.clip((hi-1-x)/22,0,1)
 roi=frame[:base+44,lo:hi]
 cv.blendLinear(patch,roi,alpha,1-alpha,roi)
 if a==8386:park(frame)
# Upper contours defined on the neighboring unobstructed frames (x origin 540).
outlines={
 8403:[(141,343),(149,244),(163,203),(192,166),(224,146),(234,135),(252,127),(278,128),(313,122),(357,125),(384,130),(408,139),(432,155),(462,170),(491,196),(508,220),(527,278),(534,341)],
 8422:[(322,375),(332,338),(278,344),(324,322),(349,292),(299,291),(349,276),(318,237),(340,255),(370,260),(410,216),(446,196),(505,177),(557,171),(529,161),(477,158),(520,149),(574,155),(606,175),(605,158),(595,136),(583,123),(558,110),(520,101),(551,103),(572,110),(595,125),(610,144),(618,163),(615,185),(636,187),(664,212),(698,250),(712,293),(725,378)]}
@lru_cache(2)
def separate(a):
 src=plate(a)
 h,w=src.shape[:2]
 xy=np.int32(outlines[a])+np.int32([540,0])
 m=np.zeros((h,w),np.uint8)
 cv.fillPoly(m,[xy],255,lineType=cv.LINE_AA)
 # Extend the stationary railings just under the moving edge. Never drag the ironwork.
 if a==8403:
  u=np.arange(w,dtype='float32')
  v=np.arange(h,dtype='float32')[:,None]
  dy=np.clip(v-np.interp(u,xy[:,0],xy[:,1]).astype('float32')+5,0,75)
  bg=cv.remap(src,u-dy*.051,v-dy,cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)
 else:
  bg=src.copy()
  roi=src[58:353,788:1294]
  mask=cv.dilate(m[58:353,788:1294],np.ones((5,5),'uint8'))
  # Limit the background extension to the narrow band actually exposed.
  bg[58:353,788:1294]=cv.inpaint(roi,mask,4,cv.INPAINT_TELEA)
 alpha=cv.GaussianBlur(np.float32(m)/255,(7,7),1.03)
 return bg,alpha
