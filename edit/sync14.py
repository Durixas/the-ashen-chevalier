"""Map only the provided replacement recording onto the original edit's music grid."""
import numpy as np
F=48000
FIRST,MAIN=25288,25200
A,B=round(F*11.107),round(F*11.856)
def conform(src):
 assert src.dtype==np.float32 and src.ndim==2 and src.shape[1]==2 and len(src)==11088000
 out=np.zeros((len(src)+MAIN,2),dtype='float32')
 out[FIRST:A]=src[:A-FIRST]
 out[B:]=src[B-MAIN:]
 # Smooth measured rate correction across the short transfer in the old recording.
 # Identical bandlimited interpolation coordinates on both stereo channels.
 offsets=np.arange(-47,49)
 for k in range(A,B,2048):
  idx=np.arange(k,min(B,k+2048))
  u=(idx-A)/(B-A)
  delay=MAIN+(FIRST-MAIN)*(1-u)-6.896*((B-A)/F)**2*u*(1-u)
  pos=idx-delay
  n=np.floor(pos).astype('int64')[:,None]+offsets[None,:]
  dist=n-pos[:,None]
  w=np.sinc(dist)*np.i0(10*np.sqrt(np.maximum(0,1-(dist/48)**2)))/np.i0(10)
  w/=w.sum(axis=1,keepdims=True)
  out[idx]=np.einsum('tk,tkc->tc',w,src[n])
 return out
