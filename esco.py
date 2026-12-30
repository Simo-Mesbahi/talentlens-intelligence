import duckdb, subprocess, json, urllib.parse,concurrent.futures as cf, pathlib, time
D=pathlib.Path('raw/esco'); D.mkdir(parents=True,exist_ok=True)
base='https://ec.europa.eu/esco/api/resource/skill?uri='
def fetch(uri):
 f=D/(uri.split('/')[-1]+'.json')
 if not f.exists():
  time.sleep(.4)
  p=subprocess.run(['curl','-fsSL','--max-time','22',base+urllib.parse.quote(uri,safe='')],capture_output=True)
  if p.returncode==0 and p.stdout.startswith(b'{') and json.loads(p.stdout).get('uri')==uri: f.write_bytes(p.stdout)
if __name__=='__main__':
 ids=duckdb.sql("select skill_uri from 'raw/skills.csv' where regexp_full_match(skill_uri,'http://data.europa.eu/esco/skill/[a-f0-9-]{36}') group by 1 order by count(*) desc,1 limit 120").fetchall()
 with cf.ThreadPoolExecutor(3) as ex: list(ex.map(fetch,[x[0] for x in ids]))
 print(len(list(D.glob('*.json'))))
