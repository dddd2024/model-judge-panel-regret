"""Post-hoc checks and independent combinatorial verification using previously saved votes."""
from panel_math import *
from make_blocks import load,H,code
from itertools import permutations
from pathlib import Path as P
import csv,time,datetime,math
def counts(z):return [x.bit_count() for x in z]
def when():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def c(n,k):return comb(n,k) if 0<=k<=n else 0
@lru_cache(None)
def marginal(n,a,i,t):
 return F(sum(c(i,k)*c(n-i,a-k) for k in range(t,a+1)),comb(n,a))
@lru_cache(None)
def product_mean(n,a,b,i,j,k,t,u,h):
 # Select the first voter set by errors in each of 4 contingency cells.
 # Conditional on its membership, draw h inside, b-h outside.
 cells=(k,i-k,j-k,n-i-j+k);num=0
 for x in product(*[range(v+1) for v in cells]):
  if sum(x)!=a or x[0]+x[1]<t:continue
  cnt=math.prod(c(r,s) for r,s in zip(cells,x));f=x[0]+x[2]
  for z in range(h+1):
   for y in range(max(0,u-z),b-h+1):
    num+=cnt*c(f,z)*c(a-f,h-z)*c(j-f,y)*c(n-a-j+f,b-h-y)
 return F(num,comb(n,a)*comb(a,h)*comb(n-a,b-h))
