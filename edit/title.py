from lockup import lettering
from print3 import *
from shutil import copyfile
bg=np.zeros((1080,1920,3),np.uint8)
logo=lettering(212,10,760)
h,w=logo.shape[:2];l=960-w//2;t=540-h//2
bg[t:t+h,l:l+w]=logo
cv.imwrite('tmp/title.png',bg)
copyfile('Stills/12.png', 'aux/card12.png')
