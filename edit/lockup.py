from print3 import *
def lettering(cap,space,width):
 # Three lines share a cap height. Keep the gold half-disc optically flush with the shortest line.
 block=np.zeros((cap*3+space*2,width,3),np.uint8)
 lines=[('THE',.379),('ASHEN',.628),('CHEVALIER',1.)]
 for i,(word,scale) in enumerate(lines):
  w=round(width*scale)
  row=block[i*(cap+space):i*(cap+space)+cap]
  row[:,:w]=glyph(word,w,cap,False,6)[:,:,None]
  if i==0:
   d=int(round(cap/2)); x=w+space
   u=(np.arange(d)+.5)[None,:];v=(np.arange(cap)+.5-cap/2)[:,None]
   a=np.clip(cap/2+.5-np.hypot(u,v),0,1)
   row[:,x:x+d]=np.uint8(a[:,:,None]*np.float32([53,190,222]))
 return block
