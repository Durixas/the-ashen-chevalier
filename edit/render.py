import bonds14
from lips13 import speak,shots_with_speech
from cut import *
from claire10 import clean_claire, layers
from core import crop
from align11 import realign
from flick import *
from print3 import brand,game,titles,marklevel
import subprocess,time
cv.setNumThreads(1)
def srcframes(o,b,ids,w=1920,native=False):
 a,k,t,r,c=o; cnt=ft(b)-ft(a);idx=0
 if a==1355:
  # After the final line the next line starts silently six frames before black.
  # Keep the dialogue at 1x and spread the last closed-mouth look over the tail.
  ids=[q-round(7*max(0,min(1,(q-622)/71))) for q in ids]
 if a==4442:
  with np.load('cards/crow7.npz') as cp:lips=dict(zip(cp['i'],cp['m']))
 if a==5762:
  # Compress only the silent breath between the two synced phrases. Keep the lens fixed.
  ids=[q+round(25*min(1,max(0,(q-130)/37))) for q in ids]
 if a==5305:
  # Skip the three displaced source pictures and their three afterimages.
  ids=[q+2*(q>=25)+2*(q>=27)+2*(q>=29) for q in ids]
 if a==7659 and not native:
  from claire17 import raccord
  yield from raccord(o,ids,w,lambda keys:srcframes(o,b,keys,1920,True))
  return
 if a in (7610,6678,7659,7721):
  # Recover the top of the original shot from an unobstructed frame of the same camera.
  sample=147.574 if a in (7659,7721) else 90.48 if a==7610 else 242.77
  with av.open(path(k)) as clean:
   vs=clean.streams.video[0]
   clean.seek(int((sample-.08)/vs.time_base),stream=vs)
   src=next(z for z in clean.decode(vs) if z.time>=sample)
   pw=1920 if w==1920 else 640
   plate=src.reformat(width=pw,height=round(pw*9/16),format='bgr24',interpolation='BILINEAR',src_colorspace='ITU709').to_ndarray()
 if a in (7659,7721):
  with av.open(path(k)) as clean:
   vs=clean.streams.video[0]
   vs.codec_context.thread_count=2
   clean.seek(int(138.30/vs.time_base),stream=vs)
   src=next(z for z in clean.decode(vs) if z.time>=138.389)
   right=src.reformat(width=pw,height=round(pw*9/16),format='bgr24',interpolation='BILINEAR',src_colorspace='ITU709').to_ndarray()
   plate=layers(plate,right)
 if a==3942:
  # Source holds on the same shot. Restore the unobstructed bonfire and hair above the original mouth.
  strip=[im for t0,im in seek('n2',np.arange(115.09,115.381,1/60),1920)]
 with av.open(path(k))as f:
  v=f.streams.video[0]; v.codec_context.thread_count=(1 if a in (7659,7721) else 3);v.codec_context.thread_type='AUTO'
  f.seek(max(0,int((t-.05)/v.time_base)),stream=v)
  half=.5/float(v.average_rate)
  # 1 ms timestamps on 60p Matroska streams alternate between 16 and 17 ms.
  # Lock to the first picture's phase once, then stay on its native frame grid.
  lock=(r==1 and v.average_rate==60)
  for z in f.decode(v):
   if z.time+half<t+r*ids[idx]/60:continue
   if lock:
    t=z.time-ids[idx]/60
    lock=False
   sz=z.width if w==1920 else 640
   if sz>1920 and w==1920:
    sz=min(3072,max(2100,int(1920*480/abs(c[2])/16+.999)*16))
   im=z.reformat(width=sz,height=round(sz*9/16),format='bgr24',interpolation='BILINEAR',src_colorspace='ITU709').to_ndarray()
   if a in bonds14.cases:bonds14.restore(a,im)
   if a==4442 and ids[idx] in lips:
    if sz==1920:im[518:580,950:1045]=lips[ids[idx]]
    else:im[173:193,317:348]=cv.resize(lips[ids[idx]][1:61,1:94],(31,20),interpolation=cv.INTER_AREA)
   if a in (7659,7721):clean_claire(im,plate,z.time)
   if a in (7610,6678):
    top,left,right=(52,96,268) if a==7610 else (57,93,294)
    y=round(sz*top/480)
    x0=round(sz*left/480);x1=round(sz*right/480)
    im[:y,x0:x1]=plate[:y,x0:x1]
    for dy in range(7): im[y+dy,x0:x1]=cv.addWeighted(im[y+dy:y+dy+1,x0:x1],(1+dy)/8,plate[y+dy:y+dy+1,x0:x1],(7-dy)/8,0)[0]
   if a==3942:
    j=ids[idx]%(len(strip)*2-2);j=min(j,len(strip)*2-2-j)
    other=strip[j] if sz==1920 else cv.resize(strip[j],(sz,im.shape[0]))
    y=round(sz*49.5/480)
    im[:y]=other[:y]
    for dy in range(7): im[y+dy]=cv.addWeighted(im[y+dy:y+dy+1],(1+dy)/8,other[y+dy:y+dy+1],(7-dy)/8,0)[0]
   while z.time+half>=t+r*ids[idx]/60:
    ii=ids[idx];C=c if len(c)==3 else [u+(v-u)*ii/max(1,cnt-1) for u,v in zip(c[:3],c[3:])]
    yield ii,im if native else crop(im,C,w)
    idx+=1
    if idx==len(ids):return
  raise ValueError((a,k,t,idx,'over'))
