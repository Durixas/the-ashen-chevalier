from pathlib import Path
from subprocess import run
import sys
from cut import chap
for d in ('tmp/cards','aux','pix','ram','tmp/masks'):Path(d).mkdir(parents=True,exist_ok=True)
for step in ['spoken.py','castplate.py','title.py','sound4.py','mix4.py','render.py '+' '.join(map(str,chap[:-1])),'join.py Rean18-rebuild.mp4']:
 run([sys.executable,'-X','utf8']+step.split(),check=True)
