"""Independent row-oriented audit and post hoc optimizer tie ranges, no minimax refit."""
from audit_core import *
from scipy.optimize import linprog
def generate(x):
 r,c=margins(x)
 opt=[[([int(j in S)for j in range(6)],sum(1<<j for j in S)) for S in combinations(range(6),count)] for count in r]
 order=sorted(range(6),key=lambda j:len(opt[j]))
 y=[0]*6
 def rec(pos,left):
  h=order[pos]
  if pos==5:
   if sum(left)==r[h]:y[h]=mask(left);yield y[:]
   return
  for v,a in opt[h]:
   nextv=[a-b for a,b in zip(left,v)]
   if min(nextv)<0 or max(nextv)>5-pos:continue
   y[h]=a
   yield from rec(pos+1,nextv)
 return list(rec(0,c))
def kernel():
 states=[(set(t),j) for t in combinations(range(6),2) for j in range(6) if j not in t]
 n=len(states)
 delta=np.array([[int(sum((x>>a)&1 for a in t)+(x>>6)>1)-int(sum((x>>a)&1 for a in t|{j})>1) for t,j in states] for x in range(128)],dtype=np.int64)
 key=np.array([[5*(int(i in v)+int(j in t))+len(t&v) if j!=i else -1 for t,i in states]for v,j in states])
 data=[]
 for h in sorted({x for k in keys for x,n in k}):
  v=(key==h).astype(np.int64);p=delta@v@delta.T
  wt=F(2*D,15*int(v.sum()));assert wt.denominator==1
  data.append((int(wt)*p,np.array([dict(t).get(h,0)for t in keys])))
 return sum(a[...,None]*b for a,b in data)
def bounds(R,v,worst):
 # Each optimum has R*p <= worst. Extremize observed regret on this face.
 if worst==0:return 0.,0.
 order=[]
 for sign in (1,-1):
  ans=linprog(v*sign,A_ub=R,b_ub=np.full(len(R),float(worst)),A_eq=[np.ones(K)],b_eq=[1],method='highs',options={'threads':1})
  assert ans.success and (R@ans.x).max()<=float(worst)+1e-6
  order.append(float(ans.fun)*sign/D)
 return tuple(order)
def run():
 oldfiles()
 p=kernel();rs=load('frontiers');T=load('rosters')
 memo={};summary={};loose=[]
 for group in ['A','B','C','D1','E','F']:
  n=0;lo=[];hi=[];plo=[];phi=[]
  for row,meta in zip(T[group],[r for r in rs if r['group']==group],strict=True):
   x=row['M'];z=row['z'];key=(tuple(x),z)
   if key not in memo:
    y=generate(x);a=np.array(y)+64*np.array(ar(z))
    mat=sum(p[a[:,i],a[:,j]]for i,j in pairs(6))
    assert len(mat)==meta['tables']
    v=mat[y.index(x)];v=v-v.min()
    L=np.unique(mat-mat.min(1,keepdims=True),axis=0)
    assert len(L)==meta['vectors']
    assert int((L.max(0)==0).sum())==meta['common']
    assert min(L[:,P]-L[:,U])==meta['lo']*24 and max(L[:,P]-L[:,U])==meta['hi']*24
    target=F(meta['full_upper'])*D
    sol=[F(meta['support'].get(str(i),'0')) for i in range(K)]
    assert min(sol)>=0 and sum(sol)==1
    assert max(rational_range(L,sol))==target
    actual=float(sum(int(a)*b for a,b in zip(v,sol))/D)
    assert abs(actual-meta['values']['full'][0])<1e-11
    a0,b0=bounds(L,v,target)
    assert a0-1e-10<=actual<=b0+1e-10
    pure=v[L.max(0)==L.max(0).min()]
    memo[key]=a0,b0,float(min(pure))/D,float(max(pure))/D
   v0,v1,a0,b0=memo[key]
   lo.append(v0);hi.append(v1);plo.append(a0);phi.append(b0);n+=meta['tables']
  assert len(lo)==len(T[group])
  obj=dict(blocks=len(lo),labeled=n,full_range=[sum(x)/len(x)for x in (lo,hi)],pure_range=[sum(x)/len(x)for x in (plo,phi)],nonunique_realized=sum(y>x+1e-10 for x,y in zip(lo,hi)))
  print(group,obj,flush=True);summary[group]=obj
 save('tiecheck',summary)
if __name__=='__main__':run()
