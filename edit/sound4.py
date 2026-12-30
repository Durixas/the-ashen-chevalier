from pathlib import Path
import sys
sys.dont_write_bytecode = True
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
import soundfile as sf

SR = 48000
N = 8932 * (SR // 30)
END = N / SR
rng = np.random.default_rng(441102)
out = np.zeros((N,2), np.float32)
def ns(s): return int(round(s * SR))
def tvec(s): return np.arange(ns(s)) / SR
def db(x): return 10.**(x/20.)
def level(x): return 20*np.log10(max(1e-12,float(x)))
def peak(x): return np.max(np.abs(x))
def rms(x): return np.sqrt(np.mean(x*x))
def env(t,a,b,c):
    # Raised-cosine attack with the maximum at b, and a soft release to c.
    u=np.minimum((t-a)/(b-a),(c-t)/(c-b))
    return .5-.5*np.cos(np.pi*np.clip(u,0.,1.))
def edge(t,at,length):
    return .5-.5*np.cos(np.pi*np.clip((t-at)/length,0.,1.))
def filt(x,lo,hi,order=2):
    return sosfilt(butter(order,[lo,hi],btype='bandpass',fs=SR,output='sos'),x)
def grain(t,lo,hi,order=2):
    x=filt(rng.standard_normal(len(t)),lo,hi,order)
    return x/(rms(x)+1e-10)
def drift(t,rate):
    # Irregular, interpolated turbulence peaks.
    z=t*rate
    p=np.floor(z).astype(int)
    r=rng.uniform(-1.,1.,p[-1]+2)
    w=.5-.5*np.cos(np.pi*(z-p))
    return r[p]*(1-w)+r[p+1]*w
def put(at,clip):
    p=ns(at)
    i=max(0,-p)
    j=min(len(clip),N-p)
    if i<j: out[p+i:p+j]+=clip[i:j]
def atmosphere(a,b,fi,fo,target,bands,swells):
    t=tvec(b-a)
    y=np.zeros((len(t),2))
    for lo,hi,gain,width,rate in bands:
        # Mid/side air with a largely mono low end so the room survives mono.
        mid=grain(t,lo,hi,3)
        side=grain(t,lo,hi,3)*width
        gust=gain*(1+.29*drift(t,rate)+.075*drift(t,rate*5.2))
        y[:,0]+=(mid+side)*gust
        y[:,1]+=(mid-side)*gust
    w=np.ones_like(t)
    for beg,top,last,amt in swells: w+=amt*env(t,beg,top,last)
    w*=edge(t,0,fi)*(1-edge(t,b-a-fo,fo))
    y*=w[:,None]
    y*=db(target)/rms(y)
    put(a,y)

def response(rt,lead,hi):
    t=tvec(rt)
    ir=np.zeros((len(t),2))
    for channel in range(2):
        q=grain(t,124,hi,3)
        tail=q*np.exp(-6.91*t/rt)*edge(t,lead,.026)*(1-edge(t,rt*.85,rt*.15))
        tail*=.72/np.linalg.norm(tail)
        for i,g in enumerate([.45,-.29,.24,.20,-.13,.09]):
            d=lead+(i**1.18)*rt*.012+rng.uniform(0,.0037)
            tail[ns(d)]+=g*rng.uniform(.72,1.17)
        ir[:,channel]=tail
    return ir
rooms={'field':response(.72,.047,1650),'hall':response(2.08,.038,2490),
       'study':response(.41,.009,2300),'far':response(1.13,.029,3000)}
def spot(at,x,limit,pan=0.,room=None,send=.13):
    # Peak is for the complete sound, including its reflections.
    gains=np.sqrt([1.-pan,1.+pan])
    if room:
        ir=rooms[room]
        y=np.stack([fftconvolve(x,h) for h in ir.T],axis=1)
        y*=send
        y[:len(x)]+=x[:,None]*gains
    else:
        y=x[:,None]*gains
    put(at,y*(db(limit)/(peak(y)+1e-10)))

def drag(at,duration,limit,pan,room,thick=.5):
    # Cloth, wool and leather. A long layer runs underneath the individual folds.
    t=tvec(duration)
    fold=1+.42*drift(t,19)+.19*drift(t,49)
    x=(grain(t,154,493)*thick+grain(t,388,1320)*.56+
       grain(t,1530,4250)*.21+grain(t,4280,8300)*.076)
    x*=fold*(env(t,0,.35*duration,.68*duration)+.6*env(t,.38*duration,.7*duration,duration))
    spot(at,x,limit,pan,room,.107)
def scuff(at,dur,limit,pan):
    # Dry ice grains give under pressure. No continuous high hiss.
    t=tvec(dur)
    p=rng.uniform(size=len(t))
    powder=filt((p<.0045)*rng.standard_normal(len(t)),840,4440,2)
    x=.37*powder/rms(powder)+grain(t,280,1150,3)+.5*grain(t,89,285)
    x*=env(t,0,.22*dur,dur)*(1+.4*drift(t,42.))
    spot(at,x,limit,pan,'field',.095)
def knock(at,limit,pan=0.,room='study',size=1.,send=.15):
    t=tvec(.68*size)
    u=t/size
    body=grain(t,70/size,260/size)*np.exp(-u*21)
    skin=grain(t,365/size,1900/size)*np.exp(-u*76)
    impulse=np.sin(2*np.pi*(66*u+1.13*(1-np.exp(-64*u))))*np.exp(-u*15)
    x=(.66*body+.7*skin+impulse)*edge(u,0,.0026)
    spot(at,x,limit,pan,room,send)
def shift(at,pre,post,limit,pan,room,body=1.):
    # Air moves laterally on the cut, from a broad rumble to a short narrow swish.
    t=tvec(pre+post)
    rise=edge(t,0,pre)
    x=grain(t,52,230,3)*body*env(t,0,pre,len(t)/SR)
    x+=grain(t,320,980,2)*(.22+.17*rise)*env(t,pre*.31,pre,pre+post*.7)
    x+=grain(t,1000,4320)*.16*env(t,pre*.76,pre,pre+.41*post)
    x*=1+.13*drift(t,13.)
    spot(at-pre,x,limit,pan,room,.28)
def ring(at,limit,pan,room='hall',length=1.,dull=False):
    # A struck metal edge or loose buckle, modelled with irregular, rapidly
    # damped modes. There is no musical pitch grid.
    t=tvec(.66*length)
    u=t/length
    ratio=rng.uniform(.89,1.17)*(.63 if dull else 1.)
    x=grain(t,1410,7600)*.66*np.exp(-u*106)
    for amp,f,fall in [(.48,865,15),(.37,1460,21),(.4,2267,24),
                       (.21,2978,32),(.17,4201,29),(.12,6360,49)]:
        x+=amp*np.sin(2*np.pi*f*ratio*t+rng.uniform(-3.,3.))*np.exp(-u*fall)
    spot(at,x*edge(u,0,.0009),limit,pan,room,.29)
from fight4 import hits
def action(f,k):
 at=f/30;pan=rng.uniform(-.39,.39)
 if k=='lock':
  ring(at,-18.3,pan,'field',.85,False)
  drag(at,.27,-22.3,pan,'field')
 if k=='step':
  knock(at,-17.2 if f<7300 else -11,pan,'field',.83)
  scuff(at-.018,.125,-24.,pan)
 if k=='wind':shift(at,.46,.55,-15,pan,'far',1.12)
 if k=='slash':
  shift(at,.136,.18,-9.1,pan,'field',.53)
  ring(at-.06,-18,pan,'field',.85,False)
 if k in ('steel','blast','hit'):
  knock(at-.003,-8.2,pan*.4,'far',1.51 if k=='blast' else 1.15)
  if k!='hit':ring(at,-12.7,pan,'hall',1.8,True)
  if k=='blast':
   t=tvec(1.56)
   y=grain(t,44,221)*np.exp(-t*3.8)+.48*grain(t,377,1690)*np.exp(-t*6.11)+.2*grain(t,1600,7210)*np.exp(-t*12)
   spot(at-.004,y*edge(t,.0,.009),-8.6,pan,'hall',.22)
  else:shift(at-.028,.117,.18,-13.,-pan,'field')
if __name__=='__main__':
 sky=[(62,158,.62,.15,.6),(140,438,.69,.41,.77),(361,1218,.24,.7,1.3),(1720,5203,.066,.7,2.12)]
 atmosphere(32.03,56.925,1,.49,-41,sky,[(.67,2.14,5,.73),(9,11.71,16,.45),(18,20,22,.3)])
 atmosphere(63.97,81.57,.36,1.,-35.5,sky,[(1,5.17,10,.69)])
 atmosphere(85.4,91.5,.09,1,-32.7,sky,[(.1,.88,3.6,.47)])
 atmosphere(253.65,271.1,.36,2.,-38,sky,[(1,3,6,.63)])
 drag(33.16,.782,-28,-.21,'far')
 drag(36.17,.66,-32,.18,'far')
 drag(44.82,.49,-31,.13,'far')
 drag(50.48,.45,-29,.06,'far')
 for f in range(2563,2709,14):
  knock(f/30,-25,-.16,'field',1.22);knock(f/30+.112,-27,-.06,'field',.82)
 for f,k in [(2098,'wind'),(2594,'wind'),(2744,'step'),(2763,'step'),(2843,'wind'),(3493,'wind'),(3629,'wind'),(4066,'wind'),(4105,'wind'),(4168,'slash'),(4214,'steel'),(4335,'wind'),(4360,'wind'),(4383,'blast'),(4590,'wind'),(5492,'step'),(5790,'wind'),(5999,'wind'),(6054,'slash'),(6095,'wind'),(6184,'wind'),(6228,'wind'),(6429,'wind'),(6440,'steel'),(6456,'slash'),(6488,'wind'),(6504,'slash'),(6527.5,'blast'),(6608,'wind'),(6651,'lock')]+hits:action(f,k)
 for at,pan,gain,length in [(3879,.16,-16.4,.61),(3896,.09,-25,.43),(3997,.14,-15.2,.61),(4036,-.23,-20.3,.33)]:
  ring(at/30,gain,pan,'field',length,False)
  knock(at/30,-25.,pan,'field',.47)
 knock(2998.5/30,-15.,.1,'far',1.33)
 drag(5941/30,.34,-24,.15,'far')
 knock(6269.5/30,-19,-.09,'field',.6)
 from cut import freeze
 for f in freeze:shift((f-1)/30,.088,.087,-21.6,rng.uniform(-.32,.32),'field')
 # The practice blade crosses the camera at 52.70 s in the dawn take.
 shift(3698.5/30,.121,.152,-19.8,.14,'field',.66)
 sf.write('aux/air.wav',np.concatenate([out[:2520*1600-66400],out[2520*1600:]]),SR,subtype='PCM_24')
