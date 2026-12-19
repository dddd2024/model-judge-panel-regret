"""Validate archived HEP projections with a second, JSON structural parser.
Reads only fixed-length prefixes. Requires the original projection and receipt files.
No panel calculation and no persistence of row data."""
import requests, hashlib, json
from pathlib import Path
def scalar(x):
    while isinstance(x,list):
        assert len(x)==1
        x=x[0]
    return float(x)
def sha(b):
    return hashlib.sha256(b).hexdigest()
def main():
    meta=json.loads(Path('rb_coverage2.json').read_text())
    proj=json.loads(Path('rb_qualified.json').read_text())
    checks=[]
    assert len(proj)==len(meta['qualified'])==7
    assert meta['dataset']=='allenai/reward-bench-results'
    assert meta['revision']=='96302cc604e4f257dc526272c803c4eff27e3469'
    for m,k in zip(meta['qualified'],proj):
        assert m['model']==k['model']
        url='https://huggingface.co/datasets/'+meta['dataset']+'/resolve/'+meta['revision']+'/eval-set-scores/'+m['model']+'.json'
        with requests.get(url,stream=True,headers={'Accept-Encoding':'identity'},timeout=45) as r:
            r.raise_for_status()
            raw=r.raw.read(int(m['bytes_read']))
            assert sha(raw)==m['prefix_sha256']
        rec=json.loads(raw.rstrip().rstrip(b',')+b'}')
        assert list(rec)==m['cols']
        assert all(len(rec[i])==len(rec['subset']) for i in ['id','scores_chosen','scores_rejected','results'])
        p={}
        for i,sub in enumerate(rec['subset']):
            if sub!='hep-python':continue
            ident=sha(str(rec['id'][i]).encode())
            assert ident not in p
            p[ident]=[scalar(rec[name][i]) for name in ['scores_chosen','scores_rejected']]
        assert p==k['rows'] and len(p)==164
        print('JSON structure and projection match',m['model'],len(p),flush=True)
        checks.append({'model':m['model'],'aligned_pairs':len(p),'prefix_verified':True})
    Path('prefix_check.json').write_text(json.dumps(checks,indent=1)+'\n')
if __name__=='__main__':main()
