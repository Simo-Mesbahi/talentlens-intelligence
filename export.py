import pandas as pd,numpy as np,duckdb,json,networkx as nx,itertools,re,os
from pathlib import Path
from rank_bm25 import BM25Okapi
from sklearn.feature_extraction.text import TfidfVectorizer
from collections import Counter
from ingest import digest
D=Path('warehouse')/Path('warehouse/latest').read_text()
out=Path('public');out.mkdir(exist_ok=True)
meta=json.loads((D/'manifest.json').read_text())
db=duckdb.connect(str(D/'market.db'),read_only=True)
def q(s):return db.sql(s).df()
def rows(d):return json.loads(d.to_json(orient='values',double_precision=4))
def write(name,obj):
 (out/name).write_text(json.dumps(obj,ensure_ascii=False,separators=(',',':'),allow_nan=False,default=lambda v:v.item()))
data=json.load(open('models.json'))
data.update({k:meta[k] for k in ['quality','vintage','seconds','checked']})
data['market']=rows(q("select strftime(Date,'%Y-%m'),flow,stock,seekers,pressure from market order by Date"))
data['sectors']=rows(q("select strftime(Date,'%Y-%m'),sector,flow,stock from sector order by Date desc,flow desc,sector"))
data['salary']=rows(q("select industry,yr,round(max(pay) filter(sex='Total')),round(max(pay) filter(sex='Women')),round(max(pay) filter(sex='Men')) from wages group by 1,2 order by yr desc,3 desc"))
eu=json.load(open(D/'eu.json')); time=eu['dimension']['time']['category']['index']
assert eu['size'][:-2]==[1]*5 and len(time)==eu['size'][-1]
data['eu']={k:[[t,eu['value'][str(j*len(time)+i)]] for t,i in time.items() if str(j*len(time)+i) in eu['value']] for k,j in eu['dimension']['geo']['category']['index'].items()}
data['euDate']=eu['updated']
data['sources']={n:d for n,d in meta['files'].items() if '/' not in n}
# Deduplicate skill mentions at vacancy level, never multiply by positions.
ads=q('select distinct vacancy_id,skill from skill')
counts=ads.skill.value_counts()
top=set(counts.head(100).index)
pairs=Counter()
for skills in ads[ads.skill.isin(top)].groupby('vacancy_id').skill.agg(list):
 pairs.update(itertools.combinations(sorted(skills),2))
N=meta['quality']['ads']
g=nx.Graph()
for (a,b),n in sorted(pairs.items()):
 lift=n*N/(int(counts[a])*int(counts[b]))
 if n>=300 and lift>1.4:g.add_edge(a,b,weight=lift,n=n)
groups={s:i+1 for i,c in enumerate(nx.community.louvain_communities(g,seed=4)) for s in c}
data['pairs']=sorted([[a,b,d['n'],round(d['weight'],2),groups[a],groups[b]] for a,b,d in g.edges(data=True)],key=lambda r:(-r[2],r[0],r[1]))
data['skills']=rows(q("""with c as (select skill,count(distinct vacancy_id) n,count(distinct vacancy_id) filter(year=2025 and month<=6) a,count(distinct vacancy_id) filter(year=2026 and month<=6) b from skill group by 1),t as (select count(distinct vacancy_id) filter(year=2025 and month<=6) a,count(distinct vacancy_id) filter(year=2026 and month<=6) b from raw_read)
select c.skill,n,c.a,c.b,100*(c.b/t.b-c.a/t.a) from c,t where n>=50 order by n desc,1""".replace('raw_read',"'raw/skills.csv'")))
data['jobs']=rows(q("""with a as (select code,job,count(distinct vacancy_id) n from 'raw/skills.csv' s cross join lateral (select s.occupation_label job,s.occupation_code code) group by 1,2 having count(distinct vacancy_id)>=50),b as (select code,skill,count(distinct vacancy_id) k from skill group by 1,2 having count(distinct vacancy_id)>=10)
select code,job,n,skill,k from a join b using(code) qualify row_number() over(partition by code order by k desc,skill)<=10 order by n desc,code,k desc,skill"""))
labels=json.load(open(D/'labels.json'))
data['esco']=labels
tok=lambda s:re.findall(r'\w+',s.lower())
docs=[' '.join(x[1:]).lower() for x in labels]
bm=BM25Okapi([tok(x) for x in docs])
v=TfidfVectorizer(analyzer='char_wb',ngram_range=(3,5));X=v.fit_transform(docs)
res=[]
for i,(uri,en,*_) in enumerate(labels):
 f=Path('raw/esco')/(uri.split('/')[-1]+'.json')
 assert digest(f)==meta['files'][str(f.relative_to('raw'))]['sha256']
 alt=json.load(open(f)).get('alternativeLabel',{}).get('en',[])
 query=next((a for a in sorted(alt) if a.lower()!=en.lower() and len(a)>2),None)
 if not query: continue
 t=(X@v.transform([query]).T).toarray().ravel();b=bm.get_scores(tok(query))
 for method,z in [('TF-IDF',t),('BM25',b),('Hybrid',t+b/max(b.max(),1e-9))]:
  rank=1+sum(z>z[i])+sum(z[:i]==z[i])
  hit=z[i]>0 and rank<=5
  res.append([method,hit/5,int(hit),1/rank if hit else 0,1/np.log2(rank+1) if hit else 0])
data['search']=pd.DataFrame(res,columns=['method','P@5','R@5','MRR@5','NDCG@5']).groupby('method').mean().round(4).to_dict('index')
data['queries']=len(res)//3
for k in ['jobs','sectors','skills','pairs','esco']:
 write(k+'.json',data.pop(k))
write('data.json',data)
print(data['search'],data['quality'])
