"""Score the fixed December nowcast against an ADEM CSV AFTER publication. No retraining."""
import csv,hashlib,sys,json,datetime
from pathlib import Path
def score(path):
 rows=list(csv.DictReader(path.open(encoding='utf-8-sig')))
 def one(month):
  matches=[r for r in rows if r['Nature_contrat']=='Emploi' and datetime.datetime.strptime(r['Date'],'%d-%m-%Y').strftime('%Y-%m')==month]
  if len(matches)!=1:raise ValueError('Missing or ambiguous monthly release: '+month)
  return matches[0]
 audit={'sourceSHA256':hashlib.sha256(path.read_bytes()).hexdigest(),'period':'2026-12','vintage':'2026-12-30','targets':{}}
 latest=one('2026-12');prior=one('2026-11')
 f=Path('public/forward.json')
 if hashlib.sha256(f.read_bytes()).hexdigest()!=json.load(open('release-lock.json'))[str(f)]:raise ValueError('Forecast snapshot changed')
 for key,col in [('Vacancies','Stock_postes_vacants'),('New positions','Postes_declares')]:
  a=json.load(f.open())[key]
  actual=int(latest[col]);base=a['actual'][-1]
  if actual<0:raise ValueError('Negative count')
  m=next(x for x in a['scores'] if x['model']==a['selected'])
  audit['targets'][key]=dict(firstObserved=actual,model=m['model'],forecast=m['forecast'],novemberRevised=int(prior[col])!=base,absoluteError=abs(actual-m['forecast']),persistenceError=abs(actual-base),covered=m['low']<=actual<=m['high'])
 return audit
if __name__=='__main__':print(json.dumps(score(Path(sys.argv[1])),indent=2))
