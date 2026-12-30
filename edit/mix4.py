from spoken import *
import numpy as np,scipy.signal as sig
from scipy.ndimage import gaussian_filter1d
import subprocess as sp
F=48000; N=8932*1600-83*800
def smp(t):return round(t*F)
def rms(z):return np.sqrt(np.mean(z**2))
def ramp(v,A,B):
 v[:smp(A)]*=np.linspace(0,1,smp(A),dtype='float32').reshape((-1,)+(1,)*(v.ndim-1))
 v[-smp(B):]*=np.linspace(1,0,smp(B),dtype='float32').reshape((-1,)+(1,)*(v.ndim-1))
def mastervoice():
 dry=np.zeros(N,'float32');duck=np.zeros(N,'float32')
 for j,(t,p,l,h,loud) in enumerate(items):
  raw,r=sf.read(p,dtype='float32')
  v=raw[round(l*r):round(h*r)]
  if r!=F:v=sig.resample_poly(v,F,r)
  if v.ndim>1:v=v.mean(axis=1)
  v=sig.sosfilt(sig.butter(2,75,fs=F,btype='highpass',output='sos'),v).astype('float32')
  ramp(v,.015,.060 if "repay" in p else .028)
  d=1920
  env=np.sqrt(np.mean(np.pad(v**2,(0,-len(v)%d)).reshape(-1,d),axis=1))
  ref=np.percentile(env,79)
  v*=loud/max(ref,.005)
  levels=gaussian_filter1d(np.maximum(.74,env/max(ref,.005)),.95)
  v*=np.interp(np.arange(len(v)),np.arange(len(env))*d+d//2,levels**-.48)
  x=np.maximum(0,abs(v)-.55);v=np.sign(v)*(np.minimum(.55,abs(v))+.229*np.tanh(x/.229))
  a=smp(t);b=a+len(v)
  dry[a:b]+=v
  print(j+1,p,round(t-32,3),round(b/F-32,3),round(rms(v),3),round(np.max(abs(v)),2),flush=True)
  att=smp(.11);rel=smp(.19)
  if t<56:continue
  duck[a-att:b+rel]=np.maximum(duck[a-att:b+rel],np.interp(np.arange(a-att,b+rel),[a-att,a-1100,b+80,b+rel],[0,1,1,0]))
 sf.write('aux/dialogue.flac',dry[960*1600:960*1600+ft(chap[-1])*800],F,subtype='PCM_24')
 # Early reflections in a modest stereo room.
 out=np.repeat(dry[:,None],2,axis=1)
 rng=np.random.default_rng(849)
 for ch in (0,1):
  sec=np.arange(smp(.39))/F
  z=rng.normal(0,1,len(sec))*np.exp(-sec*15.5)
  z=sig.sosfilt(sig.butter(2,[170,7000],btype='bandpass',fs=F,output='sos'),z)
  z[:smp(.03)]=0
  z*=.058/np.sqrt(np.sum(z*z))
  z[smp(.017+ch*.006)]+=.051
  z[smp(.053-ch*.008)]+=.037
  out[:,ch]+=sig.oaconvolve(dry,z.astype('float32'))[:N]
 return out,duck
def music(duck):
 s=np.frombuffer(sp.check_output(['ffmpeg','-v','error','-i','s/original14.webm','-map','0:a:0','-ar','48000','-ac','2','-f','f32le','-']),dtype='<f4').reshape(-1,2)
 from sync14 import conform
 s=conform(s)
 mix=np.zeros((N,2),'float32')
 a=2681760
 end=min(len(s),smp(230.28),N-a)
 mix[a:a+end]=s[:end]
 ramp(mix[a:a+end],.050,.64)
 measure=rms(mix[smp(86):smp(283)])
 print('music source rms, peak',measure,np.max(np.abs(mix)))
 mix*=.143/measure
 duck=duck*duck*(3-2*duck)
 for x in range(0,N,F*5):
  r=mix[x:x+F*5];d=duck[x:x+F*5]
  mid=r.mean(axis=1)
  r*=(1-.205*d[:,None]);r-=.075*(mid*d)[:,None]
 return mix
if __name__=='__main__':
 voice,duck=mastervoice()
 m=music(duck)
 air,r=sf.read('aux/air.wav',dtype='float32');assert r==F and len(air)==N
 m+=voice;m+=air;m=m[960*1600:960*1600+ft(chap[-1])*800]
 print('pre RMS peak',rms(m),np.max(abs(m)),np.mean(abs(m)>.91))
 p=sp.Popen(['ffmpeg','-y','-v','error','-f','f32le','-ar','48000','-ac','2','-i','-','-af','alimiter=limit=0.91:attack=4:release=90:level=0:latency=1','-c:a','pcm_s24le','aux/mix.wav'],stdin=sp.PIPE)
 p.stdin.write(memoryview(m));p.stdin.close();assert p.wait()==0
 assert sf.info('aux/mix.wav').frames==ft(chap[-1])*800
