import importlib.util
import unittest
from unittest.mock import patch
from pathlib import Path
from flask import Flask

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('feedback_under_test',ROOT/'eda/fresh_feedback.py')
feedback=importlib.util.module_from_spec(spec);spec.loader.exec_module(feedback)
UUID='84bf707d-1316-4d7f-999f-e52848242cc5'

class FreshFeedbackContract(unittest.TestCase):
    def setUp(self):
        app=Flask(__name__,template_folder=str(ROOT/'eda/templates'))
        app.secret_key='test-only'
        self.actor={'id':7,'name':'Tester','admin':False}
        feedback.register_flask(app,'ema',lambda:self.actor)
        self.client=app.test_client()
        with self.client.session_transaction() as s:s['fresh_feedback_csrf']='test-token'
    def test_submit_uses_server_identity_and_confirmation(self):
        body={'source_id':UUID,'category':'bug','message':'Testovací chyba','user_id':'999'}
        def central(app_code,method,data=None,params=None):
            self.assertEqual(method,'POST')
            self.assertEqual(data['user_id'],'7')
            return {'ok':True,'record':dict(data,app_code='ema')}
        with patch.object(feedback,'call',side_effect=central) as call:
            self.assertEqual(self.client.post('/feedback/submit',json=body).status_code,403)
            r=self.client.post('/feedback/submit',json=body,headers={'X-CSRF-Token':'test-token'})
            self.assertEqual(r.status_code,200);self.assertEqual(call.call_count,1)
        with patch.object(feedback,'call',side_effect=feedback.Unavailable):
            self.assertEqual(self.client.post('/feedback/submit',json=body,headers={'X-CSRF-Token':'test-token'}).status_code,503)
    def test_list_scoped_read_only_and_escaped(self):
        def central(app_code,method,data=None,params=None):
            self.assertEqual(method,'GET');self.assertEqual(params['user_id'],'7')
            return {'records':[dict(id=1,app_code='ema',user_id='7',display_name='Tester',category='bug',message='<script>alert(1)</script>',created_at='2026-12-10',status='new')],'has_more':False,'next_after_id':1}
        with patch.object(feedback,'call',side_effect=central):
            r=self.client.get('/feedback')
            self.assertEqual(r.status_code,200);self.assertIn(b'&lt;script&gt;',r.data)
            self.assertNotIn(b'Znovu otev',r.data)
            self.assertEqual(self.client.post('/feedback/1/status').status_code,404)
        with patch.object(feedback,'call',return_value={'records':[dict(app_code='eda',user_id='7')],'has_more':False,'next_after_id':1}):
            self.assertEqual(self.client.get('/feedback').status_code,503)
        self.actor=None
        self.assertEqual(self.client.get('/feedback').status_code,401)
    def test_admin_app_scope(self):
        with patch.object(feedback,'call',return_value={'records':[],'has_more':False,'next_after_id':0}) as call:
            feedback.list_page('ema',dict(id=7,admin=True),0)
            self.assertNotIn('user_id',call.call_args.kwargs['params'])
if __name__=='__main__':unittest.main()
