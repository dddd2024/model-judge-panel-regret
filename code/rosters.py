"""Prepare follow-up cohorts without changing or refitting any old rule."""
from audit_core import *
salt='panel-model-20261219|'
def order(rows):
 st=defaultdict(list)
 for key,(dom,v) in rows.items():st[dom].append((H(salt+key),v))
 return {k:[v for key,v in sorted(g)] for k,g in sorted(st.items())}
def subset(rows,keep=None):
 return {k:(dom,v)for k,(dom,v)in rows.items() if None not in v and (keep is None or k in keep)}
def group(st):
 for dom,g in st.items():
  for j in range(len(g)//6):
   x,z=block(g[j*6:j*6+6])
   yield dict(domain=dom,b=j,M=x,z=z)
def machine():
 jf=[load('prior/cache/judge%02d'%i)['rows']for i in range(11)]
 out={};draws=[]
 for k,rec in jf[0].items():
  d,cluster,prompt,_,lab=rec[:5]
  if cluster==H(d+'|None'):cluster=prompt
  assert cluster not in out and all(j[k][:5]==rec[:5] for j in jf)
  v=[j[k][5]for j in jf]
  out[cluster]=(d,[int(e!=lab) if e in ('A','B') else None for e in v])
  draws.append((d,int('T' in v[:7]),int('?' in v[:7])))
 assert len(out)==350
 return out,{str(k):v for k,v in Counter(draws).items()}
def judge(rows,replace,incoming):
 return {k:(dom,[v[i]for i in range(5)]+[v[replace],v[incoming]])for k,(dom,v) in rows.items()}
def rewards(panel,dom,j=1):
 assert len(panel)==7 and all(r.keys()==panel[0].keys()for r in panel)
 def vote(r):return int(r[j]>r[0]) if r[j]!=r[0] else None
 return {k:(dom,[vote(r[k])for r in panel])for k in panel[0]}
def panels():
 assert sha(Path('score_input.json').read_bytes())==load('coverage2')['input_sha256']
 p=load('score_input')
 full,dr=machine()
 data={'A':judge(full,5,6),'B':rewards([r['rows'] for r in load('prior/rb_qualified')],'hep-python')}
 for i in [5,10]:
  for j in [6,9]:
   if (i,j)!=(5,6):data['j%d_%d'%(i,j)]=judge(full,i,j)
 for name in ['C','E','F']:data[name]=rewards(p[name],'hep-python' if name=='F'else'math-prm')
 for i in (1,2,3):data['D%d'%i]=rewards(p['D'],'precise-if',i)
 out={k:order(subset(r))for k,r in data.items()}
 for names,suffix in [(['A','j5_9','j10_6','j10_9'],'_cross'),(['D1','D2','D3'],'_shared'),(['B','F'],'_shared'),(['C','E'],'_shared')]:
  assert all(data[n].keys()==data[names[0]].keys()for n in names)
  common=set.intersection(*(set(subset(data[n]))for n in names))
  for n in names:out[n+suffix]=order(subset(data[n],common))
 return out,order(data['A']),dr
if __name__=='__main__':
 old=oldfiles();out,allA,dr=panels();stats={};gg={}
 for k,g in out.items():
  rows=list(group(g));gg[k]=rows
  if k in ('A','B'):
   assert rows==[{n:v[n]for n in ['domain','b','M','z']}for v in old[k]]
  stats[k]={'complete':sum(map(len,g.values())),'blocks':len(rows),'strata':{d:len(q)for d,q in g.items()}}
  print(k,stats[k]['complete'],len(rows))
 save('rosters',gg)
 save('cohorts',dict(counts=stats,unresolved=dr,digest=sha(Path('rosters.json').read_bytes()),time=now()))

