"""Post hoc diagnostic for the full template family. Same partition keys, no repeated U/P endpoint."""
from audit_core import *
from rosters import panels,group
from sensitivity import sample
def canon(x,z):
 rows,cols=margins(x)
 return tuple(sorted(zip(rows,ar(z)),key=lambda t:(min(t[0],6-t[0]),t))),tuple(sorted(cols))
@lru_cache(None)
def choices(a):
 return [(sum(1<<u for u in S),tuple(int(i in S) for i in range(6)))for S in combinations(range(6),a)]
def positive(state):
 rows,col=state
 # A common minimizer remains only if it survives every compatible row table.
 values={}
 for i,j in pairs(6):
  a,b=rows[i];d,c=rows[j]
  values[i,j]={k:pairdata(a,d,k,b,c)[2]for k in range(max(0,a+d-6),min(a,d)+1)}
 x=[0]*6;alive=np.ones(K,dtype=bool)
 def walk(j,left,s):
  if j==5:
   if sum(left)!=rows[j][0]:return False
   y=mask(left)
   v=s+sum(values[i,j][(y&x[i]).bit_count()]for i in range(j))
   alive[:] &= v==v.min()
   return not alive.any()
  for y,t in choices(rows[j][0]):
   r=[a-b for a,b in zip(left,t)]
   if min(r)<0 or max(r)>5-j:continue
   x[j]=y
   v=s+sum(values[i,j][(y&x[i]).bit_count()]for i in range(j))
   if walk(j+1,r,v):return True
  return False
 return int(walk(0,col,0))
def run():
 oldfiles();start=now();t=time.process_time();tab=load('rosters');prev=load('frontiers')
 cached={}
 for k,grp in tab.items():
  for row,obs in zip(grp,[r for r in prev if r['group']==k],strict=True):
   key=canon(row['M'],row['z']);val=obs['positive']
   assert cached.setdefault(key,val)==val
 n0=len(cached)
 raw=panels()[0];out={}
 for k in ('A','B','C','D1','E','F'):
  for mode in (['fixed','eligible'] if k in ['A','B'] else ['fixed']):
   g={d:[mask(r) for r in v[:(len(v)//6*6 if mode=='fixed' else len(v))]] for d,v in raw[k].items()}
   numbers=[]
   for j in range(100):
    cnt=0
    for v in sample(g,mode,k,j):
     for h in range(0,len(v)-5,6):
      vals=v[h:h+6]
      state=canon([r&63 for r in vals],mask(r>>6 for r in vals))
      if state not in cached:cached[state]=positive(state)
      cnt+=cached[state]
    numbers.append(cnt)
   from sensitivity import mstat
   out[k+'_'+mode]=dict(positive=numbers,stats=mstat(numbers))
   print(k,mode,out[k+'_'+mode]['stats']['mean'],len(cached),round(time.process_time()-t,2),flush=True)
 save('repartition',dict(start=start,end=now(),reused=n0,total=len(cached),runs=out))
if __name__=='__main__':
 assert not Path('repartition.json').exists()
 run()
