import json, subprocess,hashlib
from pathlib import Path
url="https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/nama_10_fte?lang=EN&unit=EUR&geo=LU&geo=FR&geo=BE&geo=DE&geo=EU27_2020&sinceTimePeriod=2010"
p=Path('raw/ft.json');p.parent.mkdir(exist_ok=True)
if not p.exists():subprocess.run(['curl','-fsSL',url,'-o',str(p)],check=True)
a=json.loads(p.read_text());assert a['id']==['freq','unit','geo','time'] and a['size'][:3]==[1,1,5]
geo=a['dimension']['geo']['category']['index'];year=a['dimension']['time']['category']['index']
rows=[[y,*[a['value'].get(str(geo[g]*len(year)+year[y])) for g in ['LU','BE','DE','FR','EU27_2020']]] for y in sorted(year)]
assert all(x is not None and x>0 for r in rows for x in r[1:])
Path('public/earnings.json').write_text(json.dumps({'url':url,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'updated':a['updated'],'columns':['Year','LU','BE','DE','FR','EU27_2020'],'rows':rows},indent=2))
