"""Two parts of the same eye-closed pose. Rejoin the native shot during silence."""
import cv2 as cv, numpy as np
from scipy.interpolate import PchipInterpolator
from core import crop

# Times are indices in the same 60 Hz take starting at 139.042. The two
# source ranges have a different velocity at the same head elevation.
enter=PchipInterpolator([63,71,82,92,102,109],[69,75.4,82.5,89.,95.8,100.75])
leave=PchipInterpolator([78,82,92,102,112,116,119,120],[230.1,232.2,236.95,241.2,245.45,247.,249.,250.])

def ease(t):
 t=max(0.,min(1.,t))
 return t*t*(3.-2.*t)

def correspond(a,b):
 # A local field allows the rocks, collar, hair tie and low end of the
 # ponytail to travel independently. Find the inverse as well, using the
 # other frame as the reference. Feather subpixel motion on the flat cel.
 alg=cv.DISOpticalFlow_create(cv.DISOPTICAL_FLOW_PRESET_MEDIUM)
 alg.setFinestScale(0)
 alg.setPatchSize(12)
 alg.setPatchStride(4)
 alg.setGradientDescentIterations(25)
 alg.setVariationalRefinementIterations(7)
 u=cv.cvtColor(a,cv.COLOR_BGR2GRAY)
 v=cv.cvtColor(b,cv.COLOR_BGR2GRAY)
 f=alg.calc(u,v,None)
 return cv.GaussianBlur(f,(0,0),1.65)

def raccord(o,ids,w,raw):
 c=o[-1]
 assert c==(256,91,267)
 ids=list(ids)
 # Output frames up through 63 are the original spoken phrase.
 front=[q for q in ids if q<=63]
 if front:
  for q,(_,im) in zip(front,raw([round(q*1.09) for q in front])):
   yield q,crop(im,c,w)
 if ids[-1]<=63:return
 # Read only the two stretches needed, with margin for the moving wall.
 # Source columns 490:1558, rows 64:664 form the original camera window.
 pad=24
 x0,y0,x1,y1=490-pad,64-pad,1558+pad,664+pad
 clips={k:im[y0:y1,x0:x1].copy() for k,im in raw(list(range(69,99))+list(range(232,254)))}
 def at(tm):
  j=int(tm);u=float(tm-j)
  if u<1.e-6:return clips[j]
  return cv.addWeighted(clips[j],1-u,clips[j+1],u,0.)
 def output(buf):
  return cv.resize(buf[pad:-pad,pad:-pad],(w,round(w*9/16)),interpolation=cv.INTER_CUBIC if w==1920 else cv.INTER_LINEAR)
 # The local displacements evolve slowly. Interpolating the track avoids
 # changes in optical flow estimates on individual compression frames.
 grid=np.indices((y1-y0,x1-x0),dtype=np.float32)[::-1].transpose(1,2,0).copy()
 links=[]
 for q in [82,92,102]:
  a,b=at(enter(q)),at(leave(q))
  links.append((correspond(a,b),correspond(b,a)))
 def aligned(frame,weight,side,q):
  t=(q-82)/10
  k=int(t>1)
  flow=cv.addWeighted(links[k][side],1.-ease(t-k),links[k+1][side],ease(t-k),0)
  # Backward sampling with a correction for the slope of the local track.
  coords=grid-weight*flow
  coords=grid-weight*cv.remap(flow,coords,None,cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)
  return cv.remap(frame,coords,None,cv.INTER_CUBIC,borderMode=cv.BORDER_REPLICATE)
 for q in ids:
  if q<=63:continue
  if q>=119:
   # Native frames include the entire eyelid lift. Second line is untouched.
   yield q,output(clips[q+130]);continue
  t=ease((q-63)/56)
  # Blend only after registering the poses, never raw cross-dissolve.
  weight=ease((q-83)/18.)
  if weight<1:a=aligned(at(enter(q)),t,0,q)
  if weight>0:b=aligned(at(leave(q)),1-t,1,q)
  im=a if weight==0 else b if weight==1 else cv.addWeighted(a,1-weight,b,weight,0.)
  yield q,output(im)
