import os,sys,shutil,csv,hashlib
from pathlib import Path
root=Path(sys.argv[1]);song=Path(sys.argv[2])
sources=list(root.rglob('*.mkv'))
for name,original,size in list(csv.reader(open('Media.csv',encoding='utf-8-sig')))[1:]:
 p=Path(name)
 if p.exists():
  if p.stat().st_size!=int(size):raise ValueError('Size mismatch: '+name)
  continue
 opts=[f for f in ([song]if name=='s/original14.webm' else sources)if (f.name==original or name=='s/original14.webm') and f.stat().st_size==int(size)]
 if not opts:raise FileNotFoundError(original)
 if name=='s/original14.webm' and hashlib.file_digest(open(song,'rb'),'sha256').hexdigest()!='a9c6c00e8775d8b337040f36cb883edb5fb549f5fbba2e264554c215da397f0a':raise ValueError('Check original audio file')
 p.parent.mkdir(exist_ok=True,parents=True)
 try:os.link(opts[0],p)
 except OSError:
  with p.open('xb')as out,opts[0].open('rb')as src:shutil.copyfileobj(src,out)
 print(name,opts[0])
