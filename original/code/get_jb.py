"""Extract machine verdict facts in memory, no prompt or response persistence."""
from pathlib import Path
import collections,hashlib,requests,base64,datetime,time,sys,json,os,re
P=Path
sha=lambda x:hashlib.sha256(x).hexdigest()
def stamp():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def save(p,d):
 tmp=P(str(p)+'.part')
 tmp.write_text(json.dumps(d,sort_keys=True,indent=1,ensure_ascii=False)+'\n',encoding='utf8')
 tmp.replace(p)
def check(b,s):
 return len(b)==s['bytes'] and hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==s['hash']
def fetch(s,rev):
 urls=['https://api.github.com/repos/ScalerLab/JudgeBench/git/blobs/'+s['hash'],'https://raw.githubusercontent.com/ScalerLab/JudgeBench/'+rev+'/'+s['path']]
 err=[]
 for url in urls:
  try:
   r=requests.get(url,headers={'Accept':'application/vnd.github.raw+json'},timeout=28)
   if not r.ok:err.append(r.status_code);continue
   raw=r.content
   if not check(raw,s) and 'json' in r.headers.get('Content-Type',''):raw=base64.b64decode(r.json()['content'])
   if check(raw,s):return raw
   err.append('object mismatch')
  except Exception as e:err.append(type(e).__name__)
 raise ValueError(str(err))
def vote(j,flip):
 v=j.get('decision') if type(j)==dict else None
 if v in ('A>B','B>A'):return ('B' if v=='A>B' else 'A') if flip else v[0]
 return 'T' if v=='A=B' else '?'
def read(b):
 out={}
 for row in b.splitlines():
  if not row.strip():continue
  obj=json.loads(row)
  src=str(obj['source']);sid=str(obj['original_id'])
  domain=next((k for k in ['mmlu-pro','livebench-reasoning','livebench-math','livecodebench'] if src.lower().startswith(k)),None)
  if not domain or obj['label'] not in ('A>B','B>A'):raise ValueError('schema')
  key=sha(str(obj['pair_id']).encode())
  cluster=sha((src+'|'+sid).encode())
  prompt=sha(' '.join(obj['question'].split()).encode())
  signature=sha(json.dumps([obj[k] for k in ['question','response_A','response_B','label']],ensure_ascii=False).encode())
  js=obj.get('judgments') or []
  if key in out:raise ValueError('duplicate pair')
  r=[domain,cluster,prompt,signature,obj['label'][0],vote(js[0] if js else None,False),vote(js[1] if len(js)>1 else None,True)]
  out[key]=r
 return out
def main():
 config=json.loads(P("sources.json").read_text())
 assert config['revision']=='e2c52c284e735e139b3daa61c206ee208f36c461'
 cache=P('cache');cache.mkdir(exist_ok=True)
 logs={}
 for i,s in enumerate(config['judges']):
  dst=cache/('judge%02d.json'%i)
  if not dst.exists():
   try:
    b=fetch(s,config['revision'])
    e={'verified_blob':s['hash'],'sha256':sha(b),'name':s['name'],'rows':read(b),'utc':stamp()}
    del b
    save(dst,e)
   except Exception as ex:
    print('failed',i,type(ex).__name__,str(ex)[:88],flush=True);continue
  e=json.loads(dst.read_text());assert e['verified_blob']==s['hash']
  data=list(e['rows'].values())
  logs[str(i)]={**{k:v for k,v in e.items() if k!='rows'},'n':len(data),'counts':[dict(collections.Counter(row[p] for row in data)) for p in (5,6)]}
  print(i,logs[str(i)]['n'],[sum(x.get(v,0) for v in ['?','T']) for x in logs[str(i)]['counts']],flush=True)
 save(P('jb_coverage.json'),logs)
 if len(logs)<7:sys.exit(2)
if __name__=='__main__':main()
