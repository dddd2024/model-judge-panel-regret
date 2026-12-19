"""Follow-up. Joint action sets with exact finite oracles and block margins."""
from audit_core import *
from scipy.optimize import linprog
def dist(vals):
 return {'mean':float(np.mean(vals)),'median':float(np.median(vals)),'max':float(max(vals))}
def mix(*vals):return np.array([sum(F(w)for k,w in vals if k==j) for j in range(K)],dtype=object)
least=np.array([F(int(n),510)if k>=17 else F(0)for k,n in enumerate(mult)],dtype=object)
uni=np.array([F(int(n),7570)for n in mult],dtype=object)
freeze=mix((17,F(676,757)),(18,F(6,757)),(19,F(75,757)))
Z=16;Qprim=11
def adapt(v):
 # Preserve both role histograms. Choose once per batch after observing original votes.
 u,q,z=map(int,(v[U],v[Q],v[Z]));m=min(u,q);j=169 if z<m else 0
 cases={17:676-4*j,U:6+3*j,P:75,Z:j} if u<=q else {Q:338-2*j,Qprim:344+j,W:75,Z:j}
 p=mix(*[(k,F(w,757))for k,w in cases.items()])
 assert sum(p)==1 and (p@rr==uni@rr).all() and (p@rt==uni@rt).all()
 value=m+F(169,757)*min(0,z-m)
 assert p@v==value<=uni@v and (value==uni@v)==(u==q==z)
 res=linprog(v.astype(float),A_eq=np.stack((np.ones(K),rr[:,2],rt[:,2])),b_eq=[1.,float(uni@rr[:,2]),float(uni@rt[:,2])],method='highs',options={'threads':1})
 assert res.success and abs(res.fun-float(value))<1e-6
 return p
def nxt(x,z):
 obs,R,ct,gr,gg=family(x,z)
 d=R[:,P]-R[:,U];v=obs[2]-obs[2].min()
 lo=int(d.min());hi=int(d.max());ad=int(v[P]-v[U])
 assert not (lo%24 or hi%24 or ad%24)
 l=max(0,-lo);h=max(0,hi)
 q=F(l,l+h) if l+h else F(1,2)
 r=F(1,2)if (lo<0<hi or lo==hi==0) else int(hi<=0)
 p,up,down=minimax(R);pp=int(R.max(0).argmin())
 base={'uniform':uni,'least':least,'pure':mix((pp,1)),'U':mix((U,1)),'P':mix((P,1)),
       'informed_coin':mix((P,r),(U,1-r)),'two_minimax':mix((P,q),(U,1-q)),'full':p,'frozen':freeze}
 metric={}
 for name,probability in base.items():
  val=np.array(probability)@v
  worst=max(rational_range(R,probability))
  assert val<=worst and up<=worst+F(1,10**6)
  metric[name]=[float(val/D),float(worst/D)]
 for name,r0 in [('coin',F(1,2)),('informed',r),('minimax',q),('alwaysU',0),('alwaysP',1),('pure2',int(l>h))]:
  metric[name+'_2']=[float((r0*ad-min(0,ad))/D),float(max(h*r0,l*(1-r0))/D)]
 assert int(up>0)==int(not np.any(R.max(0)==0))
 rec={'tables':ct,'grams':gr,'vectors':len(R),'lo':lo//24,'hi':hi//24,'loG':gg[0],'hiG':gg[1],
      'paired450':ad//24,'post450':int(obs[1,P]-obs[1,U])//24,'ambiguity':int(lo<0<hi),'point':int(lo==hi),
      'positive':int(up>0),'common':int(sum(R.max(0)==0)),'support':{i:str(vv)for i,vv in enumerate(p) if vv},
      'exact':int(up==down),'full_upper':str(up/D),'full_lower':str(down/D),'values':metric}
 return rec,obs
