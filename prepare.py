"""Create a separate working tree from the release; no network or analysis."""
from pathlib import Path
import shutil
r=Path(__file__).resolve().parent;w=r/'work';w.mkdir()
p=w/'prior';p.mkdir()
for f in (r/'code').glob('*.py'):shutil.copyfile(f,w/f.name)
for n in ['design.lock','sources2.json','ADDENDUM.md']:shutil.copyfile(r/'protocol'/n,w/n)
for f in (r/'original/code').iterdir():
 if f.suffix in ['.py','.json']:shutil.copyfile(f,p/f.name)
for n in ['policies.json','enumeration.json','crosscheck.json','contrasts.csv']:
 shutil.copyfile(r/'original/archive'/n,p/n)
print('Prepared. Read README before retrieving source data.')
