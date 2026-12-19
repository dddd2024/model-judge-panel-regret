"""Offline release check. Use the standard library. Optional flag --reconstructed compares a fresh run."""
from pathlib import Path
import csv,json,hashlib,math,sys
from fractions import Fraction as F
from collections import Counter
R=Path(__file__).resolve().parent
A=R/'archive'
Z=R/'code'
assert __debug__,'Run without -O.'
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def load(name,d=A):return json.loads((d/(name+'.json')).read_text(encoding='utf-8'))
def table(d):return list(csv.DictReader((d/'contrasts.csv').open(newline='',encoding='utf-8')))
def zero_time(x):
    if isinstance(x,dict):return {k:zero_time(y) for k,y in x.items() if k not in {'utc','cpu_s','end','started'}}
    if isinstance(x,list):return [zero_time(y) for y in x]
    return x
def agree(x,y):
    if isinstance(x,dict):
        assert x.keys()==y.keys()
        for k in x:agree(x[k],y[k])
    elif isinstance(x,list):
        assert len(x)==len(y)
        for a,b in zip(x,y):agree(a,b)
    elif isinstance(x,float):assert math.isclose(x,y,abs_tol=1e-8,rel_tol=1e-9),(x,y)
    else:assert x==y,(x,y)
def source_check():
    for t in ['jb_coverage','rb_coverage2']:
        agree(zero_time(load(t)),zero_time(load(t,Z)))
    for f in ['rb_qualified.json']:
        assert sha(Z/f)==load('input_fingerprints')[f]
    print('Verified source digests and projection. No new model calls.')
def main():
    for line in (R/'SHA256SUMS').read_text().splitlines():
        digest,path=line.split('  ',1)
        assert sha(R/path)==digest,path
    for line in (R/'protocol/issue.lock').read_text().splitlines()[1:]+(R/'protocol/before_results.lock').read_text().splitlines()[1:]:
        h,n=line.split()
        p=(R/'protocol'/n) if (R/'protocol'/n).is_file() else (Z/n)
        assert sha(p)==h,n
    q=load('theory')
    assert sum(q['tables_by_state'].values())==297200 and sum(q['template_profiles'].values())==7570
    assert q['checked_partition_column_pairs']==4288
    assert max(map(F,q['full_regret_by_state'].values()))==F(7,75)
    for n,vg,vd in [('X',F(3,5),F(3,5)),('Y',F(-1,15),F(-1,15)),('X2',F(2,45),F(-1,45)),('Y2',F(-1,45),F(1,45))]:
        g=q['direct'][n]
        assert [F(a)-F(b) for a,b in zip(g['P'],g['U'])]==[F(0),vg,vd]
    s=load('summary');cc=load('crosscheck');pol=load('policies');sel=load('selection')
    rr=table(A)
    assert len(rr)==77 and len(rr)*8==cc['validation_cells']==616
    assert sel['blocks_sha256']==load('input_fingerprints')['blocks.json']
    for item in rr:
        for key in ['base','post','paired','twocov']:
            assert int(item[key+'P'])-int(item[key+'U'])==int(item[key])
        for suf in ['U','P','']:
            assert int(item['base'+suf])+int(item['post'+suf])-int(item['twocov'+suf])==int(item['paired'+suf])
        d=int(item['paired']);g=int(item['post'])
        assert int(item['bad'])==(d<0<g) and int(item['opposite'])==(g<0<d)
        if item['group'] in ['A','B']:
            l,h,z=map(int,(item['loD'],item['hiD'],item['d450']))
            assert l<=z<=h and 450*d==z*int(item['den']) and int(item['base'])==0
            assert int(item['ambiguous'])==(l<0<h)
            assert int(item['point'])==(l==h)
            a,b=max(0,-l),max(0,h)
            w=F(a,a+b) if a+b else F(1,2)
            assert F(item['robustP'])==w
            assert F(item['realized'])==(w*z-min(z,0))/450
            assert F(item['bound'])==w*b/450 and F(item['coin'])==F(abs(z),900)
    for name,x in s.items():
        rows=[i for i in rr if name in [i['group'],i['subset']] or i['group']=='A' and i['domain']==name]
        assert len(rows)==x['blocks'] and x['items']==len(rows)*6
        for col in ['post','paired','twocov','base']:
            for f,suf in [('delta',''),('U','U'),('P','P')]:
                assert sum(F(int(i[col+suf]),int(i['den'])) for i in rows)==F(x[col][f])
            pp=100*(math.sqrt(F(x[col]['P']))-math.sqrt(F(x[col]['U'])))/x['items']
            assert abs(pp-x[col]['pp'])<1e-10
        assert [sum(int(i[c]) for i in rows) for c in ('bad','opposite')]==[x['bad'],x['opposite']]
        assert x['nneg']==sum(int(i['paired'])<0 for i in rows)
        assert x['tieD']==sum(int(i['paired'])==0 for i in rows)
        assert x['tieG']==sum(int(i['post'])==0 for i in rows)
        if 'ambD' in x:
            assert sum(int(i['ambiguous']) for i in rows)==x['ambD']
            assert sum(int(i['point']) for i in rows)==x['pointD']
            assert sum(int(i['loG'])<0<int(i['hiG']) for i in rows)==x['ambG']
            assert all(sum(F(i[k]) for i in rows)==len(rows)*F(x[k]) for k in ['bound','realized','coin'])
            assert [sum(F(int(i[k]),450) for i in rows) for k in ['loD','hiD']]==list(map(F,x['batch_range_if_independent_fibers']))
    c=cc['certificate']
    assert c['dev']['exact_gap']==c['dev']['baseline_lower']=='-977/56775'
    assert sum(F(v) for k,v in c['weights'])==1
    for key in ('dev','held','B'):
        o=pol['assessments'][key]['mixture']
        for f in ['paired','base','worst','min']:assert abs(o[f]-float(F(c[key]['exact_gap'])))<1e-9
        assert abs(o['twocov'])+abs(o['post'])<1e-9
    assert cc['abstention']['bounds']==[0,45,-763,1401,-1094,1403]
    print('Offline checks pass. All 77 block records and their summaries agree.')
    print('Balanced matrices 297200. Templates 7570. Verified moment entries 616.')
    print('Main events and ambiguous directions',[(s[k]['bad'],s[k]['ambD'],s[k]['blocks']) for k in ('A','B')])
    if '--sources' in sys.argv or '--reconstructed' in sys.argv:source_check()
    if '--reconstructed' in sys.argv:
        assert sha(Z/'blocks.json')==sel['blocks_sha256']
        assert rr==table(Z)
        for t in ['selection','theory','enumeration','summary','policies','crosscheck']:
            agree(zero_time(load(t)),zero_time(load(t,Z)))
        print('Reconstruction agrees with the frozen aggregates.')
if __name__=='__main__':main()
