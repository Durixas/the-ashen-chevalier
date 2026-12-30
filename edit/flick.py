from pathlib import Path as P
import av,numpy as np,cv2 as cv,sys,concurrent.futures as cf
cv.setNumThreads(1)
def path(k):return 'tmp/vid/'+k+'.mkv' if (k.startswith('n') or k in ('h12','h15','h9','h11')) else f'hd/{k}.mkv' if k.startswith('h') else f's/{int(k):02d}.mkv'
def grid(series,name,w=156,cols=7,rows=9):
 n=rows*cols;data=[];nr=0
 def wr():
  nonlocal nr
  while len(data)%cols:data.append(np.zeros_like(data[0]))
  cv.imwrite(f'pix/{name}_{nr}.jpg',np.vstack([np.hstack(data[i:i+cols]) for i in range(0,len(data),cols)]),[1,87]);data.clear();nr+=1
 for t,pic in series:
  im=cv.resize(pic,(w,round(w*9/16)),interpolation=3)
  for z,col in [(3,(0,0,0)),(1,(10,240,255))]:cv.putText(im,str(round(t,2)),(1,12),0,.39,col,z,16)
  data.append(im)
  if len(data)==n:wr()
 if data:wr()
def seek(k,ss,w=480,keys=False):
 with av.open(path(k)) as c:
  s=c.streams.video[0];s.thread_type='AUTO';s.codec_context.thread_count=3
  if keys:s.codec_context.skip_frame='NONKEY'
  j=0
  if not keys:c.seek(int(max(0,ss[0]-.08)/s.time_base),stream=s)
  for f in c.decode(s):
   if not keys and f.time+.5/float(s.average_rate)<ss[j]:continue
   if keys or not w:im=f.to_ndarray(format='bgr24') if not w else f.reformat(width=w,height=round(w*9/16),format='bgr24',interpolation='FAST_BILINEAR').to_ndarray()
   else:im=f.reformat(width=w,height=round(w*9/16),format='bgr24',interpolation='BILINEAR').to_ndarray()
   yield float(f.time),im
   if not keys:
    j+=1
    if j==len(ss):break
def key(k):
 v=list(seek(k,[],224,True));print(k,len(v),v[0][0],v[-1][0],flush=True)
 grid(v,k,150,7,10)
def sec(k,a,b,step,w=184,col=5):
 grid(seek(k,np.arange(a,b,step)),f'{k}_{a}',w,col,9)
if __name__=='__main__':
 with cf.ThreadPoolExecutor(2) as pool:list(pool.map(key,sys.argv[1:]))
