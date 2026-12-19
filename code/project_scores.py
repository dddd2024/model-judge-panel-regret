"""Project only named numerical targets from public score prefixes. No benchmark requests."""
from pathlib import Path
import datetime,requests,json,hashlib,math,os,re,time
H=lambda x:hashlib.sha256(x).hexdigest()
cfg=json.loads(Path('sources2.json').read_text(encoding='utf8'))
cache=Path('projections')
cache.mkdir(exist_ok=True)
def one(x):
 while isinstance(x,list):
  if len(x)!=1:raise ValueError('non-scalar')
  x=x[0]
 x=float(x)
 if not math.isfinite(x):raise ValueError('nonfinite')
 return x
def prefix(i,name):
 assert re.fullmatch(r'[\w.\-]+/[\w.\-]+',name)
 assert cfg['source']==['allenai/reward-bench-results','allenai/reward-bench-2-results']
 url='https://huggingface.co/datasets/'+cfg['source'][i]+'/resolve/'+cfg['rev'][i]+'/eval-set-scores/'+name+'.json'
 fields={'chat_template','id','model','model_type','num_correct','results','scores','scores_chosen','scores_rejected','subset','total_completions'}
 buf=bytearray();marked=False
 with requests.get(url,stream=True,headers={'Accept-Encoding':'identity'},timeout=35) as r:
  r.raise_for_status()
  assert r.headers.get('Content-Encoding','identity')=='identity'
  for _ in range(140000):
   line=r.raw.readline(1024)
   if not line or len(line)>=1024:raise RuntimeError('prefix shape')
   y=line.strip().rstrip(b',')
   if y.startswith(b'"') and b'":' in y:
    if marked:raise RuntimeError('unexpected field before subset closed')
    f=json.loads(y.split(b':',1)[0])
    if f not in fields:raise RuntimeError('not a score prefix')
    if f=='subset':marked=True
   buf.extend(line)
   if marked and y==b']':break
  else:raise RuntimeError('length')
 j=json.loads(bytes(buf).rstrip().rstrip(b',')+b'}')
 if j['model']!=name and not (i==0 and name=='Nexusflow/Starling-RM-34B' and j['model']=='berkeley-nest/Starling-RM-34B'):raise RuntimeError('registry mismatch')
 if i==0 and name in cfg['prior_prefix']:assert H(buf)==cfg['prior_prefix'][name]
 n=len(j['subset']); arr=['id','results']+(['scores','num_correct'] if i else ['scores_chosen','scores_rejected'])
 if not all(len(j[k])==n for k in arr):raise RuntimeError('shape mismatch')
 out={k:{} for k in (['if'] if i else ['math','hep'])}
 for a,cat in enumerate(j['subset']):
  key=re.sub('[^a-z]','',cat.lower())
  dest=({'preciseif':'if'} if i else {'mathprm':'math','heppython':'hep'}).get(key)
  if dest is None:continue
  ident=H(str(j['id'][a]).encode())
  if ident in out[dest]:raise RuntimeError('duplicate key')
  if i:
   assert one(j['num_correct'][a])==1
   v=list(map(one,j['scores'][a]));assert len(v)==4
  else:v=[one(j['scores_chosen'][a]),one(j['scores_rejected'][a])]
  if v.count(max(v))==1:
   if abs(one(j['results'][a])-int(v[0]==max(v)))>1e-7:raise RuntimeError('score order check')
  out[dest][ident]=v
 counts={k:len(v) for k,v in out.items()}
 if counts!=({'if':160} if i else {'math':447,'hep':164}):raise RuntimeError('target count '+str(counts))
 return {'rows':out,'meta':dict(model=name,internal_name=j['model'],repo=i,template=j.get('chat_template'),sha256=H(buf),size=len(buf),keys=list(j),counts=counts)}
def get(i,name):
 dst=cache/(H((name+cfg['rev'][i]).encode())+'.json')
 if not dst.exists():
  for n in range(3):
   try:r=prefix(i,name);break
   except requests.RequestException:
    if n==2:raise
    time.sleep(2+n)
  dst.write_text(json.dumps(r,sort_keys=True,separators=(',',':')),encoding='utf8')
 val=json.loads(dst.read_text(encoding='utf8'))
 print('verified',i,name,val['meta']['counts'],flush=True)
 return val
if __name__=='__main__':
 assert not Path('score_input.json').exists()
 meta=[];fail={};bridge=[];store=[{},{}];ref={}
 for i,ls in enumerate([list(dict.fromkeys(cfg['original']+cfg['bridge_order'])),cfg['bridge_order']]):
  for name in ls:
   if i and name not in store[0]:continue
   if not i and name not in cfg['original'] and len(store[0].keys() & set(cfg['bridge_order']))>=11:break
   try:
    p=get(i,name)
    for target,r in p['rows'].items():
     if set(r)!=ref.setdefault(target,set(r)):raise RuntimeError('ID set mismatch')
    store[i][name]=p['rows'];meta.append(p['meta'])
    if i:bridge.append(name)
    if i and len(bridge)==7:break
   except Exception as ex:
    why=str(ex)[:75] if type(ex)==RuntimeError else type(ex).__name__
    print('exclude',i,name,why,flush=True);fail[str(i)+'_'+name]=why
    if name in cfg['original'] and not i:break
    if i and len(fail)>=4 and not bridge:break
  if not i and not set(cfg['original'])<=store[0].keys():break
 info={'headers':meta,'excluded':fail,'bridge':bridge,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
 print('bridge',bridge,flush=True)
 Path('coverage2.json').write_text(json.dumps(info,indent=2)+'\n',encoding='utf8')
 assert len(bridge)==7 and set(cfg['original'])<=store[0].keys()
 val={k:[store[i][a][name] for a in models] for k,i,name,models in [('C',0,'math',cfg['original']),('D',1,'if',bridge),('E',0,'math',bridge),('F',0,'hep',bridge)]}
 raw=json.dumps(val,sort_keys=True,separators=(',',':')).encode()
 Path('score_input.json').write_bytes(raw)
 info['input_sha256']=H(raw)
 Path('coverage2.json').write_text(json.dumps(info,indent=2)+'\n',encoding='utf8')
