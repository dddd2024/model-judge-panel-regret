"""Offline verification of archived relationships. No original votes or network needed."""
from pathlib import Path
from fractions import Fraction as F
from statistics import mean,median
import json,hashlib,sys,subprocess,math
root=Path(__file__).resolve().parent
a=root/'archive'
def load(d,n):return json.loads((d/(n+'.json')).read_text(encoding='utf8'))
def verify(d,fname):
 for s in (d/fname).read_text(encoding='utf8').splitlines():
  h,n=s.split('  ',1);assert hashlib.sha256((d/n).read_bytes()).hexdigest()==h,n
def equal(x,y):return math.isclose(float(x),float(y),abs_tol=1.e-9,rel_tol=1.e-9)
def main():
 assert __debug__,'Enable Python assertions'
 verify(root,'SHA256SUMS')
 subprocess.run([sys.executable,'-B','verify_release.py'],cwd=root/'original',check=True)
 s=load(a,'panel_stats');front=load(a,'frontiers');c=load(a,'cohorts')['counts']
 tc=load(a,'tiecheck');rr=load(a,'repartition')['runs'];cases=load(a,'theory2')
 assert cases['negative_control']==265 and cases['affine_dimension']==4
 assert [y['regret'] for y in cases['cases']]==['7/75','2/25','39/500','12/125']
 assert len(front)==load(a,'decision_run')['records']
 groups=['A','B','C','D1','E','F'];ct=positive=instances=0
 for k,y in s.items():
  rows=[r for r in front if (r['group']==k if k not in ['dev','held'] else r['group']=='A' and r['block']%2==int(k=='held'))]
  assert len(rows)==y['blocks'] and y['items']==len(rows)*6
  if k in c:assert c[k]['blocks']==len(rows)
  assert sum(r['tables'] for r in rows)==y['tables']
  assert sum(r['positive'] for r in rows)==y['positive']
  assert sum(r['ambiguity'] for r in rows)==y['amb']
  assert sum(r['positive'] and r['ambiguity'] for r in rows)==y['amb_positive']
  assert sum(r['paired450']<0<r['post450'] for r in rows)==y['bad']
  assert sum(r['post450']<0<r['paired450'] for r in rows)==y['opp']
  assert sum(r['paired450']==0 for r in rows)==y['tieD']
  assert F(sum(r['paired450']for r in rows),450)==F(y['paired'])
  assert F(sum(r['post450']for r in rows),450)==F(y['post'])
  bu,bq,bz=map(F,y['original']);d=min(bu,bq);ref=(339*bu+384*bq+34*bz)/757
  assert F(y['frozen'])==bu-ref
  assert F(y['adaptive'])==d+F(169,757)*min(0,bz-d)-ref<=0
  for r in rows:
   assert r['lo']<=r['paired450']<=r['hi']
   assert r['ambiguity']==(r['lo']<0<r['hi'])
   assert (not r['common'])==bool(r['positive'])==(F(r['full_lower'])>0)
   assert sum(map(F,r['support'].values()))==1
   assert F(r['full_lower'])==F(r['full_upper'])
   assert equal(F(r['full_upper']),r['values']['full'][1])
   assert all(-1.e-12<=o<=w+1.e-12 for o,w in r['values'].values())
   for mode,(obs,worst) in r['values'].items():
    if not mode.endswith('_2'):assert worst+1.e-11>=r['values']['full'][1]
    else:assert worst+1.e-11>=r['values']['minimax_2'][1]
  for rule,m in y['policies'].items():
   for j,key in enumerate(['observed','worst']):
    v=[r['values'][rule][j] for r in rows]
    for f,name in [(mean,'mean'),(median,'median'),(max,'max')]:assert equal(f(v),m[key][name])
  if k in groups:
   ct+=len(rows);positive+=y['positive'];instances+=y['tables']
   assert tc[k]['labeled']==y['tables']
   for mode in ['pure','full']:
    lo,hi=tc[k][mode+'_range']
    assert lo-1.e-9<=y['policies'][mode]['observed']['mean']<=hi+1.e-9
   print(k,y['blocks'],y['positive'],y['amb'],y['tables'])
 assert (ct,positive,instances)==(244,134,64607)
 for tag,v in rr.items():
  assert len(v['positive'])==100 and equal(mean(v['positive']),v['stats']['mean'])
 for k in 'AB':
  for mode in ['fixed','eligible']:
   ob=load(a,'sens_'+k+'_'+mode)
   for key,vals in ob['replicates'].items():
    stats=ob['summary'][key]
    assert len(vals)==(100 if key in ['amb','point']else 1000)
    assert equal(mean(vals),stats['mean'])
    assert sum(x<0 for x in vals)==stats['negative']
    assert sum(x==0 for x in vals)==stats['zero']
 print('Verified all follow-up settings, classified blocks, stored bounds, policy summaries and partition checks.')
if __name__=='__main__':main()
