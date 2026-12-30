import sys
from core import *
from print3 import *
# Original frame, horizontal focal point, vertical focal point, field of view.
frame=[(334,112,176),(214,97,202),(229,104,302),(165,90,182),(230,104,292),(186,115,243),(242,123,348),(319,114,238),(239,110,315),(179,107,248),(334,90,188),(309,124,-338)]
copy=[
 ('REAN','リィン・シュバルツァー','SCHWARZER','rb','b71e0a',570,980,1.),
 ('CROW','クロウ・アームブラスト','ARMBRUST','lb','252091',647,937,1.),
 ('ALISA','アリサ・ラインフォルト','REINFORD','lb','400a88',729,920,1.1),
 ('TOWA','トワ・ハーシェル','HERSCHEL','lt','7b9955',600,755,.86),
 ('JUNA','ユウナ・クロフォード','CRAWFORD','lb','c1939a',601,811,.935),
 ('ALTINA','アルティナ・オライオン','ORION','lb','837674',730,670,1.04),
 ('ASHEN KNIGHT','ヴァリマール','VALIMAR','lb','d39222',777,787,.79),
 ('YUN','ユン・カーファイ','KA-FAI','rb','814639',444,677,.946),
 ('CLAIRE','クレア・リーヴェルト','RIEVELDT','rb','9b3574',759,920,.98),
 ('RUFUS','ルーファス・アルバレア','ALBAREA','lt','355b99',795,897,.935),
 ('GILIATH','ギリアス・オズボーン','OSBORNE','rb','211d24',770,914,1.03),
 ('','','','','ce5008',0,0,0)]
def ink(j,plate=False):
 im=cv.imread(f'cards/base{j}.png');m=cv.imread(f'tmp/masks/key{j}.png',0)
 c=frame[j-1]
 X,Y,L=c
 x0,y0=round(4*X-2*L),round(4*Y-1.125*L)
 x1,y1=round(4*X+2*L),round(4*Y+1.125*L)
 if not plate:
  im=crop(im,c,1920);m=crop(m,c,1920)
  x0,y0,x1,y1=0,0,1920,1080
 g=cv.cvtColor(im,cv.COLOR_BGR2GRAY).astype(np.float32)
 # push contrast at strand width, retaining detail in dark cloth
 diff=g-cv.GaussianBlur(g,(0,0),2.05)
 smooth=cv.resize(cv.GaussianBlur(cv.resize(g,(320,180)),(0,0),3.8),(1920,1080))
 v=g[y0:y1,x0:x1][m[y0:y1,x0:x1]>192];p,q=np.percentile(v,[4.,98.])
 l=(g-p)/max(q-p,71)
 rnd=np.random.default_rng(j+83)
 n=rnd.standard_normal((1080,1920),dtype=np.float32)
 y,x=np.ogrid[:1080,:1920]
 screen=(np.sin((x*1.30+y*.76))*np.sin((x*.76-y*1.30))).astype('float32')
 ink=np.clip((l-.02)*.92+(g-smooth)*.0029+diff*.004+.01,0,1)**1.23
 if j in (3,5,6,7):ink=ink**.712
 ink=np.clip(ink+(screen*.089+n*.042)*(.48+np.sin(ink*np.pi)*.61),0,1)
 dots=[(14,5,4),(47,20,15),(87,52,43),(159,126,113),(233,215,208),(255,249,247)]
 lut=np.uint8(np.stack([np.interp(np.arange(256),[0,42,88,145,218,255],a) for a in zip(*dots)],axis=1))
 fg=lut[np.uint8(ink*255)]
 col=copy[j-1][4];bgr=np.float32(list(bytes.fromhex(col))[::-1])
 bg=cv.GaussianBlur(g,(7,7),1.15)
 if j==7:
  # Leave the distant carriage in the plate, soften its stencilled number beside the crest.
  yy,xx=np.ogrid[:1080,:1920]
  if not plate:
   X0,Y0,field=frame[j-1]
   xx=xx*(field/480)+4*X0-2*field
   yy=yy*(field/480)+4*Y0-1.125*field
  fall=np.clip((1.15-((xx-1256.)/74.)**2-((yy-366.)/54.)**2)*2.8,0.,1.)
  bg=(bg*(1.-fall)+147.*fall).astype('float32')
  bg=cv.resize(cv.GaussianBlur(cv.resize(bg,(240,135),interpolation=cv.INTER_AREA),(0,0),1.10),(1920,1080),interpolation=cv.INTER_CUBIC)
 statistics=bg[y0:y1,x0:x1]
 bg=(bg-statistics.mean())/(statistics.std()+1.)
 bg=bg*(.075 if j==12 else .227)+1.
 bg+=n*.039+(screen*.033)
 bg=bg[:,:,None]*bgr[None,None,:]
 bg+=np.maximum(0,(bg.max(axis=2)-bgr.max())*.54)[:,:,None]
 if plate: x=(x-x0)*1920/(x1-x0)
 if j in (2,3,4,5,6,7,9,10,11):
  left=copy[j-1][3][0]=='l'
  X=x/1920 if left else (1919-x)/1920
  block=np.clip((.68-X)/.32,0,1)
  bg=bg*(1.-block[:,:,None]*(.39 if j in (4,5,6,7,9) else .14))
  if j in (4,5,9):bg=.57*bg+.43*(bgr*(.69+n[:,:,None]*.045))
 if j==7:bg=.53*bg+.47*(bgr*(.71+n[:,:,None]*.049+screen[:,:,None]*.026))
 if j in (4,5):
  soft=cv.resize(cv.GaussianBlur(cv.resize(bg,(96,54)),(0,0),4),(1920,1080))
  bg=.91*soft+.09*bg+bgr*(.036*n[:,:,None]+.024*screen[:,:,None])
 blend=m.astype(np.float32)[:,:,None]*(1/255)
 a=np.uint8(np.clip(fg*blend+(1.-blend)*bg,0,255))
 return a
