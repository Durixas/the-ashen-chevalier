from seq3 import x,h,U,W,live,freeze,crops,cast,end,opens,eras as base,ending
cast=[(a,k,t-r*(2 if a in (4640,5305,5379) else 1)/60-(.10 if a==5305 else 0.) if a in live else t,r,c) for a,k,t,r,c in cast]
def n(f,j,t,r=1,c=W):return x(f,'n'+str(j),t,r,c)
def ft(f):
 return round(2*(f-960))-(83 if f>=2562 else 0)
def clock(f):return ft(f)/60
eras=base[:6]+[
 n(2855,4,201.32,1,(246,106,320)),n(2878,4,229.63,1.15),n(2914,4,251.50,1,(240,141,346)),n(2951,5,60.56,1.04),
 n(3005,5,67.88,1,(263,157,357)),n(3083,5,72.31,1,W)]+[x(3153,10,9.561,1,(242,111,356)),x(3208,10,49.63,1,U),x(3266,10,164.491666667),x(3376,10,209.805,1,(207,106,323))]+[
 n(3446,11,131.56,1.12),n(3472,12,19.92,1,(230,108,343)),n(3509,11,141.37,1,(240,112,358)),
 n(3582,24,108.71,1,(246,111,340)),n(3620,25,20.95,1,(166,109,322)),n(3656,25,51.28,1,(240,129,431))]
from act import first
from act import story,approach
import fight4
from finale import epilogue
shots=opens+eras+first+cast+story+approach+fight4.shots+epilogue+end
# These source cuts landed exactly midway between two 60p MKV pictures.
# Anchor to the second one. The edit points and audio remain unchanged.
halfway={3208, 6154, 5011, 3862, 4125, 6214, 4935, 3153, 4064, 2018, 8310, 4336, 2161}
shots=[(a,k,t+(1/120 if a in halfway else 0),r,c) for a,k,t,r,c in shots]
chap=[960,1918,2562,3153,3750,4640,5490,6422,6773,7610,8222,8535,8742]
if __name__=='__main__':
 for i,o in enumerate(shots[:-1]):
  a,k,t,r,c=o; b=shots[i+1][0];assert a<b,o
  print(a,b,k,t,r,c,round(clock(a),4),ft(a),ft(b)-ft(a))
