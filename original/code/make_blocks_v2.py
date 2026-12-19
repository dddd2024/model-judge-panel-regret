"""Make locked six-item blocks with documented missing-ID correction. Never evaluate the models themselves."""
from pathlib import Path as P
from collections import Counter,defaultdict
import hashlib,json
def load(name):return json.loads(P(name).read_text(encoding='utf8'))
def H(t):return hashlib.sha256(t.encode('utf-8')).hexdigest()
def code(s):return sum(1<<j for j,a in enumerate(s) if a==1)
valid=('A','B')
def make():
 judges=[load('cache/judge%02d.json'%i)['rows'] for i in range(11)]
 assert all(j.keys()==judges[0].keys() for j in judges)
 unique=[];keys=set();prompts=set()
 for k in sorted(judges[0]):
  a=judges[0][k]
  assert all(j[k][:5]==a[:5] for j in judges)
  if a[1]==H(a[0]+'|None'):
   for j in judges:j[k][1]=a[2]
  if a[1] in keys or a[2] in prompts:continue
  keys.add(a[1]);prompts.add(a[2]);unique.append(k)
 coverage=Counter();ordering=[];records={}
 orig=list(range(6));extra=orig+[7,8,9,10];ids=extra[:6]+[6]
 for i,j in enumerate(judges):
  vv=[j[k][5:7] for k in unique]
  matched=[x for x in vv if x[0] in valid and x[1] in valid]
  ordering.append(dict(model=i,tie1=sum(v[0]=='T' for v in vv),invalid1=sum(v[0]=='?' for v in vv),both=len(matched),conflict=sum(q!=r for q,r in matched)))
 for k in unique:
  domain,cluster,prompt,signal,label=judges[0][k][:5]
  def bits(ix,j):return [int(judges[t][k][j]!=label) if judges[t][k][j] in valid else None for t in ix]
  f=bits(orig+[6],5);g=bits(orig+[6],6);five=bits(extra+[6],5)
  records[k]=(domain,cluster,f,g,five)
 groups=defaultdict(list)
 def split(header,rec,cohort):
  strata=defaultdict(list); used=[];meta={}
  for k,(dom,c,vals) in rec.items():
   if None not in vals:strata[dom].append((H('panel-model-20261219|'+c),k,vals))
  for dom in sorted(cohort):
   ls=sorted(strata[dom])
   meta[dom]=[cohort[dom],len(ls),len(ls)//6,len(ls)%6]
   for j in range(len(ls)//6):used.append((dom,j,[k for h,k,v in ls[6*j:6*j+6]]))
  return used,meta
 pop=Counter(r[0] for r in records.values())
 a3,summary=split('A',{k:(v[0],v[1],v[2]) for k,v in records.items()},pop)
 a5,summ5=split('A5',{k:(v[0],v[1],v[4]) for k,v in records.items()},pop)
 def append(g,dom,j,tags,vs):
  assert len(vs)==6 and all(len(r)==len(vs[0]) and set(r).issubset({0,1}) for r in vs)
  groups[g].append({'domain':dom,'b':j,'cluster_set_hash':H('|'.join(tags)),'M':[code(r[:-1]) for r in vs],'z':code([r[-1] for r in vs])})
 for dom,j,ks in a3:
  append('A',dom,j,ks,[records[k][2] for k in ks])
  if all(None not in records[k][3] for k in ks):
   append('reverse',dom,j,ks,[records[k][3] for k in ks])
 for dom,j,ks in a5:append('five',dom,j,ks,[records[k][4] for k in ks])
 S=load('rb_qualified.json'); assert len(S)==7 and len(S[0]['rows'])==164
 assert [z['model'] for z in S]==load('sources.json')['rb_precedence'][:7]
 assert all(z['rows'].keys()==S[0]['rows'].keys() for z in S)
 rb={};ties=[]
 for v in S:ties.append(sum(a==b for a,b in v['rows'].values()))
 for k in S[0]['rows']:
  pairs=[s['rows'][k] for s in S]
  rb[k]=('hep-python',k,[int(a<b) if a!=b else None for a,b in pairs])
 bs,summB=split('B',rb,{'hep-python':len(rb)})
 for dom,j,ks in bs:append('B',dom,j,ks,[rb[k][2] for k in ks])
 paired,cm=split('paired',{k:(v[0],v[1],v[2]+v[3]) for k,v in records.items()},pop)
 for dom,j,ks in paired:
  for group,col in [('sameF',2),('sameR',3)]:append(group,dom,j,ks,[records[k][col] for k in ks])
 stats={'common_sensitivity':cm,'raw_A':len(judges[0]),'dedup_A':len(unique),'A':summary,'five':summ5,'B':summB,'order':ordering,'both_complete_rows':sum(None not in v[2] and None not in v[3] for v in records.values()),'reverse_blocks':len(groups['reverse']),'B_ties':ties}
 return groups,stats
if __name__=='__main__':
 assert not P('blocks.json').exists()
 groups,stats=make()
 P('blocks.json').write_text(json.dumps(groups,sort_keys=True))
 stats['blocks_sha256']=hashlib.sha256(P('blocks.json').read_bytes()).hexdigest()
 P('selection.json').write_text(json.dumps(stats,indent=1)+'\n')
 print(json.dumps(stats))
