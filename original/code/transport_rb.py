"""Read only the public ID / machine-score / subset prefix via TLS.
Do not access preference-test files or parse any prompt, text or conversation fields.
Nothing but HEP Python numerical facts and provenance is written."""
import sys,re,os,hashlib,json,time,requests,datetime,collections,math
from pathlib import Path as P
sha=lambda x:hashlib.sha256(x).hexdigest()
def get(reg,ds,rev):
 url='https://huggingface.co/datasets/'+ds+'/resolve/'+rev+'/eval-set-scores/'+reg+'.json'
 with requests.get(url,stream=True,headers={'Accept-Encoding':'identity'},timeout=30) as r:
  if r.status_code not in [200,206]: raise RuntimeError('HTTP '+str(r.status_code))
  if r.headers.get('Content-Encoding','identity')!='identity':raise RuntimeError('content-encoding')
  inp=r.raw
  count=0;ids=[];chosen=[];reject=[];hep=[]
  # Published serialization is a sorted-key, indented object of column arrays.
  # Read one physical line at a time and stop at the subset column.
  col=None;cols=[];nest=0;size=0;hasher=hashlib.sha256()
  for i in range(50000):
   b=inp.readline(512)
   if not b or len(b)>=512:raise RuntimeError('unverified or incomplete prefix')
   size+=len(b);hasher.update(b)
   q=b.strip().rstrip(b',')
   if q==b'{':continue
   if col is None:
    key,sep,val=q.partition(b':')
    if not sep:raise RuntimeError('format near line '+str(i)+' after '+str(cols[-1:]))
    col=json.loads(key)
    if col not in ('chat_template','id','model','model_type','results','scores_chosen','scores_rejected','subset'):
     raise RuntimeError('refuse unexpected column')
    cols.append(col)
    if val.strip()!=b'[':
     if col not in ('chat_template','model','model_type'):raise RuntimeError('unexpected scalar')
     col=None
    continue
   if q==b'[' and col in ('results','scores_chosen','scores_rejected'):
    nest+=1; continue
   if q==b']':
    if nest: nest-=1;continue
    if col=='subset':break
    col=None;continue
   if col=='id': ids.append(q)
   elif col=='scores_chosen':chosen.append(q)
   elif col=='scores_rejected':reject.append(q)
   elif col=='subset':
    if q==b'"hep-python"':hep.append(count)
    count+=1
  if not col=='subset' or not hep or len(chosen)!=count or len(reject)!=count or len(ids)!=count:raise RuntimeError('column sizes '+str([count,len(chosen),len(reject),len(ids)]))
 rows={}
 for j in hep:
  k=sha(str(json.loads(ids[j])).encode())
  a=float(chosen[j]);b=float(reject[j])
  if k in rows or not (math.isfinite(a) and math.isfinite(b)):raise RuntimeError('key or value')
  rows[k]=[a,b]
 return {'model':reg,'cols':cols,'bytes_read':size,'prefix_sha256':hasher.hexdigest(),'n':len(rows),'rows':rows}
def main():
 cfg=json.loads(P('sources.json').read_text(encoding='utf8'))
 assert cfg['rb_dataset']=='allenai/reward-bench-results' and cfg['rb_revision']=='96302cc604e4f257dc526272c803c4eff27e3469'
 out=P('rb_qualified.json')
 if out.exists(): raise SystemExit('use existing projection')
 selected=[];errors={};ref=None
 for reg in cfg['rb_precedence']:
  try:
   assert re.fullmatch('[A-Za-z0-9_./-]+',reg)
   v=get(reg,cfg['rb_dataset'],cfg['rb_revision'])
   keys=set(v['rows'])
   if len(keys)!=164:raise RuntimeError('unexpected HEP Python ID count '+str(len(keys)))
   if ref is not None and keys!=ref:raise RuntimeError('different key set')
   ref=keys
   print(reg,v['n'],v['cols'],v['bytes_read'],flush=True)
   selected.append(v)
   if len(selected)==7:break
  except Exception as exc:
   errors[reg]=str(exc)[:85] if type(exc)==RuntimeError else type(exc).__name__
   print(reg,errors[reg],flush=True)
   if len(errors)==2 and not selected:break
 meta={'dataset':cfg['rb_dataset'],'revision':cfg['rb_revision'],'access':'metadata and numeric score columns only. Stop at subset. Exclude non-HEP and text.','qualified':[{k:v for k,v in s.items() if k!='rows'} for s in selected],'excluded':errors,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
 P('rb_coverage2.json').write_text(json.dumps(meta,indent=2)+'\n',encoding='utf8')
 if len(selected)!=7:raise SystemExit(2)
 out.write_text(json.dumps(selected,sort_keys=True,separators=(',',':')),encoding='utf8')
 print('projection sha',sha(out.read_bytes()))
if __name__=='__main__':main()
