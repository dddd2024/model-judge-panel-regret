"""Independent fixed-margin enumeration, four-cell moments and exact schedule contrasts."""
from pathlib import Path
import json,hashlib,csv,math,sys,ast,time,datetime
from itertools import combinations,permutations,product
from functools import lru_cache
from fractions import Fraction as F
from collections import defaultdict,Counter
import numpy as np
sys.path.insert(0,str(Path('prior').resolve()))
from crosscheck import product_mean,marginal
def sha(raw):return hashlib.sha256(raw).hexdigest()
def H(x):return sha(str(x).encode())
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def load(n):return json.loads(Path(n+'.json').read_text(encoding='utf8'))
def save(n,obj):
 p=Path(n+'.json');assert not p.exists()
 t=p.with_suffix('.part');t.write_text(json.dumps(obj,indent=1,sort_keys=True)+'\n',encoding='utf8');t.replace(p)
def mask(vals):return sum(1<<j for j,a in enumerate(vals) if a)
def block(v):
 return [mask(row[:-1]) for row in v],mask(row[-1] for row in v)
def ar(z):return [(z>>i)&1 for i in range(6)]
def margins(x):return tuple(t.bit_count() for t in x),tuple(map(sum,zip(*map(ar,x))))
def pairs(m):return combinations(range(m),2)
def oldfiles():
 for line in Path('design.lock').read_text().splitlines()[1:]:
  dig,f=line.split()
  assert sha(Path(f).read_bytes())==dig
 return load('prior/blocks')
policy=load('prior/policies')
keys=[ast.literal_eval(k) for k in policy['hist_order']]
K=len(keys);mult=np.array(policy['mult'],dtype=np.int64)
assert K==20 and mult.sum()==7570
J=load('prior/enumeration')['meta']['A']['index']
U,P,Q,W=[J[x] for x in ['U','P','Q','W']]
D=10800
def profiles(hst):
 rr=[0]*3;tt=[0]*4;rt=[0]*3
 for code,n in hst:
  a,h=divmod(code,5)
  rr[h]+=n;tt[h+a]+=n;rt[h]+=n*(2-a)
  if a:rt[h+1]+=a*n
 return rr,tt,rt
rr,tt,rt=(np.array(y,dtype=np.int64) for y in zip(*(profiles(k) for k in keys)))
@lru_cache(None)
def pairdata(i,j,k,b,c):
 def rho(a,d,u,v,h):return product_mean(6,a,d,i,j,k,u,v,h)
 def cv(a,d,u,v,ls,den):
  off=marginal(6,a,i,u)*marginal(6,d,j,v)
  vals=[(rho(a,d,u,v,h)-off)*D*2/den for h in range(ls.shape[1])]
  # use a common integral denominator for per-pair terms
  den2=math.lcm(*(f.denominator for f in vals))
  num=ls@np.array([int(f*den2) for f in vals],dtype=np.int64)
  assert not (num%den2).any()
  return num//den2
 g=cv(2,2,2-b,2-c,rr,15);o=cv(3,3,2,2,tt,15)
 cov=cv(2,3,2-b,2,rt,30)+cv(3,2,2,2-c,rt,30)
 return np.stack([o,g,g+o-cov])
@lru_cache(None)
def sing(i,b):
 g=marginal(6,2,i,2-b);o=marginal(6,3,i,2)
 cov=product_mean(6,2,3,i,i,i,2-b,2,2)-g*o
 v=[o-o*o,g-g*g,o-o*o+g-g*g-2*cov]
 assert all((a*D).denominator==1 for a in v)
 return np.array([int(a*D)for a in v],dtype=np.int64)
def moments(x,z):
 r,_=margins(x);b=ar(z)
 out=sum((sing(i,j) for i,j in zip(r,b)))[:,None]+sum(pairdata(r[i],r[j],(x[i]&x[j]).bit_count(),b[i],b[j]) for i,j in pairs(6))
 assert np.all(out>=0);return out
def column_tables(rows,cols):
 # Enumerate in column order, storing only the 15 pair-intersection counts.
 # Labeled columns are distinct. Keep multiplicity on identical Gram entries.
 order=sorted(cols,key=lambda j:min(j,6-j))
 opts={a:[(tuple(1 if i in t else 0 for i in range(6)),sum(1<<(3*q)for q,(i,j) in enumerate(pairs(6)) if i in t and j in t)) for t in combinations(range(6),a)] for a in set(cols)}
 counts=Counter()
 def rec(j,r,g):
  for v,add in opts[order[j]]:
   if not all(0<=a-b<=5-j for a,b in zip(r,v)):continue
   if j==5:counts[g+add]+=1
   else:rec(j+1,tuple(a-b for a,b in zip(r,v)),g+add)
 rec(0,rows,0)
 assert counts
 return counts
def family(x,z):
 r,c=margins(x);b=ar(z);tab=column_tables(r,c)
 codes=np.array(list(tab),dtype=np.int64)
 obs=moments(x,z)
 out=np.zeros((len(tab),K),dtype=np.int64);gdiff=np.zeros(len(tab),dtype=np.int64)
 for q,(i,j) in enumerate(pairs(6)):
  kk=(codes>>(3*q))&7
  vals=np.zeros((7,3,K),dtype=np.int64)
  for k in np.unique(kk):vals[k]=pairdata(r[i],r[j],int(k),b[i],b[j])
  out+=vals[kk,2];gdiff+=vals[kk,1,P]-vals[kk,1,U]
 R=out-out.min(1,keepdims=True)
 A=obs[2]-obs[2].min()
 assert np.any((R==A).all(1))
 assert np.all((out[:,P]-out[:,U])%24==0) and np.all(gdiff%24==0)
 return obs,np.unique(R,axis=0),sum(tab.values()),len(tab),[int(gdiff.min()//24),int(gdiff.max()//24)]
def frac(a):
 return F(float(a)).limit_denominator(10**6)
def prob(vec):
 p=[frac(max(0,v)) for v in vec]
 return [v/sum(p) for v in p]
def rational_range(R,p,trans=False):
 non=[(i,w) for i,w in enumerate(p) if w]
 den=math.lcm(*(w.denominator for i,w in non))
 if den*(int(np.max(R))+1) >=2**62:
  return [sum(int(v[i])*w for i,w in non) for v in (R.T if trans else R)]
 y=sum((R[i] if trans else R[:,i])*int(w*den) for i,w in non)
 return [F(int(v),den) for v in y]
def minimax(R):
 from scipy.optimize import linprog
 a=R.max(0)
 if min(a)==0:return [F(int(i==a.argmin())) for i in range(K)],F(0),F(0)
 res=linprog([0.]*K+[1.],np.c_[R,-np.ones(len(R))],np.zeros(len(R)),A_eq=[[1.]*K+[0.]],b_eq=[1.],method='highs',options={'threads':1})
 assert res.success
 p=prob(res.x[:-1]);q=prob(-res.ineqlin.marginals)
 up=max(rational_range(R,p));low=min(rational_range(R,q,True))
 assert 0<=up-low<F(1,1000000)
 return p,up,low

