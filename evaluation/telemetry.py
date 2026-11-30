"""Local tracing adapter: measure real calls without changing routing or prompts."""
from contextvars import ContextVar
from functools import wraps
import json,time,uuid

TRACE=ContextVar('evaluation_trace',default=None)

def install(app,rag,router):
    traces={}
    original_embed=rag.embed_one
    @wraps(original_embed)
    def embed(*args,**kwargs):
        start=time.perf_counter(); result=original_embed(*args,**kwargs)
        trace=TRACE.get()
        if trace is not None:
            trace['embedding_ms']+=(time.perf_counter()-start)*1000
            trace['embedding_calls']+=1
            trace['embedding_api_records'].append(result[1])
        return result
    rag.embed_one=embed

    original_query=rag.get_query_embedding
    @wraps(original_query)
    def query_embedding(*args,**kwargs):
        start=time.perf_counter();result=original_query(*args,**kwargs)
        trace=TRACE.get()
        if trace is not None:trace['query_embedding_stage_ms']+=(time.perf_counter()-start)*1000
        return result
    rag.get_query_embedding=query_embedding

    original_search=rag._search
    @wraps(original_search)
    def search(*args,**kwargs):
        start=time.perf_counter();result=original_search(*args,**kwargs)
        trace=TRACE.get()
        if trace is not None:
            trace['search_total_ms']+=(time.perf_counter()-start)*1000
            trace['retrieved']=result
        return result
    rag._search=search

    original_generate=rag._generate
    @wraps(original_generate)
    def generate(*args,**kwargs):
        result=original_generate(*args,**kwargs)
        trace=TRACE.get()
        if trace is not None:
            records=json.loads((rag.DOC/'llm_responses.json').read_text(encoding='utf8'))
            record=next(r for r in records.values() if r['response_id']==result['response_id'])
            trace['llm_calls']+=1
            trace['generation_ms']+=record['latency_seconds']*1000
            usage=record['usage']
            trace['prompt_tokens']+=usage.get('prompt_token_count',0) or 0
            trace['output_tokens']+=usage.get('candidates_token_count',0) or 0
            trace['thinking_tokens']+=usage.get('thoughts_token_count',0) or 0
            trace['total_tokens']+=usage.get('total_token_count',0) or 0
            trace['llm_api_records'].append(record)
            trace['answer_status']=result['status']
            trace['source_faq_ids']=result['source_faq_ids']
        return result
    rag._generate=generate

    original_answer=router.answer_from_knowledge_base
    @wraps(original_answer)
    async def answer(*args,**kwargs):
        hits=getattr(rag,'CACHE_STATS',{}).get('hits',0)
        result=await original_answer(*args,**kwargs)
        trace=TRACE.get()
        if trace is not None:
            trace['answer_cache_hit']=getattr(rag,'CACHE_STATS',{}).get('hits',0)>hits
        return result
    router.answer_from_knowledge_base=answer

    @app.middleware('http')
    async def observe(request,call_next):
        trace={'trace_id':uuid.uuid4().hex,'embedding_ms':0.,'query_embedding_stage_ms':0.,'search_total_ms':0.,'generation_ms':0.,'embedding_calls':0,'llm_calls':0,'prompt_tokens':0,'output_tokens':0,'thinking_tokens':0,'total_tokens':0,'answer_cache_hit':False,'retrieved':[],'embedding_api_records':[],'llm_api_records':[]}
        token=TRACE.set(trace);start=time.perf_counter()
        try:
            response=await call_next(request)
            trace['server_ms']=(time.perf_counter()-start)*1000
            trace['retrieval_overhead_ms']=max(trace['search_total_ms']-trace['embedding_ms'],0.)
            trace['retrieval_local_ms']=max(trace['search_total_ms']-trace['query_embedding_stage_ms'],0.)
            trace['other_ms']=max(trace['server_ms']-trace['embedding_ms']-trace['retrieval_overhead_ms']-trace['generation_ms'],0.)
            traces[trace['trace_id']]=trace
            response.headers['X-Evaluation-Trace-Id']=trace['trace_id']
            return response
        finally:TRACE.reset(token)
    return traces
