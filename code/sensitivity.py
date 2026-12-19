"""Design sensitivity on existing votes, no new scoring."""
from audit_core import *
from rosters import panels
from panel_math import fiber,named,hkey,geometry
from fractions import Fraction
@lru_cache(None)
def elem(a):
 return sing((a&63).bit_count(),a>>6)[2]
@lru_cache(None)
def pair(i,j):
 return pairdata((i&63).bit_count(),(j&63).bit_count(),(i&j&63).bit_count(),i>>6,j>>6)
def diff(i,j):
 r=pair(i,j)
 return int(r[1,P]-r[1,U]),int(r[2,P]-r[2,U])
def sample(g,mode,source,rep):
 for domain,j in sorted(g.items()):
  base='panel-20261219-sens1|%s|%s|%d|%s|'%(mode,source,rep,domain)
  yield [j[i] for i in sorted(range(len(j)),key=lambda i:H(base+str(i)))]
def moments6(block):
 val=sum((pair(a,b) for a,b in combinations(block,2)))
 return int(val[1,P]-val[1,U]),int(val[2,P]-val[2,U]),int(val[2,U])+sum(int(elem(r)) for r in block)
def mstat(v):
 arr=np.asarray(v)
 return dict(mean=float(arr.mean()),p05=float(np.quantile(arr,.05,method='inverted_cdf')),p50=float(np.quantile(arr,.5,method='inverted_cdf')),p95=float(np.quantile(arr,.95,method='inverted_cdf')),low=float(arr.min()),high=float(arr.max()),negative=int((arr<0).sum()),zero=int((arr==0).sum()),positive=int((arr>0).sum()),mc_se=float(arr.std(ddof=1)/math.sqrt(len(arr))))
def analyze(g,source,mode):
 items={d:[mask(r) for r in v[:(len(v)//6*6 if mode=='fixed' else len(v))]] for d,v in g.items()}
 exact=[F(0),F(0)];nb=0
 for d,v in items.items():
  s=len(v);nb+=s//6
  if s<6:continue
  p=F(15*(s//6),math.comb(s,2))
  t=[diff(i,j) for i,j in combinations(v,2)]
  for k in range(2):exact[k]+=p*sum(q[k]for q in t)/D
 stats=defaultdict(list)
 for r in range(1000):
  bad=opp=amb=pc=tg=td=tu=0
  for items2 in sample(items,mode,source,r):
   for h in range(0,len(items2)-5,6):
    v=items2[h:h+6];g0,d0,u0=moments6(v)
    bad+=int(g0>0>d0);opp+=int(g0<0<d0);tg+=g0;td+=d0;tu+=u0
    if r<100:
     rows,cols=margins([w&63 for w in v])
     perm=sorted(zip(rows,[w>>6 for w in v]));rr0,zz=zip(*perm)
     n,lo,hi=fiber(rr0,tuple(sorted(cols)),mask(zz))
     assert 24*lo[1]<=d0<=24*hi[1]
     amb+=int(lo[1]<0<hi[1]);pc+=int(lo[1]==hi[1])
  for k,val in [('G',tg/D),('D',td/D),('bad',bad),('opp',opp),('pp',(math.sqrt((tu+td)/D)-math.sqrt(tu/D))*100/(6*nb))]:stats[k].append(val)
  if r<100:stats['amb'].append(amb);stats['point'].append(pc)
 return dict(n=nb,exact=[str(v)for v in exact],summary={k:mstat(v) for k,v in stats.items()},replicates=stats)
def undecided(g):
 # Each state is (retained pair, departing member). Exclude identical departures.
 a,depart,b,code=geometry(6,3);n=len(a);nx=np.arange(n)
 configs=[named(3)[x] for x in ('U','P')];result={}
 for name,template in zip(('U','P'),configs):
  kernels=[];key=dict(hkey(template))
  for v,count in key.items():
   mat=(code==v).astype(np.int64);kernels.append((mat,F(2*count,15*int(mat.sum()))))
  total=defaultdict(lambda:[F(0),F(0)])
  def outcome(v):
   y=np.array(v,dtype=int)
   return np.where((y==1).sum(0)>=2,1,np.where((y==0).sum(0)>=2,0,2))
  for domain,items in g.items():
   for k in range(len(items)//6):
    vals=defaultdict(list)
    for row in items[k*6:k*6+6]:
     row=np.array([2 if u is None else u for u in row])
     retain=np.array([[j for j in range(6)if x>>j&1]for x in a]).T
     gg=outcome([*row[retain],np.full(n,row[6])])
     oo=outcome([*row[retain],row[depart]])
     for col,label in [(1,'wrong'),(2,'undecided')]:
      vals['B_'+label].append((oo==col).astype('int64'))
      vals['G_'+label].append((gg==col).astype('int64'))
      vals['D_'+label].append((gg==col).astype('int64')-(oo==col).astype('int64'))
     vals['new_undecided'].append(((oo!=2)&(gg==2)).astype('int64'))
    for label,k0 in vals.items():
     y=np.array(k0);m=F(int(y.sum()),n);v=F(int((y*y).sum()),n)-m*m
     for mat,w in kernels:v+=int(np.triu(y@mat@y.T,1).sum())*w
     assert v>=0
     total[label][0]+=m;total[label][1]+=v
  result[name]={l:list(map(str,v)) for l,v in total.items()}
 for col in total:assert result['P'][col][0]==result['U'][col][0]
 result['blocks']=sum(len(t)//6 for t in g.values())
 return result
def run():
 oldfiles();g,allA,_=panels();t0=time.process_time()
 if not Path('abstain.json').exists():save('abstain',undecided(allA))
 print('undecided complete')
 for name in ['A','B']:
  for mode in ('fixed','eligible'):
   tag='sens_'+name+'_'+mode
   if Path(tag+'.json').exists():continue
   result=analyze(g[name],name,mode)
   save(tag,result)
   y=result['summary']
   print(tag,result['exact'],y['D']['negative'],y['amb']['mean'],y['bad']['mean'],time.process_time()-t0,flush=True)
if __name__=='__main__':run()
