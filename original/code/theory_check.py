from panel_math import *
from pathlib import Path
from collections import defaultdict,Counter
import datetime,sys,time
def verify():
 start=time.process_time()
 r={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
 ar=Counter(); reps={}; hist=Counter()
 keys,mult,idx,profile=designs(3)
 for t in balanced((2,)*6,6,True):
  t0,w,ov=profiles(t)
  ar[(t0,w)]+=1
  assert 0<=t0<=3 and -3<=w<=0
  a=Counter(bits(t[i]&t[j]) for i,j in pairs)
  assert (a[0],a[1],a[2])==(9+t0,6-2*t0,t0)
 assert sum(ar.values())==7570 and all(ar[q] for q in [(0,0),(0,-3),(3,0),(3,-3)])
 r['template_profiles']={str(k):v for k,v in sorted(ar.items())}
 r['coordinates']={k:profiles(t) for k,t in named(3).items()}
 # On balanced tables k=0 or 3 contributes 9/225 and k=1,2 contributes -1/225.
 # Group tables by equality of their complementary triples. Keep all signed partitions.
 for x in balanced((3,)*6,6,False):
  k=Counter(bits(x[i]&x[j]) for i,j in pairs)
  u=k[0]+k[3];v=k[3]-k[0]
  assert -3<=v<=0 and u>=abs(v)
  hist[(u,v)]+=1
  part=tuple(min(a,a^63) for a in x)
  norm={};par=tuple(norm.setdefault(a,len(norm)) for a in part)
  reps.setdefault((u,v,par),x)
 assert sum(hist.values())==297200
 r['tables_by_state']={str(k):v for k,v in sorted(hist.items())};r['partitions']=len(reps)
 pool=[(x,b) for x in reps.values() for b in range(64)]
 m=moments(pool,3);d=m['den'];ij=m['idx']
 pref=np.array([p[0] for p in profile]); w=np.array([p[1] for p in profile])
 slopes=[]
 for i,((u,v,par),x) in enumerate(reps.items()):
  for b in range(64):
   row=i*64+b
   signs=[1-2*((b>>j)&1) for j in range(6)]
   t=sum(signs[j]*signs[k] for j,k in pairs)
   s=sum(signs[j]*signs[k] for j,k in pairs if par[j]==par[k])
   slope=F(10*s-t,225)
   assert gap450(x,b)==(450*slope,450*slope)
   assert 225*(m['paired'][row,ij['P']]-m['paired'][row,ij['U']])==d*(10*s-t)
   slopes.append((min(bits(b),6-bits(b)),slope))
   for j in range(len(keys)):
    h=F(9,5)+F(v,25)+F((3+2*v)*int(w[j]),75)
    g=F(27,25)+slope*F(int(pref[j]),3)
    cov=F(18,25)
    assert m['base'][row,j]==d*h
    # Perfect-replacement constants need not hold at other columns. Check differences.
    assert m['post'][row,j]-m['post'][row,ij['U']]==d*(g-F(27,25))
    assert m['twocov'][row,j]==m['twocov'][row,ij['U']]
    if b==0:
     assert m['post'][row,j]==d*g and m['twocov'][row,j]==d*2*cov
     assert m['paired'][row,j]==d*(g+h-2*cov)
 r['checked_partition_column_pairs']=len(pool)
 r['all_column_ranges']={}
 for i in range(4):
  sl=[v for k,v in slopes if i==k]
  r['all_column_ranges'][i]=[str(min(sl)),str(max(sl))]
 reg={}
 for u,v in sorted(hist):
  a=F(2*u-3,45);b=-F(3+2*v,25)
  regret=b*F(7,9)-min(0,a)-min(0,b)
  assert regret<=F(7,75)
  reg[str((u,v))]=str(regret)
 r['full_regret_by_state']=reg
 def maskrows(names):return [mask([int(e)-1 for e in q]) for q in names.split()]
 x=maskrows('123 123 123 456 456 456');y=maskrows('124 235 346 451 562 613')
 x2=maskrows('12 12 13 24 35 46');y2=maskrows('12 13 15 24 26 34')
 r['direct']={}
 for k,tab,z in [('X',x,0),('Y',y,0),('X2',x2,4),('Y2',y2,4)]:
  ds={p:brute(tab,z,t) for p,t in named(3).items()}
  tr=moments([(tab,z)],3)
  for name,vs in ds.items():
   assert vs==[F(int(tr[b][0,tr['idx'][name]]),tr['den']) for b in ['base','post','paired']]
  assert tuple((ds['P'][j]-ds['U'][j])*450 for j in [1,2])==gap450(tab,z)
  r['direct'][k]={p:list(map(str,v)) for p,v in ds.items()}
 r['cpu_s']=time.process_time()-start
 print(json.dumps(r,indent=1))
 Path('theory.json').write_text(json.dumps(r,indent=1)+'\n')
if __name__=='__main__':
 assert not Path('theory.json').exists()
 verify()
