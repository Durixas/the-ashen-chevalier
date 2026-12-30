from cut import *
import av
from pathlib import Path
from fractions import Fraction as F
import sys,subprocess as sp
import hashlib,numpy as np
def join(names,out):
 N=0
 with av.open(out,'w',options={'movflags':'+faststart','video_track_timescale':'60000'}) as dest:
  for j in names:
   with av.open('aux/m%d.mp4'%j,options={'ignore_editlist':'1'})as src:
    v=src.streams.video[0]
    if not N:
     dst=dest.add_stream_from_template(v);dst.time_base=F(1,60000)
     hdr=v.codec_context.extradata
    assert hdr==v.codec_context.extradata,j
    count=ft(chap[chap.index(j)+1])-ft(j);seen=[];dts=[]
    for k,p in enumerate(src.demux(v)):
     if p.pts is None:continue
     if not k: base=p.pts
     ts=(p.pts-base)*v.time_base*60
     assert ts.denominator==1 and 0<=int(ts)<count,(ts,count)
     pkt=av.Packet(bytes(p));pkt.stream=dst;pkt.time_base=F(1,60000)
     pkt.pts=(N+int(ts))*1000;pkt.dts=(N+k-2)*1000;pkt.duration=1000;pkt.is_keyframe=p.is_keyframe
     dest.mux(pkt)
     seen.append(int(ts));dts.append(k)
    assert sorted(seen)==list(range(count)),(j,max(seen),len(seen),count)
    N+=count
 with av.open(out) as f:
  v=f.streams.video[0]
  assert v.frames==N and v.average_rate==60 and v.duration*v.time_base*60==N,(v.frames,N,v.average_rate,v.duration)
 print('60p',out,N,round(N/60,3))
def mux(outfile='tmp/rough.mp4'):
 join(chap[:-1],'tmp/pic.mp4')
 sp.run(['ffmpeg','-v','error','-y','-i','tmp/pic.mp4','-i','aux/mix.wav','-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-b:a','320k','-ar','48000','-metadata','title=THE ASHEN CHEVALIER | REAN SCHWARZER','-metadata:s:a:0','language=jpn','-movflags','+faststart','-video_track_timescale','60000',outfile],check=True)
if __name__=='__main__':mux(sys.argv[1] if len(sys.argv)>1 else 'tmp/rough.mp4')
