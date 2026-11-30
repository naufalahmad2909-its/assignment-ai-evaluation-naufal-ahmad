"""Additional two-query profile separating SDK setup from local retrieval."""
from pathlib import Path
import argparse,os,sys,csv,json,time
ROOT=Path(__file__).resolve().parents[1]

def main(phase):
    target=ROOT/'evaluation/baseline_snapshot' if phase=='before' else ROOT/'system'
    sys.path.insert(0,str(target));sys.path.insert(1,str(ROOT/'evaluation'))
    os.environ['RAG_MODE']='live';os.environ['ANSWER_CACHE_TTL_SECONDS']='0'
    from dotenv import load_dotenv
    load_dotenv(ROOT/'system/.env')
    from app.main import app
    from app import rag,router
    from telemetry import install
    from fastapi.testclient import TestClient
    traces=install(app,rag,router);results=[]
    scenarios=list(csv.DictReader((ROOT/'evaluation/evaluation_test_scenarios.csv').open(encoding='utf8',newline='')))
    with TestClient(app) as client:
        for pos in [0,10]:
            case=scenarios[pos];start=time.perf_counter()
            response=client.post('/ask',json={'query':case['query']})
            trace=traces.pop(response.headers['X-Evaluation-Trace-Id'])
            results.append({'phase':phase,'case_id':case['scenario_id'],'mode':'live_cache_disabled','query':case['query'],'http_status':response.status_code,'response':response.json(),'host_latency_ms':(time.perf_counter()-start)*1000,'trace':trace})
            assert response.status_code==200 and trace['llm_calls']==1
            print(phase,case['scenario_id'],'query stage',round(trace['query_embedding_stage_ms'],2),'local retrieval',round(trace['retrieval_local_ms'],2),'generation',round(trace['generation_ms'],2),flush=True)
    (ROOT/f'evaluation/reports/component_profile_{phase}.json').write_text(json.dumps(results,ensure_ascii=False,indent=2)+'\n',encoding='utf8')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--phase',choices=['before','after'],required=True);main(p.parse_args().phase)
