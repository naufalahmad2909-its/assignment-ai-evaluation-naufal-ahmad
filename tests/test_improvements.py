import os,sys,unittest
from pathlib import Path
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'system'))
os.environ['RAG_MODE']='replay'
from fastapi.testclient import TestClient
from app.main import app
from app import rag

class ApiRegression(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.context=TestClient(app);cls.client=cls.context.__enter__()
    @classmethod
    def tearDownClass(cls):cls.context.__exit__(None,None,None)
    def ask(self,q):return self.client.post('/ask',json={'query':q})
    def test_ticket_without_id_requests_clarification_without_llm(self):
        with patch('app.router.answer_from_knowledge_base',side_effect=AssertionError('RAG must not be called')):
            r=self.ask('tiket saya gimana ya?')
        self.assertEqual(r.json()['intent'],'ticket_status')
        self.assertEqual(r.json()['status'],'clarification_needed')
        self.assertIn('TICKET-',r.json()['data'])
    def test_ticket_procedure_keeps_faq_route(self):
        import asyncio
        from app.router import detect_intent
        self.assertEqual(asyncio.run(detect_intent('Bagaimana cara mengajukan tiket permintaan laptop?')),'faq')
    def test_existing_ticket_is_exact(self):
        r=self.ask('apa status TICKET-0005?')
        self.assertIn('Diproses',r.json()['data'])
    def test_missing_ticket_and_multiple_ids(self):
        self.assertEqual(self.ask('apa status TICKET-9999?').json()['status'],'not_found')
        self.assertEqual(self.ask('Cek TICKET-0001 dan TICKET-0002').json()['status'],'clarification_needed')
    def test_validation_boundaries(self):
        for body in [{},{'query':''},{'query':' '*10},{'query':123},{'query':'a'*2001}]:
            with self.subTest(body_type=type(body.get('query')).__name__):
                self.assertEqual(self.client.post('/ask',json=body).status_code,422)
    def test_known_faq_replay(self):
        r=self.ask('berapa jatah cuti tahunan saya?')
        self.assertEqual(r.status_code,200);self.assertIn('12',r.json()['data'])
    def test_multitopic_coverage(self):
        q='Tolong jelaskan sedetail-detailnya seluruh kebijakan cuti, reset password, permintaan perangkat, dan proses onboarding sekaligus dalam satu jawaban.'
        results=rag.semantic_search(q)
        self.assertEqual({r['selection_topic'] for r in results},{'cuti','password','permintaan perangkat','onboarding'})
        self.assertEqual(len(results),4)
        self.assertNotIn(18,[r['faq_id'] for r in results])

class CacheRegression(unittest.TestCase):
    def setUp(self):
        rag.clear_answer_cache()
        self.environment=patch.dict(os.environ,{'ANSWER_CACHE_TTL_SECONDS':'30','ANSWER_CACHE_MAX_ENTRIES':'2'})
        self.environment.start()
        self.result={'answer':'FAQ answer','source_faq_ids':[1]}
    def tearDown(self):self.environment.stop();rag.clear_answer_cache()
    def test_live_exact_repeat_reuses_response(self):
        with patch.object(rag,'_generate',return_value=self.result) as generate:
            self.assertEqual(rag._cached_generate('  CUTI   tahunan ','live'),rag._cached_generate('cuti tahunan','live'))
            self.assertEqual(generate.call_count,1)
            self.assertEqual(rag.CACHE_STATS['hits'],1)
    def test_ttl_expiry_calls_provider_again(self):
        with patch.object(rag,'_generate',return_value=self.result) as generate,patch.object(rag.time,'monotonic',return_value=0) as clock:
            rag._cached_generate('cuti','live')
            clock.return_value=29;rag._cached_generate('cuti','live')
            clock.return_value=31;rag._cached_generate('cuti','live')
            self.assertEqual(generate.call_count,2)
    def test_capacity_evicts_old_entry(self):
        with patch.object(rag,'_generate',return_value=self.result) as generate:
            for q in ['cuti','VPN','laptop','cuti']:rag._cached_generate(q,'live')
            self.assertEqual(generate.call_count,4)
    def test_model_change_invalidates_cache(self):
        with patch.object(rag,'_generate',return_value=self.result) as generate:
            rag._cached_generate('cuti','live')
            with patch.object(rag,'LLM_MODEL','model-for-test-only'):rag._cached_generate('cuti','live')
            self.assertEqual(generate.call_count,2)
    def test_failure_is_not_cached(self):
        with patch.object(rag,'_generate',side_effect=[RuntimeError('failure'),self.result]) as generate:
            with self.assertRaises(RuntimeError):rag._cached_generate('cuti','live')
            rag._cached_generate('cuti','live');self.assertEqual(generate.call_count,2)
    def test_disable_cache_with_zero_ttl(self):
        with patch.dict(os.environ,{'ANSWER_CACHE_TTL_SECONDS':'0'}),patch.object(rag,'_generate',return_value=self.result) as generate:
            rag._cached_generate('cuti','live');rag._cached_generate('cuti','live')
            self.assertEqual(generate.call_count,2)
    def test_replay_does_not_consume_live_cache(self):
        with patch.object(rag,'_generate',return_value=self.result) as generate:
            rag._cached_generate('cuti','live');rag._cached_generate('cuti','replay')
            self.assertEqual(generate.call_count,2)

if __name__=='__main__':unittest.main(verbosity=2)