def card(j):
 a=ink(j)
 if j!=12:
  first,jp,second,side,col,w0,w1,f=copy[j-1]
  glyphs=[]
  def put(m,y,col):
   x=24 if side[0]=='l' else 1896-m.shape[1]
   glyphs.append((x,y,m,col))
  def letter(m,y,col):
   w=m.shape[1];x=24 if side[0]=='l' else 1896-w
   part=a[y:y+len(m),x:x+w]
   sh=cv.GaussianBlur(m,(15,15),4).astype('float32')/255
   part[:]=np.uint8(part*(1.-sh[:,:,None]*.43))
   a1=m[:,:,None].astype('float32')/255
   part[:]=np.uint8(part*(1-a1)+np.float32(col)*a1)
  h=round(257*f);hj=round(106*f);d=round(21*f)
  if j==5:
   yy,xx=np.ogrid[:1080,:1920]
   a[:]=np.uint8(a*(1.-.59*np.clip((1100-xx)/300,0,1)*np.clip((yy-700)/150,0,1))[:,:,None])
  y=21 if side[1]=='t' else 1059-2*h-hj-d*2
  for z,w,yy in [(first,w0,y),(second,w1,y+h+hj+2*d)]:
   put(glyph(z,w,h,False,4),yy,[254,254,251])
  put(glyph(jp,min(max(w0,w1),len(jp)*hj),hj,True,4),y+h+d,[65,182,234])
  title=np.zeros((1080,1920),np.uint8)
  for x,y,m,col in glyphs: title[y:y+m.shape[0],x:x+m.shape[1]]=m
  title=cv.resize(title,(480,270),interpolation=cv.INTER_AREA)
  title=cv.dilate(title,cv.getStructuringElement(cv.MORPH_ELLIPSE,(8,8)))
  title=cv.resize(cv.GaussianBlur(title,(29,29),4.2),(1920,1080))
  # Keep white coats, gold reflections and edge highlights behind the type legible.
  luma=cv.cvtColor(a,cv.COLOR_BGR2GRAY).astype(np.float32)
  dim=np.clip((luma-67)/130,0,1)*(.65 if j==7 else .59)
  a=np.uint8(a*(1-dim*title/255)[:,:,None])
  for x,y,m,col in glyphs: letter(m,y,col)
 cv.imwrite('tmp/cards/card%d.png'%j,a,[16,2])
 cv.imwrite('tmp/masks/c%d.jpg'%j,cv.resize(a,(600,338),interpolation=3),[1,98])
def pan(j,im=None):
 # Live crop to frozen page over 4 x 60Hz frames. Evaluate each shutter in native coordinates.
 x,y,w=crops[j-1];u,v,z=frame[j-1]
 src=cv.imread(f'cards/base{j}.png')
 plate=ink(j,plate=True)
 for q in [1,2,3,4]:
  progress=q*.2; alpha=progress*progress*(3-2*progress)
  src2=cv.addWeighted(src,1-alpha,plate,alpha,0)
  dest=np.zeros((1080,1920,3),'uint16')
  for k in range(13):
   dt=(k-6)*.008
   u0=progress+dt
   t=u0*u0*(3.-2*u0)
   X,Y,L=[b+(f-b)*t for b,f in zip((x,y,w),(u,v,z))]
   zoom=480/L
   T=np.float32([[zoom,0,959.5-(4*X-.5)*zoom],[0,zoom,539.5-(4*Y-.5)*zoom]])
   dest+=cv.warpAffine(src2,T,(1920,1080),flags=cv.INTER_LINEAR)
  yield cv.convertScaleAbs(dest,alpha=1/13)
if __name__=='__main__':
 for j in map(int,sys.argv[1:] or range(1,12)):
  card(j)
  for k,im in enumerate(pan(j)):
   assert cv.imwrite(f'tmp/cards/push{j}_{k}.png',im,[16,1])
  print(j,flush=True)