def material(o,b):
 a,k,t,r,c=o;cnt=ft(b)-ft(a)
 if k=='ending-print':
  # Seek to an IDR before the desired frame and decode forward at native speed.
  start=round(t*60)
  with av.open('Rean_Finale_Retimed_HD.mp4') as src:
   stream=src.streams.video[0]
   src.seek(int(start/60/stream.time_base),stream=stream)
   pos=start
   for fr in src.decode(stream):
    n=round(fr.pts*fr.time_base*60)
    if n<start: continue
    if n!=pos: raise RuntimeError(f"Expected frame {pos}, got {n}")
    yield fr.to_ndarray(format='bgr24')
    pos+=1
    if pos==start+cnt:return
   raise EOFError("Incomplete ending")
 if k in ('black','mark','logo','poster','fade','tail') or k.startswith('card'):
  if k=='black':im=np.zeros((1080,1920,3),np.uint8)
  elif k=='mark':im=brand()
  elif k=='logo':im=cv.imread('tmp/title.png')
  elif k=='tail':
   im=np.zeros((1080,1920,3),np.uint8);im[144:936,256:1664]=cv.resize(cv.imread('tmp/title.png'),(1408,792),interpolation=cv.INTER_AREA)
  elif k.startswith('card'):im=cv.imread('tmp/cards/'+k+'.png')
  else:im=cv.imread('aux/card12.png')
  assert im is not None,k
  for i in range(cnt):
   u=1.
   if k=='mark':u=marklevel(i)
   if k=='tail':u=min(1,(i+1)/30)
   if k=='fade':u=(cnt-i-1)/cnt
   yield im if u==1 else cv.convertScaleAbs(im,alpha=u)
  return
 push=b in freeze
 for j,(i,im) in enumerate(srcframes(o,b,range(cnt-4*push))):
  if a==5305:
   if j in {1,5,10,14,18,23,25,27,29,34,38,43,47,52,56,61,66,70}:
    im=realign(prev,im)
   prev=im
  if a==5379:
   if i in {3,9,16,23,30,37,45,52,60,67,75,82,90,100,109,117,126,134}:
    im=realign(prev,im)
   prev=im
  if a in shots_with_speech:
   if a in (5305,5379):im=im.copy()
   speak(a,j,im)
  if a==1000 and i<38:im=cv.convertScaleAbs(im,alpha=(i+1)/38)
  for f,h in zip(titles,[2855,3153,3446,3582,3750]):
   if ft(f)<=ft(a)+i<ft(h):im=game(im,f)
  yield im
 if push:
  for z in range(4):yield cv.imread(f'tmp/cards/push{freeze.index(b)+1}_{z}.png')
def render(j):
 m=chap.index(j);h=chap[m+1]
 st=time.time()
 filt=f'scale=out_color_matrix=bt709:flags=fast_bilinear,format=yuv420p,setsar=1,setpts=PTS+{ft(j)},ass=sub.ass,setpts=PTS-STARTPTS'
 ff=['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1920x1080','-r','60','-i','-','-filter_threads','1','-vf',filt,'-an','-threads','3','-c:v','libx264','-crf','15','-preset','veryfast','-maxrate','40M','-bufsize','68M','-video_track_timescale','60000','-color_primaries','bt709','-colorspace','bt709','-color_trc','bt709','-movflags','+faststart',f'aux/f{j}.mp4']
 pr=subprocess.Popen(ff,stdin=subprocess.PIPE)
 try:
  for i,o in enumerate(shots[:-1]):
   a=o[0]
   if not j<=a<h:continue
   b=shots[i+1][0]
   print(a,b,o[1],round(time.time()-st,1),flush=True)
   for u,y in enumerate(material(o,b)):
    assert y.shape==(1080,1920,3)
    pr.stdin.write(memoryview(y))
   assert u==ft(b)-ft(a)-1
 finally:pr.stdin.close();pr.wait()
 assert pr.returncode==0
 P(f'aux/f{j}.mp4').replace(f'aux/m{j}.mp4')
 print('Output',j,round(time.time()-st,1),flush=True)
if __name__=='__main__':
 for j in sys.argv[1:]:render(int(j))
