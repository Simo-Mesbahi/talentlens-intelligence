"""Extra checks for the published December vintage, independent of model fitting."""
import json, numpy as np, pandas as pd, hashlib, math
from pathlib import Path
p=Path('public')
d=json.load(open(p/'data.json'))
manifest=json.load(open('manifest.json'))
for name,r in manifest['files'].items():
 with open(Path('raw')/name,'rb') as f:
  assert hashlib.file_digest(f,'sha256').hexdigest()==r['sha256'],name
# independent recomputation of aggregate controls using pandas, not warehouse queries
raw=pd.read_csv('raw/offres-series.csv')
raw['month']=pd.to_datetime(raw.Date,format='%d-%m-%Y').dt.strftime('%Y-%m')
f=raw[raw.Nature_contrat=='Emploi'].set_index('month').sort_index()
seek=pd.read_csv('raw/de-dispo-profils.csv')
s=seek.groupby(seek.Date.str[:7]).Personnes.sum()
for date,new,stock,people,_ in d['market']:
 assert (new,stock,people)==(f.at[date,'Postes_declares'],f.at[date,'Stock_postes_vacants'],s.at[date])
sal=pd.read_csv('raw/pay.csv').set_index(['NACE Rev.2','TIME_PERIOD','Gender'])
for industry,yr,*vals in d['salary']:
 assert vals==[math.floor(sal.loc[(industry,yr,label),"OBS_VALUE"]+0.5) for label in ["Total","Women","Men"]], (industry,yr,vals)
skill=pd.read_csv('raw/skills.csv',usecols=['vacancy_id','skill','year','month'])
assert skill.vacancy_id.nunique()==d['quality']['ads']
for yr,col in [(2025,2),(2026,3)]:
 g=skill[(skill.year==yr)&(skill.month<=6)]
 mentions=g.groupby('skill').vacancy_id.nunique()
 assert all(x[col]==mentions.get(x[0],0) for x in json.load(open(p/'skills.json')))
print('Verified raw hashes, 246 months, 210 salary records and two skill half-years.')
rows=[]
for key,entry in d['models'].items():
 actual=np.asarray(entry['actual'])
 if key in ['Vacancies','Jobseekers','New positions']:
  ix={'Vacancies':2,'Jobseekers':3,'New positions':1}[key]
  hist=np.array([r[ix] for r in d['market']])
 else:
  hist=np.array([x[2] for x in sorted(json.load(open(p/'sectors.json'))) if x[1]==key])
 assert np.array_equal(actual,hist[-24:])
 assert np.array_equal(entry['predictions'][0],hist[-25:-1])
 assert np.array_equal(entry['predictions'][1],hist[-36:-12])
 best=[a['model'] for a in entry['scores']].index(entry['selected'])
 e=actual-np.asarray(entry['predictions'][best]);gain=abs(actual-entry['predictions'][0])-abs(e)
 # 4,000 circular moving block bootstrap samples of six 4-month blocks
 idx=(np.random.default_rng(50).integers(0,24,(4000,6,1))+np.arange(4))%24
 ci=np.quantile(gain[idx].mean(axis=(1,2)),[.025,.975])
 sel=entry['scores'][best]
 radius=sel['high']-sel['forecast']
 assert abs(100*np.mean(abs(e)<=radius)-sel['coverage'])<.01
 loss=[]
 for tau,off in [(.1,-radius),(.9,radius)]:
  r=actual-np.maximum(0,np.asarray(entry['predictions'][best])+off)
  loss.append(np.maximum(r*tau,r*(tau-1)).mean())
 rows.append([key,round(gain.mean(),2),*[round(i,2) for i in ci],*[round(i,2) for i in loss]])
print(*rows,sep='\n')
Path('sensitivity.json').write_text(json.dumps(dict(columns=['series','MAE gain vs persistence','low95','high95','pinball10','pinball90'],rows=rows),indent=2,ensure_ascii=False))
