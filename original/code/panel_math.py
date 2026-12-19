"""Finite roster classes and exact assignment variances, stdlib + NumPy."""
from itertools import combinations,product,permutations
from collections import Counter,defaultdict
from fractions import Fraction as F
from functools import lru_cache
from math import comb,gcd
import hashlib,json,os
import numpy as np
pairs=list(combinations(range(6),2))
def bits(m):return bin(int(m)).count("1")
def mask(r):return sum(1<<k for k in r)
def lcm(a,b):return a//gcd(a,b)*b
def hkey(t):
 return tuple(sorted(Counter((5*(((t[j]>>i)&1)+((t[i]>>j)&1))+bits(t[i]&t[j])) for i,j in pairs).items()))
def profiles(t):
 t0=sum(t[i]==t[j] for i,j in pairs)
 c=[v|(1<<i) for i,v in enumerate(t)]
 w=sum((c[i]==c[j])-(c[i]&c[j]==0) for i,j in pairs)
 ov=sum(bits(c[i]&c[j])**2 for i,j in pairs)
 return t0,w,ov
def named(size):
 base={'U':[(1<<((i+1)%6))|(1<<((i+3)%6)) for i in range(6)],
 'P':[12,12,48,48,3,3],
 'Q':[(1<<((i+1)%6))|(1<<((i+2)%6)) for i in range(6)],
 'W':[12,48,48,3,3,12]}
 if size==5:
  base={k:[r|(192 if i%2==0 else 768) for i,r in enumerate(t)] for k,t in base.items()}
 return base