def compress(rows):
 n=len(rows);tot=sum(x for r,x in rows)
 v=tot[2];fr=freeze@v;pr=adapt(tot[0]);av=pr@v
 ref=uni@v
 assert fr-ref==tot[0,U]-uni@tot[0]
 assert av-ref==pr@tot[0]-uni@tot[0]
 def sd(a,b):return (math.sqrt(float(a)/D)-math.sqrt(float(b)/D))*100/(6*n)
 rs=[r for r,x in rows]
 stats={'blocks':n,'items':6*n,'positive':sum(r['positive'] for r in rs),'amb':sum(r['ambiguity'] for r in rs),
        'amb_positive':sum(r['ambiguity']*r['positive'] for r in rs),'exact':sum(r['exact'] for r in rs),
        'tieD':sum(r['paired450']==0 for r in rs),'tieG':sum(r['post450']==0 for r in rs),
        'bad':sum(r['paired450']<0<r['post450'] for r in rs),'opp':sum(r['paired450']>0>r['post450'] for r in rs),
        'max_tables':max(r['tables']for r in rs),'grams':sum(r['grams']for r in rs),'tables':sum(r['tables'] for r in rs),
        'post':str(F(int(tot[1,P]-tot[1,U]),D)),'paired':str(F(int(v[P]-v[U]),D)),
        'pp':sd(v[P],v[U]),'gpp':sd(tot[1,P],tot[1,U]),'baseline':str(ref/D),
        'frozen':str((fr-ref)/D),'frozen_pp':sd(fr,ref),'adaptive':str((av-ref)/D),'adaptive_pp':sd(av,ref),
        'gate':str(min(0,(fr-ref)/D)),'adapt_weights':{i:str(a)for i,a in enumerate(pr) if a},
        'original':[str(F(int(tot[0,k]),D))for k in [U,Q,Z]],'policies':{}}
 l=-min(0,sum(r['lo']for r in rs));h=max(0,sum(r['hi']for r in rs))
 pc=F(l,l+h)if l+h else F(1,2)
 stats.update(common_q=str(pc),common_worst=str(pc*h/450),
              common_actual=str(pc*F(stats['paired'])-min(0,F(stats['paired']))))
 for name in rs[0]['values']:
  stats['policies'][name]={measure:dist([r['values'][name][j] for r in rs])for j,measure in enumerate(['observed','worst'])}
  if not name.endswith('_2'):
   oracle=sum(int(tab[2].min())for rec,tab in rows)
   stats['policies'][name]['vs_oracle_pp']=sd(oracle+sum(r['values'][name][0]*D for r in rs),oracle)
 return stats

def run():
 oldfiles();r=load('rosters')
 assert sha(Path('rosters.json').read_bytes())==load('cohorts')['digest']
 ctrl={(k['group'],k['domain'],int(k['block'])):k for k in csv.DictReader(open('prior/contrasts.csv'))}
 t=now();start=time.process_time();out={};allrec=[];used={}
 memo=Path('moments_cache');memo.mkdir(exist_ok=True)
 names=['A','B','C','D1','E','F']+[k for k in r if k not in ['A','B','C','D1','E','F']]
 checks=0
 for name in names:
  rows=[]
  for v in r[name]:
   x,z=v['M'],v['z']
   k=H(str((x,z)));f=memo/(k+'.json')
   if k not in used:
    if f.exists():
     data=json.loads(f.read_text());used[k]=(data['rec'],np.array(data['obs'],dtype=np.int64))
    else:
     rec,obs=nxt(x,z);used[k]=(rec,obs)
     f.write_text(json.dumps(dict(rec=rec,obs=obs.tolist())))
   rec,obs=used[k]
   if name in ['A','B']:
    p=ctrl[(name,v['domain'],v['b'])]
    for key1,key2 in [('tables','compatible'),('lo','loD'),('hi','hiD'),('loG','loG'),('hiG','hiG'),('paired450','d450'),('post450','g450')]:
     assert rec[key1]==int(p[key2]),(name,v['b'],key1,rec[key1],p[key2])
    assert all(int(p[key+label])==obs[i,j] for i,key in enumerate(['base','post','paired']) for label,j in [('U',U),('P',P)])
    checks+=1
   allrec.append({'group':name,'stratum':v['domain'],'block':v['b'],**rec});rows.append((rec,obs))
  if rows:
   out[name]=compress(rows)
   if name=='A':
    for m,label in enumerate(['dev','held']):out[label]=compress([p for p,v in zip(rows,r[name]) if v['b']%2==m])
   y=out[name]
   print(name,y['blocks'],y['positive'],y['amb'],y['exact'],y['frozen'],y['adaptive'],y['max_tables'],round(time.process_time()-start,2),flush=True)
 assert checks==44
 for k in ['dev','held','B']:assert out[k]['frozen']==load('prior/crosscheck')['certificate'][k]['exact_gap']
 save('panel_stats',out);save('frontiers',allrec)
 save('decision_run',dict(start=t,end=now(),checked=checks,cpu=time.process_time()-start,unique=len(used),records=len(allrec)))
if __name__=='__main__':
 assert not Path('panel_stats.json').exists()
 run()
