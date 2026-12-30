import cv2 as cv,numpy as np
def realign(prev,pic):
 # Phase-correct a single jittered camera frame from this same frame's pixels.
 # The camera advanced two steps ahead on this one frame and stopped on the next.
 h,w=pic.shape[:2];s=720
 def tiny(frame):
  return cv.cvtColor(cv.resize(frame,(s,h*s//w),interpolation=cv.INTER_AREA),cv.COLOR_BGR2GRAY)
 f=cv.DISOpticalFlow_create(cv.DISOPTICAL_FLOW_PRESET_MEDIUM)
 d=f.calc(tiny(pic),tiny(prev),None)
 d=cv.GaussianBlur(d,(11,11),1.9)
 d=np.clip(d,-6.,6.)*(-w/s*.5)
 z=cv.resize(d,(w,h),interpolation=cv.INTER_LINEAR)
 z[:,:,0]+=np.arange(w)
 z[:,:,1]+=np.arange(h)[:,None]
 return cv.remap(pic,z,None,cv.INTER_CUBIC,borderMode=cv.BORDER_REFLECT_101)
