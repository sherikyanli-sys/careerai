import unittest,tempfile,os
from unittest.mock import patch
import app
from fastapi.testclient import TestClient
class Tests(unittest.TestCase):
 def test_flow(self):
  with tempfile.TemporaryDirectory() as d, patch.object(app,'DB',os.path.join(d,'test.db')), patch.object(app,'llm',side_effect=lambda task,data,final=False: {'summary':'Итог','recommendations':['Практика']} if final else {'question':'Вопрос?','score':80,'feedback':'Хорошо'}):
   c=TestClient(app.app); self.assertEqual(c.get('/api/health').status_code,200)
   x=c.post('/api/interviews',json={'profession':'Python','level':'Junior','kind':'HR'}).json(); i=x['id']
   for step in range(5):
    r=c.post(f'/api/interviews/{i}/answer',json={'answer':'Ответ','step':step}); self.assertEqual(r.status_code,200)
   self.assertEqual(r.json()['report']['score'],80); self.assertEqual(c.get(f'/api/interviews/{i}').json()['finished'],1)
   self.assertEqual(c.post(f'/api/interviews/{i}/answer',json={'answer':'Повтор','step':4}).status_code,409)
 def test_validation(self):
  c=TestClient(app.app); self.assertEqual(c.post('/api/interviews',json={'profession':'','level':'bad','kind':'HR'}).status_code,422)
if __name__=='__main__': unittest.main()
