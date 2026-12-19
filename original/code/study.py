"""Locked assignment comparison. Retain non-text summaries, no model outputs."""
from panel_math import *
from make_blocks import load
from scipy.optimize import linprog
import scipy,datetime,time,csv,sys,platform,math
from pathlib import Path as P
def utc():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def store(name,value):P(name).write_text(json.dumps(value,indent=2,sort_keys=True)+'\n')
def run():
 start=time.process_time()
 groups=load('blocks.json')
 assert hashlib.sha256(P('blocks.json').read_bytes()).hexdigest()==load('selection.json')['blocks_sha256']
 assert len(groups['A'])>=2 and len(groups['B'])>0
 info={'start':utc(),'platform':[platform.python_version(),np.__version__,scipy.__version__]}
 rows=[];five=[];metrics={};raw={};direct=[]
 for group in ('A','B','five','reverse','sameF','sameR'):
  blocks=groups.get(group,[])
  if not blocks:continue
  tables=[(r['M'],r['z']) for r in blocks]
  s=5 if group=='five' else 3
  M=moments(tables,s,group in ('A','B'))
  d=M['den'];a=M['idx']['P'];b=M['idx']['U']
  metrics[group]=dict(denominator=d,index=M['idx'],n=len(tables))
  raw[group]=M
  if s==3:
   for name in ['U','P']:
    val=brute(*tables[0],named(3)[name])
    assert val==[F(int(M[q][0,M['idx'][name]]),d) for q in ['base','post','paired']]
    direct.append([group,name,list(map(str,val))])
  for j,(x,z) in enumerate(tables):
   obs=blocks[j]
   row={'group':group,'domain':obs['domain'],'block':obs['b'],'subset':'dev' if group=='A' and obs['b']%2==0 else ('held' if group=='A' else 'external' if group=='B' else 'sensitivity')}
   for k in ['base','post','paired','twocov']:
    row[k+'U']=int(M[k][j,b]);row[k+'P']=int(M[k][j,a]);row[k]=row[k+'P']-row[k+'U']
   assert row['post']+row['base']-row['twocov']==row['paired']
   row['den']=d
   row['bad']=int(row['paired']<0 and row['post']>0)
   row['opposite']=int(row['paired']>0 and row['post']<0)
   if s==3:
    assert row['base']==0
    g,v=gap450(x,z)
    assert row['post']*450==g*d and row['paired']*450==v*d
    row['g450']=g;row['d450']=v
    if group in ('A','B'):
     r,c=margins(x)
     num,L,R=fiber(r,c,z)
     assert L[0]<=g<=R[0] and L[1]<=v<=R[1]
     row.update(compatible=num,loG=L[0],hiG=R[0],loD=L[1],hiD=R[1],ambiguous=int(L[1]<0<R[1]),point=int(L[1]==R[1]))
     l=max(0,-L[1]);u=max(0,R[1]);q=F(l,l+u) if l+u else F(1,2)
     row['robustP']=str(q)
     row['bound']=str(F(l*u,(l+u)*450) if l+u else F(0))
     row['realized']=str((q*v-min(0,v))/450)
     row['coin']=str(F(abs(v),900))
   rows.append(row)
  print('validated',group,len(blocks),flush=True)
 store('block_checkpoint.json',rows)
 def summ(rs):
  n=len(rs); assert n
  den=rs[0]['den']
  e=dict(blocks=n,items=6*n,nneg=sum(x['paired']<0 for x in rs),bad=sum(x['bad'] for x in rs),opposite=sum(x['opposite'] for x in rs),tieD=sum(not x['paired'] for x in rs),tieG=sum(not x['post'] for x in rs),zero_both=sum(not x['paired'] and not x['post'] for x in rs))
  for y in ['post','paired','base','twocov']:
   tot={k:sum(x[y+k] for x in rs) for k in ['U','P']}
   e[y]={'U':str(F(tot['U'],den)),'P':str(F(tot['P'],den)),'delta':str(F(tot['P']-tot['U'],den)),'pp':(math.sqrt(tot['P']/den)-math.sqrt(tot['U']/den))*100/(6*n)}
  if 'compatible' in rs[0]:
   e['ambD']=sum(r['ambiguous'] for r in rs);e['ambG']=sum(r['loG']<0<r['hiG'] for r in rs)
   e['pointD']=sum(r['point'] for r in rs)
   e['fiber_min']=min(r['compatible'] for r in rs);e['fiber_max']=max(r['compatible'] for r in rs)
   e['singleton']=sum(r['compatible']==1 for r in rs)
   for f in ['bound','realized','coin']:
    e[f]=str(sum(F(r[f]) for r in rs)/n)
   l=sum(r['loD'] for r in rs);u=sum(r['hiD'] for r in rs)
   e['batch_range_if_independent_fibers']=[str(F(l,450)),str(F(u,450))]
  return e
 summaries={}
 for gr in raw:
  main=[r for r in rows if r['group']==gr];summaries[gr]=summ(main)
  if gr=='A':
   for sub in ('dev','held'):
    pick=[r for r in main if r['subset']==sub]
    if pick:summaries[sub]=summ(pick)
   for dom in sorted(set(r['domain'] for r in main)):summaries[dom]=summ([r for r in main if r['domain']==dom])
   rev={(r['domain'],r['block']) for r in rows if r['group']=='reverse'}
   both=[r for r in main if (r['domain'],r['block']) in rev]
   if both:summaries['forward_common']=summ(both)
 store('summary.json',summaries)
 cols=list(dict.fromkeys(k for r in rows for k in r))
 with open('contrasts.csv','w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=cols);w.writeheader();w.writerows(rows)
 store('enumeration.json',dict(meta=metrics,brute=direct))
 info['primary_cpu_seconds']=time.process_time()-start;info['primary_done']=utc();store('run_meta.json',info)
 # Common probability vectors fixed from A development blocks only.
 m=raw['A']
 K=len(m['keys']);u=m['mult']/sum(m['mult'])
 sq=np.array([v[-1] for v in m['prof']]);mn=u*(sq==min(sq));mn=mn/mn.sum()
 dev=[i for i,r in enumerate(groups['A']) if r['b']%2==0]
 held=[i for i in range(len(groups['A'])) if i not in dev]
 def centered(V,w):
  return V-(V@w)[:,:,None]
 A=centered(m['V'][dev]/m['den'],u)
 n=len(dev)
 vals=A.max(1).sum(0)
 pure=int(np.argmin(np.round(vals,12)))
 c=np.r_[np.zeros(K),np.ones(n)]
 aub=np.column_stack((A.reshape(n*64,K),-np.repeat(np.eye(n),64,axis=0)))
 res=linprog(c,A_ub=aub,b_ub=np.zeros(n*64),A_eq=np.r_[np.ones(K),np.zeros(n)][None,:],b_eq=[1.0],bounds=[(0,1)]*K+[(None,None)]*n,method='highs',options={'threads':1,'primal_feasibility_tolerance':1.e-9,'dual_feasibility_tolerance':1.e-9})
 assert res.success,res.message
 p=res.x[:K].clip(0);p=p/p.sum();assert abs((A@p).max(1).sum()-res.fun)<1.e-7
 unit=np.eye(K);idx=m['idx']
 candidates={'pure':unit[pure],'mixture':p,'least':mn,'theory':2/9*unit[idx['U']]+7/9*unit[idx['Q']],'U':unit[idx['U']],'P':unit[idx['P']]}
 record={'pure_index':pure,'objective':float(res.fun),'n_dev':n,'n_held':len(held),'weights':{k:v.tolist() for k,v in candidates.items()},'hist_order':[str(t) for t in m['keys']],'mult':m['mult'].tolist(),'assessments':{}}
 for split,M,jj in [('dev',m,dev),('held',m,held),('B',raw['B'],list(range(len(groups['B']))))]:
  if not jj:continue
  vv=centered(M['V'][jj]/M['den'],u)
  results={}
  for k,q in candidates.items():
   t=vv@q
   results[k]={'worst':float(t.max(1).sum()),'min':float(t.min(1).sum())}
   for measure in ('base','post','paired','twocov'):
    results[k][measure]=float(M[measure][jj].sum(0)@(q-u)/M['den'])
  record['assessments'][split]=results
 store('policies.json',record)
 info.update(finish=utc(),cpu_seconds=time.process_time()-start);store('run_meta.json',info)
 print('done',info)
if __name__=='__main__':
 assert not P('summary.json').exists()
 run()
