"""Run offline semantic study on ADEM/ESCO labels. No profiles or personal data."""
from pathlib import Path
import numpy as np, json, subprocess, hashlib, re, os
from sklearn.feature_extraction.text import TfidfVectorizer
from rank_bm25 import BM25Okapi
import duckdb, faiss
from tokenizers import Tokenizer
import onnxruntime as ort
ort.disable_telemetry_events()
faiss.omp_set_num_threads(1)
ROOT=Path('raw/encoder')
ROOT.mkdir(parents=True,exist_ok=True)
MODEL='sentence-transformers/all-MiniLM-L6-v2'
CHECK={'model.onnx':'6fd5d72fe4589f189f8ebc006442dbb529bb7ce38f8082112682524616046452','tokenizer.json':'be50c3628f2bf5bb5e3a7f17b1f74611b2561a3a27eeab05e5aa30f411572037'}
E5={'model_quantized.onnx': 'f80102d3f2a1229f387d3c81909990d8945513e347b0eab049f7de3c6f98c193', 'tokenizer.json': '0b44a9d7b51c3c62626640cda0e2c2f70fdacdc25bbbd68038369d14ebdf4c39'}
def setup(ROOT=ROOT,MODEL=MODEL,CHECK=CHECK,weight='model.onnx'):
 ROOT.mkdir(exist_ok=True,parents=True)
 for n,digest in CHECK.items():
  path=ROOT/n
  if not path.exists():
   url='https://huggingface.co/'+MODEL+'/resolve/main/'+('onnx/' if n.endswith('onnx') else '')+n
   subprocess.run(['curl','-fsSL',url,'-o',str(path)],check=True)
  if hashlib.sha256(path.read_bytes()).hexdigest()!=digest: raise ValueError('Model asset version mismatch: '+n)
 tok=Tokenizer.from_file(str(ROOT/'tokenizer.json'));tok.enable_padding();tok.enable_truncation(max_length=64)
 cfg=ort.SessionOptions();cfg.intra_op_num_threads=2;cfg.inter_op_num_threads=1
 session=ort.InferenceSession(str(ROOT/weight),sess_options=cfg,providers=['CPUExecutionProvider'])
 def encode(labels):
  rows=[]
  for i in range(0,len(labels),64):
   enc=tok.encode_batch(labels[i:i+64]);ids=np.array([e.ids for e in enc],dtype=np.int64);mask=np.array([e.attention_mask for e in enc],dtype=np.int64)
   last=session.run(None,dict(input_ids=ids,attention_mask=mask,token_type_ids=np.zeros_like(ids)))[0]
   vectors=((last*mask[:,:,None]).sum(1)/mask.sum(1)[:,None]).astype('float32')
   faiss.normalize_L2(vectors);rows.append(vectors)
  return np.vstack(rows)
 return encode
def run():
 enc=setup()
 concepts=duckdb.sql("""select skill_uri,min(skill) label,count(distinct vacancy_id) n from 'raw/skills.csv' where skill_uri is not null and skill is not null group by 1 order by 1""").fetchall()
 labels=[x[1] for x in concepts];print(len(labels),flush=True)
 vectors=enc(labels)
 ix=faiss.IndexFlatIP(vectors.shape[1]);ix.add(vectors)
 scores,ind=ix.search(vectors,6)
 np.save(ROOT/'concepts.npy',vectors)
 rows=[]
 for i,(uri,label,n) in enumerate(concepts):
  near=[(int(j),round(float(s),4)) for j,s in zip(ind[i],scores[i]) if i!=j][:5]
  rows.append([uri.split('/')[-1],label,n if n>=10 else None,near])
 Path('public/atlas.json').write_text(json.dumps(rows,ensure_ascii=False,separators=(',',':')))
 print('graph built',flush=True)
 truth=[];queries=[];source=json.load(open('manifest.json'))['files']
 for j,(uri,label,n) in enumerate(concepts):
  file='esco/'+uri.split('/')[-1]+'.json'
  if file not in source: continue
  f=Path('raw')/file
  if not f.exists():continue
  x=json.load(open(f))
  assert x['uri']==uri
  alt=next((s for s in sorted(x.get('alternativeLabel',{}).get('en',[])) if s.casefold()!=label.casefold() and len(s)>2),None)
  if alt:queries.append(alt);truth.append(j)
 if Path('aliases.json').exists():
  pairs=json.load(open('aliases.json'));queries=[a[1] for a in pairs];truth=[labels.index(a[0]) for a in pairs]
 else:Path('aliases.json').write_text(json.dumps([[labels[i],t] for i,t in zip(truth,queries)],ensure_ascii=False))
 assert len(queries)>70
 qv=enc(queries);dense=qv@vectors.T
 vec=TfidfVectorizer(analyzer='char_wb',ngram_range=(3,5))
 x=vec.fit_transform(labels);tf=(vec.transform(queries)@x.T).toarray()
 tok=lambda s:re.findall(r'\w+',s.lower())
 bm=BM25Okapi(list(map(tok,labels)))
 b=np.array([bm.get_scores(tok(s)) for s in queries])
 e5=setup(Path('raw/e5'),'Xenova/multilingual-e5-small',E5,'model_quantized.onnx')
 ev=e5(['passage: '+x for x in labels]);eq=e5(['query: '+x for x in queries])
 esim=eq@ev.T
 metrics={}
 for method,a in [('TF-IDF',tf),('BM25',b),('MiniLM',dense),('E5 small',esim),('Hybrid',.5*dense+.5*tf)]:
  ranks=np.array([1+int(np.sum(row>row[j]))+int(np.sum(row[:j]==row[j])) if row[j]>0 else 99999 for j,row in zip(truth,a)])
  hit=ranks<=5;ndcg=hit/np.log2(ranks+1)
  ci=np.quantile(np.random.default_rng(9).choice(ndcg,(2000,len(ndcg))).mean(1),[.025,.975])
  metrics[method]=dict(zip(['P@5','R@5','MRR@5','NDCG@5','CI low','CI high'],np.round([hit.mean()/5,hit.mean(),(hit/ranks).mean(),ndcg.mean(),*ci],4)))
 print(len(truth),metrics)
 Path('public/semantic.json').write_text(json.dumps(dict(model=MODEL,checksums=CHECK,e5=E5,queries=len(truth),metrics=metrics,concepts=len(rows),dimensions=ix.d),indent=2))
if __name__=='__main__':run()
