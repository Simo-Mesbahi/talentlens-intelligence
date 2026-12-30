"""Rebuild from a pinned ADEM vintage. Keep raw observations outside Git."""
from pathlib import Path
import json, hashlib, subprocess, datetime, shutil, sys, time
import duckdb, pandas as pd, pandera.pandas as pa
from esco import base
from urllib.parse import quote
raw=Path('raw');raw.mkdir(exist_ok=True)
url='https://download.data.public.lu/resources/chiffres-cles-de-ladem/'
urls={'skills.csv':url+'20260720-090109/datasc-skills-vacancies.csv','offres-series.csv':url+'20261221-100121/offres-series.csv','offres-details.csv':url+'20261221-100129/offres-details.csv','de-dispo-profils.csv':url+'20261221-100120/de-dispo-profils.csv','pay.csv':'https://lustat.statec.lu/rest/data/LU1,DF_C1202,1.0/?format=csvfilewithlabels','eu.json':'https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/une_rt_m?lang=EN&age=TOTAL&sex=T&unit=PC_ACT&s_adj=SA&geo=LU&geo=FR&geo=BE&geo=DE&geo=EU27_2020&sinceTimePeriod=2015-01'}
def digest(f):
 with open(f,'rb') as h:return hashlib.file_digest(h,'sha256').hexdigest()
def run():
 start=time.monotonic()
 for n,u in urls.items():
  if not (raw/n).exists() or '--refresh' in sys.argv:
   tmp=raw/(n+'.part')
   subprocess.run(['curl','-fsSL','--retry','2',u,'-o',str(tmp)],check=True)
   if (raw/n).exists(): (raw/n).replace(raw/(digest(raw/n)+'.bak'))
   tmp.replace(raw/n)
 if not list((raw/'esco').glob('*.json')):subprocess.run([sys.executable,'esco.py'],check=True)
 meta={n:dict(url=u,sha256=digest(raw/n),bytes=(raw/n).stat().st_size) for n,u in urls.items()}
 es=[]
 for f in sorted((raw/'esco').glob('*.json')):
  a=json.loads(f.read_bytes());es.append([a['uri'],*[a['preferredLabel'].get(l,'') for l in ['en','fr','de','nl']]])
  meta[str(f.relative_to(raw))]=dict(url=base+quote(a['uri'],safe=''),sha256=digest(f))
 assert es
 key=hashlib.sha256(json.dumps(meta,sort_keys=True).encode()).hexdigest()[:12]
 path=Path('warehouse')/key;path.mkdir(parents=True,exist_ok=True)
 db=duckdb.connect(str(path/'market.db'));db.execute("set threads=3;set memory_limit='2GB'")
 def sql(q):return db.execute(q)
 sql("""create or replace table raw_skills as select * from 'raw/skills.csv';
 create or replace table skill as select distinct vacancy_id,year,month,occupation_code code,occupation_label job,skill,skill_uri uri from raw_skills where skill is not null;
 create or replace table jobs as select Date,Postes_declares as flow,Stock_postes_vacants as stock from 'raw/offres-series.csv' where Nature_contrat='Emploi';
 create or replace table seekers as select last_day(Date) as Date,sum(Personnes)::int as seekers from 'raw/de-dispo-profils.csv' group by Date;
 create or replace table sector as select last_day(Date) as Date,coalesce(NACE,'Unclassified') sector,sum(Postes_declares)::int as flow,sum(Stock_postes_vacants)::int as stock from 'raw/offres-details.csv' where Nature_contrat='Emploi' group by 1,2;
 create or replace table market as select Date,flow,stock,seekers,100.*stock/seekers as pressure from jobs join seekers using(Date) order by Date;
 create or replace table wages as select "NACE Rev.2" as industry,case GENDER when 'A01' then 'Total' when 'A02' then 'Men' when 'A03' then 'Women' end as sex,TIME_PERIOD as yr,OBS_VALUE as pay from 'raw/pay.csv' where OBS_VALUE is not null;""")
 m=sql('select * from market order by Date').df()
 pa.DataFrameSchema({k:pa.Column(int,checks=pa.Check.ge(0),coerce=True) for k in ['flow','stock','seekers']}).validate(m)
 assert len(m)==len(pd.date_range(m.Date.min(),m.Date.max(),freq='ME'))==m.Date.nunique() and m.seekers.min()>0
 assert not sql('select vacancy_id from raw_skills group by 1 having count(distinct occupation_code)>1 or count(distinct year*100+month)>1').fetchone()
 checks=sql('select count(*),count(distinct vacancy_id),count(*)-count(skill),count(distinct skill), count(skill)-(select count(*) from skill) from raw_skills').fetchone()
 delta=sql('select count(*) from (select Date,sum(flow) a,sum(stock) b from sector group by 1) join jobs using(Date) where a!=flow or b!=stock').fetchone()[0]
 print(key,checks,delta)
 quality=dict(rows=checks[0],ads=checks[1],missing=checks[2],skills=checks[3],duplicates=checks[4],mismatchMonths=delta,esco=len(es))
 for table in ['skill','market','sector','wages']:
  sql(f"copy {table} to '{path}/{table}.parquet' (format parquet,compression zstd)")
 sql('drop table raw_skills');db.close()
 (path/'labels.json').write_text(json.dumps(es))
 shutil.copyfile(raw/'eu.json',path/'eu.json')
 (path/'manifest.json').write_text(json.dumps(dict(vintage=key,files=meta,quality=quality,checked=datetime.datetime.now(datetime.timezone.utc).isoformat(),seconds=round(time.monotonic()-start,2)),indent=2))
 Path('warehouse/latest').write_text(key)
if __name__=='__main__':run()
