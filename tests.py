import unittest as u,json,re
from pathlib import Path
from statistics import mean
def read(k):return json.loads(Path('public',k+'.json').read_text())
d=read('data')
class Release(u.TestCase):
 def test_cohorts(self):
  for c in d['lab']['cohorts']:self.assertEqual(c,sorted(c,reverse=True))
 def test_calendar(self):
  m=d['market'];self.assertEqual(len(m),246)
  self.assertEqual(len(set(r[0] for r in m)),246)
  for t,f,s,j,p in m:self.assertAlmostEqual(100*s/j,p,places=3)
 def test_sectors(self):
  for t,f,s,j,p in d['market'][-155:]:
   rows=[r for r in read('sectors') if r[0]==t]
   self.assertEqual((sum(x[2] for x in rows),sum(x[3] for x in rows)),(f,s))
 def test_pay(self):
  self.assertEqual(len(d['salary']),210)
  for row in d['salary']:self.assertGreater(min(row[2:]),0)
 def test_geo(self):
  self.assertEqual(len(d['eu']),5)
  for a in d['eu'].values():self.assertTrue(all(0<=v<=100 for _,v in a))
 def test_skill_privacy(self):
  self.assertFalse(any('vacancy_id' in p.read_text() for p in Path('public').glob('*.json')))
  self.assertTrue(all(10<=r[4]<=r[2] and r[2]>=50 for r in read('jobs')))
  self.assertTrue(all(r[2]>=300 and r[3]>=1.4 for r in read('pairs')))
 def test_clustering(self):
  c=d['clusters']
  for x in c['models']:self.assertEqual(len(c['names']),len(x['labels']))
 def test_models(self):
  self.assertEqual(len(d['models']),6)
  for m in d['models'].values():
   self.assertEqual(m['selected'],min(m['scores'],key=lambda x:x['validation'])['model'])
   self.assertEqual(len(m['predictions']),6)
   for a,p in zip(m['scores'],m['predictions']):
    self.assertEqual(len(p),24);self.assertTrue(a['low']<=a['forecast']<=a['high'])
    self.assertLess(abs(mean(abs(x-y) for x,y in zip(m['actual'],p))-a['MAE']),.006)
 def test_search(self):
  self.assertEqual(len(read('esco')),d['quality']['esco'])
  self.assertGreater(d['queries'],50)
  for a in d['search'].values():self.assertTrue(0<=a['MRR@5']<=a['R@5']<=1)

 def test_neighbours(self):
  atlas=read('atlas')
  self.assertEqual(len(atlas),4112)
  self.assertEqual(len(set(r[0] for r in atlas)),len(atlas))
  for i,(uri,label,n,near) in enumerate(atlas):
   self.assertRegex(uri,'^[0-9a-f-]{36}$')
   self.assertTrue(n is None or n>=10)
   self.assertEqual(len(set(j for j,_ in near)),5)
   self.assertTrue(all(0<=j<len(atlas) and i!=j and -1<=s<=1 for j,s in near))
 def test_semantic(self):
  x=read('semantic');self.assertEqual(x['queries'],len(json.loads(Path('aliases.json').read_text())))
  self.assertEqual(len(x['metrics']),5)
  for m in x['metrics'].values():
   self.assertLessEqual(m['CI low'],m['NDCG@5']);self.assertGreaterEqual(m['CI high'],m['NDCG@5'])
   self.assertLessEqual(abs(m['P@5']*5-m['R@5']),.0004)
 def test_earnings(self):
  x=read('earnings');self.assertEqual(len(x['rows']),16)
  self.assertEqual(x['rows'][-1],['2025',85609,61984,56360,44734,41464])
 def test_timing(self):
  for name,a in read('forward').items():
   self.assertEqual(a['warnings'],0)
   self.assertEqual(len(a['trace']),73)
   self.assertEqual(len(a['scores']),9)
   self.assertLess(a['selectionEnd'],a['calibrationEnd']);self.assertLess(a['calibrationEnd'],a['testEnd'])
   self.assertEqual(a['selected'],min(a['scores'],key=lambda r:r['validation'])['model'])
   self.assertEqual(a['actual'][:-1],[r[0] for r in a['trace'][-24:-1]])
   for j,r in enumerate(a['scores']):
    e=[abs(t[0]-p[j]) for t,p in zip(a['trace'][1:],a['trace'][:-1])]
    self.assertAlmostEqual(mean(e[:24]),r['validation'],places=3)
    self.assertAlmostEqual(mean(e[48:]),r['MAE'],places=3)
    self.assertAlmostEqual(sorted(e[24:48])[19],r['high']-r['forecast'],places=3)
 def test_local_content(self):
  for p in Path('public').iterdir():
   self.assertNotIn(p.suffix,['.env','.db','.pem','.csv'])
   self.assertNotRegex(p.read_text(),r'gh[pousr]_[a-zA-Z0-9]{22,}|BEGIN PRIVATE KEY')
if __name__=='__main__':u.main()