def balanced(total,n,forbid):
 opts=[[mask(r) for r in combinations([a for a in range(n) if not forbid or a!=i],sum(total)//6)] for i in range(6)]
 def walk(row,left):
  i=len(row)
  if i==6:
   assert not any(left)
   yield tuple(row);return
  for a in opts[i]:
   m=[q-((a>>k)&1) for k,q in enumerate(left)]
   if min(m)>=0 and max(m)<=5-i:yield from walk(row+[a],m)
 yield from walk([],list(total))
@lru_cache(None)
def designs(size):
 bas=named(size)
 if size==3:
  counter=Counter();tmp={}
  for t in balanced((2,)*6,6,True):
   k=hkey(t);counter[k]+=1;tmp[k]=t
  keys=sorted(counter);mult=np.array([counter[k] for k in keys],dtype='int64')
  assert len(keys)==20 and sum(mult)==7570
 else:
  tmp={hkey(t):t for t in bas.values()};keys=sorted(tmp);mult=None
 idx={k:keys.index(hkey(t)) for k,t in bas.items()}
 return keys,mult,idx,[profiles(tmp[k]) for k in keys]
@lru_cache(None)
def geometry(n,s):
 S=[(mask(r),i) for r in combinations(range(n),s-1) for i in range(n) if i not in r]
 a=np.array([p[0] for p in S]);c=np.array([p[1] for p in S])
 b=np.array([bits(m) for m in range(1<<n)])
 y=(a[:,None]>>c[None,:])&1
 f=5*(y+y.T)+b[a[:,None]&a[None,:]]
 f[c[:,None]==c[None,:]]=-1
 return a,c,b,f
def moments(tables,size,allbits=False):
 # tables: list of (row masks, six-bit replacement mask). units are counts squared.
 n=6 if size==3 else 10
 keys,mult,idx,pro=designs(size)
 a,c,b,f=geometry(n,size);L=len(a)
 codes=sorted(set(z for k in keys for z,q in k))
 freqs=np.array([[dict(k).get(z,0) for z in codes] for k in keys],dtype=np.int64)
 denom=L*L;count=[int((f==z).sum()) for z in codes]
 for d in count:denom=lcm(denom,15*d)
 assert 200*denom<2**63
 X=np.array([m for m,z in tables],dtype=int);M=np.array([z for m,z in tables])
 space,iv=np.unique(X,return_inverse=True);iv=iv.reshape(X.shape)
 r=b[space[:,None]&a]; o=(space[:,None]>>c)&1
 h=(r+o>size//2).astype(np.int64)
 g0=(r>size//2).astype(np.int64);g1=(r>=size//2).astype(np.int64)
 ys=np.concatenate([h,g0,g1,g0-h,g1-h],axis=0)
 # Each count is an integer, total absolute magnitude <= L^2 < 2^53.
 y=ys.astype(float)
 mom=[]
 for z in codes:
  A=(y@(f==z).astype(float))@y.T
  assert np.all(A==np.rint(A)) and abs(A).max()<=L*L
  mom.append(A.astype(np.int64))
 mom=np.stack(mom,-1)
 means=ys.sum(1);sq=(ys*ys).sum(1)
 u=np.array([denom//(15*d) for d in count],dtype=np.int64)
 def var(k):
  comp=sq[k].sum(-1)*(denom//L)-means[k].sum(-1)**2*(denom//(L*L))
  pair=sum(mom[k[...,i],k[...,j]] for i,j in pairs)
  return comp[...,None]+2*((pair*u)@freqs.T)
 m=((M[:,None]>>np.arange(6))&1)
 Y=var(iv)
 Z=var(iv+(m+1)*len(space))
 D=var(iv+(m+3)*len(space))
 assert min(Y.min(),Z.min(),D.min())>=0
 V=None
 if allbits:
  mm=(np.arange(64)[:,None]>>np.arange(6))&1
  V=var(iv[:,None,:]+(mm[None,:,:]+3)*len(space))
  assert np.array_equal(V[np.arange(len(tables)),M,:],D)
 return {'base':Y,'post':Z,'paired':D,'twocov':Y+Z-D,'V':V,'den':denom,'idx':idx,'mult':mult,'prof':pro,'keys':keys}
@lru_cache(None)
def a180(r,t,k):
 # 180 times the second difference in intersections for two strict majorities.
 n2=comb(k,2) if k>=2 else 0
 n1=k*((r-1)*(t-1)-(k-1))
 n0=(comb(r,2) if r>=2 else 0)*(comb(t,2) if t>=2 else 0)-n1-n2
 assert n0>=0 and n1>=0
 return 2*n0-3*n1+12*n2
def gap450(x,z):
 r=[bits(a) for a in x];s=[1-2*((z>>i)&1) for i in range(6)]
 g=c=0
 for i,j in pairs:
  a=a180(r[i],r[j],bits(x[i]&x[j]))
  g+=a*s[i]*s[j]
  c+=a*(s[i]*(3-r[j])+s[j]*(3-r[i]))
 return g,g-c
def margins(x):return tuple(bits(t) for t in x),tuple(sum((a>>j)&1 for a in x) for j in range(6))
@lru_cache(None)
def choices(r):return [mask(a) for a in combinations(range(6),r)]
@lru_cache(None)
def fiber(r,c,z):
 # Labeled rows, no quotient by symmetry. Force the final row from residual totals.
 order=sorted(range(6),key=lambda i:len(choices(r[i])))
 def walk(pos,remain,y):
  if pos==5:
   a=mask(i for i,t in enumerate(remain) if t)
   if bits(a)==r[order[5]]:
    y[order[5]]=a;yield gap450(y,z)
   return
  j=order[pos]
  req=mask(i for i,t in enumerate(remain) if t==6-pos)
  skip=mask(i for i,t in enumerate(remain) if t==0)
  for a in choices(r[j]):
   if a&skip or (a&req)!=req:continue
   y[j]=a
   yield from walk(pos+1,tuple(t-((a>>i)&1) for i,t in enumerate(remain)),y)
 low=[999999]*2;high=[-999999]*2;sz=0
 for vv in walk(0,c,[0]*6):
  sz+=1
  for i in [0,1]:
   if vv[i]<low[i]:low[i]=vv[i]
   if vv[i]>high[i]:high[i]=vv[i]
 assert sz>0
 return sz,low,high
def brute(t,z,rows):
 # Direct enumeration of all 720 x 720 coupled assignments of names and items.
 perms=np.array(list(permutations(range(6))),dtype=np.int64)
 base=np.array([[j for j in range(6) if m>>j&1] for m in rows])
 u=perms[:,base];v=perms
 A=np.array(t)[:,None,None]
 r=((A>>u[:,:,0])&1)+((A>>u[:,:,1])&1)
 h=(r+((A>>v)&1)>=2).astype(int)
 g=(r+((z>>np.arange(6))&1)[:,None,None]>=2).astype(int)
 out=[]
 for arr in [h,g,g-h]:
  total=sum(arr[i,:,perms[:,i]] for i in range(6))
  out.append(F(int((total**2).sum()),total.size)-F(int(total.sum()),total.size)**2)
 return out