def method2(x,z,size,rule):
 n=6 if size==3 else 10
 m=[(z>>i)&1 for i in range(6)]
 err=counts(x)
 Y=[(rule, size-1,[size//2+1-v for v in m]),([v|(1<<i) for i,v in enumerate(rule)],size,[size//2+1]*6)]
 def moment(kind,kind2):
  r,a,t=Y[kind];s,b,u=Y[kind2]
  overlaps=Counter(bits(r[i]&s[j]) for i,j in permutations(range(6),2))
  ma=sum(marginal(n,a,err[i],t[i]) for i in range(6))
  mb=sum(marginal(n,b,err[i],u[i]) for i in range(6))
  total=F(0)
  for i in range(6):
   for j in range(6):
    for h,ct in ([(min(a,b),30)] if i==j else overlaps.items()):
     total+=F(ct,30)*product_mean(n,a,b,err[i],err[j],bits(x[i]&x[j]),t[i],u[j],h)
  return total-ma*mb
 g,h,k=moment(0,0),moment(1,1),moment(0,1)
 return g,h,k*2,g+h-2*k
def ambiguous():
 jj=[load('cache/judge%02d.json'%i)['rows'] for i in range(7)]
 strata=defaultdict(list)
 for key,v in jj[0].items():
  dom,cl,prompt,_,lab= v[:5]
  if cl==H(dom+'|None'):cl=prompt
  err=[None if f[key][5] not in ['A','B'] else int(f[key][5]!=lab) for f in jj]
  strata[dom].append((H('panel-model-20261219|'+cl),err))
 assert all(len({k for k,v in g})==len(g) for g in strata.values())
 records=[]
 for dom in sorted(strata):
  g=sorted(strata[dom])
  for j in range(len(g)//6):
   choices=[]
   for k,v in g[j*6:j*6+6]:
    cand=[sum(a<<i for i,a in enumerate(q)) for q in product(*[(0,1) if w is None else (w,) for w in v])]
    choices.append(cand)
   total=math.prod(map(len,choices));mn=999999;mx=-999999;dmin=mn;dmax=mx;occ=set()
   assert total<=2**23
   for tab in product(*choices):
    m=[t&63 for t in tab];z=code([a>>6 for a in tab])
    a,b=gap450(m,z);mn=min(mn,a);mx=max(mx,a);dmin=min(dmin,b);dmax=max(dmax,b)
    occ.add(int(a>0 and b<0))
   records.append([dom,j,total,min(occ),max(occ),mn,mx,dmin,dmax])
  print('completion',dom,len(records),flush=True)
 return {'units':'1/450','columns':['stratum','block','completions','bad_min','bad_max','gmin','gmax','dmin','dmax'],'n':len(records),'values':records,'bounds':[sum(v[k] for v in records) for k in range(3,9)]}
def rotate(g):
 result=[]
 for idx in range(7):
  scores=[]
  for b in g:
   rows=[r|(((b['z']>>i)&1)<<6) for i,r in enumerate(b['M'])]
   newm=[code([(v>>i)&1 for i in range(7) if i!=idx]) for v in rows]
   z=code([(v>>idx)&1 for v in rows])
   scores.append(gap450(newm,z))
  result.append([idx,sum(b<0 and a>0 for a,b in scores),sum(a<0 and b>0 for a,b in scores),sum(a for a,b in scores),sum(b for a,b in scores)])
 return result
def main():
 start=time.process_time();t=when()
 blocks=load('blocks.json')
 rs=list(csv.DictReader(open('contrasts.csv')))
 count=0
 for r in rs:
  name=r['group'];k=next(b for b in blocks[name] if b['domain']==r['domain'] and b['b']==int(r['block']))
  size=5 if name=='five' else 3
  for label in ['P','U']:
   vals=method2(k['M'],k['z'],size,named(size)[label])
   for v,col in zip(vals,['post','base','twocov','paired']):
    assert F(int(r[col+label]),int(r['den']))==v,(r['domain'],col,label)
    count+=1
 print('independent moments',count,flush=True)
 # Rational recovery of the fitted support and global lower bound in the A development set
 pol=load('policies.json');q=pol['weights']['mixture'];keys,mult,idx,pro=designs(3)
 w=[F(int(k),sum(map(int,mult))) for k in mult];p=[F(float(a)).limit_denominator(100000) for a in q]
 assert sum(p)==1 and min(p)>=0
 def overlaps(weight):
  return [sum(m*dict(hkey).get(5*a+h,0)*(a if j else 1) for hkey,m in zip(keys,weight) for a in range(3)) for h in range(3) for j in range(2)]
 assert overlaps(w)==overlaps(p)
 ctrl={'weights':[[i,str(v)] for i,v in enumerate(p) if v], 'scaled_overlaps':[str(a) for a in overlaps(w)]}
 for group in ['dev','held','B']:
  bb=[b for b in blocks['B' if group=='B' else 'A'] if group=='B' or (b['b']%2==0)==(group=='dev')]
  vals=[]
  for j,k in enumerate(keys):
   # original overlap distribution from (x,h)
   co=Counter()
   for a,d in k:co[a//5+a%5]+=d
   value=F(0)
   for b in bb:
    x=b['M'];er=counts(x)
    for ii,jj in pairs:
     for hh,ct in co.items():
      value+=F(2*ct,15)*product_mean(6,3,3,er[ii],er[jj],bits(x[ii]&x[jj]),2,2,hh)
   vals.append(value)
  diff=sum(a*(b-c) for a,b,c in zip(vals,p,w));lower=min(vals)-sum(a*b for a,b in zip(vals,w))
  if group=='dev':assert diff==lower
  assert abs(float(diff)-pol['assessments'][group]['mixture']['worst'])<1e-8
  ctrl[group]={'exact_gap':str(diff),'baseline_lower':str(lower),'minimizers':[i for i,e in enumerate(vals) if e==min(vals)]}
 print('certified',ctrl,flush=True)
 mod={'started':t,'validation_cells':count,'certificate':ctrl,'role_rotation':{k:rotate(blocks[k]) for k in ['A','B']}}
 mod['abstention']=ambiguous()
 mod['cpu_s']=time.process_time()-start;mod['end']=when()
 print('bounds',mod['abstention']['bounds'],mod['role_rotation'],flush=True)
 P('crosscheck.json').write_text(json.dumps(mod,indent=1)+'\n')
if __name__=='__main__':
 assert not P('crosscheck.json').exists()
 main()
