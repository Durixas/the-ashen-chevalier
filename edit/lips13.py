"""Local mouth animation in display order, at 1920x1080 after camera alignment."""
import numpy as np
from functools import lru_cache
shots_with_speech={3266,3862,3942,4229,4284,4713,5305,5379,7974}
@lru_cache(maxsize=1)
def read(a):
 with np.load('cards/talk%d.npz'%a) as d:
  return {int(i):(x,y,patch) for (i,x,y,_),patch in zip(d['frames'],d['roi'])}
def speak(a,j,im):
 x=read(a).get(j)
 if x is None:return
 left,top,patch=x
 h,w=patch.shape[:2]
 im[top:top+h,left:left+w]=patch
