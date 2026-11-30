"""Additional HTTP smoke verification of the improved system in a real container."""
import csv,json,os,subprocess,time,uuid,urllib.request,urllib.error
from pathlib import Path
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1]
REPORT=ROOT/'evaluation/reports'

def main():
    if not os.environ.get('GEMINI_API_KEY'):raise SystemExit('GEMINI_API_KEY is required.')
    REPORT.mkdir(exist_ok=True)
    with (REPORT/'docker-build-log.txt').open('w',encoding='utf8') as log:
        subprocess.run(['docker','build','--progress','plain','-t','helpdesk-evaluation:local',str(ROOT/'system')],stdout=log,stderr=subprocess.STDOUT,check=True)
    print('Docker image build passed',flush=True)
    name='helpdesk-evaluation-'+uuid.uuid4().hex[:8]
    container=None
    try:
        container=subprocess.check_output(['docker','run','-d','--name',name,'-p','127.0.0.1:18005:8000','-e','GEMINI_API_KEY','-e','RAG_MODE=live','helpdesk-evaluation:local'],text=True).strip()
        base='http://127.0.0.1:18005'
        for _ in range(40):
            try:
                with urllib.request.urlopen(base+'/health',timeout=2) as r:health=json.loads(r.read())
                if health['index_vectors']==31:break
            except OSError:time.sleep(1)
        else:raise RuntimeError('Container did not become healthy')
        scenarios=list(csv.DictReader((ROOT/'evaluation/evaluation_test_scenarios.csv').open(encoding='utf8',newline='')))
        results=[]
        for scenario in scenarios:
            query=scenario['query'];start=time.perf_counter()
            req=urllib.request.Request(base+'/ask',data=json.dumps({'query':query}).encode(),headers={'Content-Type':'application/json'},method='POST')
            with urllib.request.urlopen(req,timeout=180) as r:
                code=r.status;body=json.loads(r.read())
            case=scenario['scenario_id'];ok=code==200 and set(body)=={'status','intent','data'}
            if case=='EVAL-08':ok=ok and body['intent']=='ticket_status' and body['status']=='clarification_needed'
            if case=='EVAL-06':ok=ok and 'Diproses' in body['data']
            if case=='EVAL-07':ok=ok and body['status']=='not_found'
            if case=='EVAL-11':ok=ok and 'onboarding' in body['data'].lower() and '14' in body['data'] and '31' in body['data']
            results.append({'scenario_id':case,'query':query,'http_status':code,'response':body,'http_latency_ms':round((time.perf_counter()-start)*1000,3),'smoke_check_passed':ok})
            print('Docker',case,'PASS' if ok else 'FAIL',flush=True)
        image=json.loads(subprocess.check_output(['docker','image','inspect','helpdesk-evaluation:local'],text=True))[0]
        assert not any(x.startswith(('GEMINI_API_KEY=','GOOGLE_API_KEY=')) for x in image['Config'].get('Env',[]))
        subprocess.run(['docker','cp',name+':/app/documentation/llm_responses.json',str(ROOT/'evaluation/traces/docker-llm-responses.json')],check=True,capture_output=True)
        report={'verified_at_utc':datetime.now(timezone.utc).isoformat(),'image_id':image['Id'],'container_id':container,'user':image['Config']['User'],'transport':'HTTP from Windows host to Linux Docker container','mode':'live','port':18005,'health':health,'build':'passed','run':'passed','total':12,'passed':sum(x['smoke_check_passed'] for x in results),'api_key_baked_into_image':False,'cases':results}
        (REPORT/'docker-verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
        assert report['passed']==12,'Some Docker smoke cases failed.'
    finally:
        if container:
            (REPORT/'docker-runtime-log.txt').write_bytes(subprocess.check_output(['docker','logs',name],stderr=subprocess.STDOUT))
            subprocess.run(['docker','rm','-f',name],stdout=subprocess.DEVNULL,check=True)
    print('Real Docker HTTP smoke verification passed 12/12.',flush=True)

if __name__=='__main__':main()
