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
if __name__=='__main__':u.main()
