import importlib,os,tempfile,unittest
from unittest.mock import patch
from fastapi.testclient import TestClient
from pathlib import Path

class API(unittest.TestCase):
 def test_persistence_quota_and_cancellation(self):
  with tempfile.TemporaryDirectory() as d:
   from studio.backend import app as mod
   orig=mod.DATA
   try:
    mod.DATA=Path(d)
    t=TestClient(mod.app)
    r=t.post('/api/jobs',json={'prompt':'fixture only','provider':'Codex'},headers={'origin':'https://untrusted.invalid'})
    self.assertEqual(r.status_code,403)
    with patch.dict(os.environ,{'GEOTREE_STUDIO_CODEX_LIMIT':'2'}):
     for _ in range(2):
      j=t.post('/api/jobs',json={'prompt':'fixture only','provider':'Codex'}).json()
      self.assertEqual(j['status'],'queued')
      c=t.post('/api/jobs/'+j['id']+'/cancel',json={});self.assertEqual(c.json()['status'],'cancelled')
      self.assertEqual(t.get('/api/jobs/'+j['id']).json()['events'][-1]['event'],'cancellation_requested')
      self.assertEqual(t.post('/bridge/claim',json={}).json(),{})
     self.assertEqual(t.post('/api/jobs',json={'prompt':'third','provider':'Codex'}).status_code,409)
   finally:mod.DATA=orig
 def test_create30_is_offline_and_preserves_unscored_results(self):
  import math
  from studio.backend.app import app
  with TestClient(app) as t:
   page=t.get('/')
   self.assertIn('id="catalog"', page.text)
   self.assertIn('id="library"', page.text)
   data=t.get('/api/create30').json()
   self.assertEqual((data['state'],data['final_n']),('COMPLETE',30))
   self.assertEqual(len({row['task'] for row in data['rows']}),30)
   self.assertTrue(math.isclose(data['create30'],100*sum(row['reward_for_aggregate'] for row in data['rows'])/30))
   self.assertEqual(sum(row['raw_reward'] is None for row in data['rows']),0)
   self.assertTrue(all('verifier_result_ref' not in row and 'trace' not in row for row in data['rows']))
   self.assertEqual(t.get('/api/benchmark/export/geotree_create30_scores.csv').status_code,200)
   self.assertEqual(t.get('/api/benchmark/export/benchmark-artifact-previews.png').status_code,200)
   self.assertEqual(t.get('/api/benchmark/export/answer.FCStd').status_code,404)
   self.assertEqual(t.get('/api/create30/l-90d0414cc9052d20-l1/trace.jsonl').status_code,404)

if __name__=='__main__':unittest.main(verbosity=2)
