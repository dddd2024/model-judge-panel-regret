"""Check inputs before use, compare reconstructed archive when --results is supplied."""
from pathlib import Path
import json,sys,math,hashlib
root=Path(__file__).resolve().parent
a=root/'archive';w=root/'work'
def read(d,n):return json.loads((d/(n+'.json')).read_text(encoding='utf8'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def same(x,y):
 if isinstance(x,dict):
  assert x.keys()==y.keys()
  for k in x:
   if k not in ['start','end','time','utc','cpu']:same(x[k],y[k])
 elif isinstance(x,list):
  assert len(x)==len(y)
  for i,j in zip(x,y):same(i,j)
 elif isinstance(x,float):assert math.isclose(x,y,abs_tol=1e-8,rel_tol=1e-8)
 else:assert x==y
assert __debug__
assert sha(w/'score_input.json')==read(a,'coverage2')['input_sha256']
same(read(a,'coverage2')['headers'],read(w,'coverage2')['headers'])
finger=read(root/'original/archive','input_fingerprints')
for f,h in finger.items():assert sha(w/'prior'/f)==h,f
for line in (w/'design.lock').read_text().splitlines()[1:]:
 h,n=line.split();assert sha(w/n)==h,n
print('Archived inputs match.')
if '--results' in sys.argv:
 for f in a.glob('*.json'):
  if f.stem not in ['coverage2','decision_run']:same(read(a,f.stem),read(w,f.stem))
 print('Follow-up reconstruction verified.')
