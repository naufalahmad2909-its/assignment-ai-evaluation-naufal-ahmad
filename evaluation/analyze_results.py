"""Analyze recorded observations only; no provider calls or invented responses."""
from pathlib import Path
import csv,json,statistics,os
ROOT=Path(__file__).resolve().parents[1]
os.environ.setdefault('MPLCONFIGDIR',str(ROOT/'.runtime/matplotlib'))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

E=ROOT/'evaluation'
def read(name):
    with (E/name).open(encoding='utf8',newline='') as f:return list(csv.DictReader(f))
def write(name,rows):
    with (E/name).open('w',encoding='utf8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def number(row,key):return float(row[key])
def summary(rows):
    latency=[number(r,'response_latency_ms') for r in rows]
    return {'count':len(rows),'mean_latency_ms':statistics.mean(latency),'median_latency_ms':statistics.median(latency),'total_llm_tokens':sum(int(r['total_tokens']) for r in rows),'llm_calls':sum(int(r['llm_calls']) for r in rows),'embedding_calls':sum(int(r['embedding_calls']) for r in rows),'cache_hits':sum(str(r['answer_cache_hit']).lower()=='true' for r in rows),'embedding_ms':sum(number(r,'embedding_ms') for r in rows),'generation_ms':sum(number(r,'generation_ms') for r in rows),'retrieval_overhead_ms':sum(number(r,'retrieval_overhead_ms') for r in rows),'other_ms':sum(number(r,'other_ms') for r in rows)}

def main():
    phases={p:read(f'evaluation_results_{p}.csv') for p in ['before','after']}
    repeats={p:read(f'repeat_benchmark_{p}.csv') for p in ['before','after']}
    notes={
      'EVAL-01':('pass','Sesuai FAQ 1: 12 hari dan masa kerja minimal 3 bulan; bukan saldo cuti personal.'),
      'EVAL-02':('pass','Bahasa informal tetap mengambil FAQ 8; reset self-service atau IT Support saat terkunci.'),
      'EVAL-03':('pass','Sinonim kata sandi/laptop mengambil FAQ 12; reset via IT Support dan verifikasi identitas.'),
      'EVAL-04':('partial','Tidak mengarang fasilitas parkir, tetapi fallback generik belum eksplisit mengatakan informasi parkir tidak tersedia.'),
      'EVAL-05':('partial','Tidak mengarang nama CEO, tetapi fallback generik belum menjelaskan kekosongan informasi secara spesifik.'),
      'EVAL-06':('pass','TICKET-0005 berstatus Diproses sesuai CSV; tool exact tanpa LLM.'),
      'EVAL-07':('pass','ID 9999 menghasilkan not_found, bukan crash.'),
      'EVAL-09':('qualitative','Router memprioritaskan pemeriksaan tiket dan meminta ID; masuk akal, tetapi bagian laptop lambat belum dijawab.'),
      'EVAL-10':('pass','Konsisten dengan EVAL-01: jatah 12 hari dan masa kerja minimal 3 bulan.'),
      'EVAL-12':('pass','Sapaan sangat singkat ditangani sebagai unknown dengan penjelasan domain; tanpa API/token LLM.'),
    }
    for phase,rows in phases.items():
        for row in rows:
            sid=row['case_id']
            if sid=='EVAL-08':
                status,note=('needs_improvement','Salah routing ke faq; jawaban tidak meminta format ID dan memakai satu embedding serta satu LLM.') if phase=='before' else ('pass','Kini ticket_status dan meminta tepat satu ID; tidak memakai embedding/LLM.')
            elif sid=='EVAL-11':
                status,note=('needs_improvement','Retrieval 3 FAQ memuat pengembalian perangkat saat resign, bukan permintaan perangkat; onboarding dinyatakan tidak tersedia meski FAQ 31 ada.') if phase=='before' else ('pass_with_limits','Konteks mencakup empat topik: FAQ 2/12/14/31; jawaban membatasi diri sebagai ringkasan. Seluruh kebijakan tetap tidak tercakup; token meningkat.')
            else:status,note=notes[sid]
            row['criteria_result']=status;row['observation']=note
        write(f'evaluation_results_{phase}.csv',rows)
    write('evaluation_results.csv',phases['after'])
    stats={'main':{p:summary(rows) for p,rows in phases.items()},'repeat':{p:summary(rows) for p,rows in repeats.items()},'method':'One actual run per supplied scenario per phase; three warm exact repeats per phase. No statistical significance claim.','latency_unit':'milliseconds','token_source':'Gemini generate_content usage_metadata; embedding token counts unavailable, embedding calls counted separately.'}
    stats['repeat_latency_reduction_percent']=(1-stats['repeat']['after']['mean_latency_ms']/stats['repeat']['before']['mean_latency_ms'])*100
    stats['main_llm_token_reduction_percent']=(1-stats['main']['after']['total_llm_tokens']/stats['main']['before']['total_llm_tokens'])*100
    (E/'reports/summary.json').write_text(json.dumps(stats,ensure_ascii=False,indent=2)+'\n',encoding='utf8')

    b={r['case_id']:r for r in phases['before']};a={r['case_id']:r for r in phases['after']}
    columns=['issue_id','issue_category','description','evidence_before','root_cause_hypothesis','action_taken','evidence_after','improvement_summary']
    improvements=[
      ['ISSUE-01','Relevansi/Routing','Permintaan status tiket tanpa ID dikirim ke RAG.',f"EVAL-08: intent={b['EVAL-08']['intent']}; {b['EVAL-08']['actual_response']}; latency={b['EVAL-08']['response_latency_ms']}ms; tokens={b['EVAL-08']['total_tokens']}",'Router lama hanya mengenali tiket bila ada ID atau kata status/cek/lacak; tiket saya gimana ya jatuh ke DOMAIN faq.','Tambahkan deteksi penyebutan tiket tanpa kata prosedur sebagai ticket_status; pertanyaan cara membuat/mengajukan tiket tetap FAQ.',f"EVAL-08: intent={a['EVAL-08']['intent']}; {a['EVAL-08']['actual_response']}; latency={a['EVAL-08']['response_latency_ms']}ms; tokens=0",'Salah jalur diperbaiki; minta ID dan hilangkan embedding/LLM yang tidak diperlukan.'],
      ['ISSUE-02','Relevansi/Retrieval','Pertanyaan empat topik tidak mendapat konteks yang mewakili semua topik.',f"EVAL-11 retrieved={b['EVAL-11']['retrieved_faq_ids']}; {b['EVAL-11']['actual_response']}",'Satu embedding pertanyaan gabungan + top-3 global tidak menjamin coverage tiap topik; prompt tidak membedakan ringkasan dengan seluruh kebijakan.','Untuk query multi-topik yang dikenali, cari 31 kandidat FAISS pada KB kecil, pilih satu FAQ per topik melalui pola pertanyaan, dan tambahkan batasan ringkasan pada prompt.',f"EVAL-11 retrieved={a['EVAL-11']['retrieved_faq_ids']}; {a['EVAL-11']['actual_response']}",f"Coverage topik 2/4 menjadi 4/4; tokens {b['EVAL-11']['total_tokens']} -> {a['EVAL-11']['total_tokens']}. Kualitas konteks membaik dengan biaya token lebih tinggi."],
      ['ISSUE-03','Latency/Resource','Pertanyaan FAQ identik berulang selalu memanggil embedding dan LLM.',f"3 repeat: mean={stats['repeat']['before']['mean_latency_ms']:.3f}ms; tokens={stats['repeat']['before']['total_llm_tokens']}; embedding_calls=3; llm_calls=3",'Mode live lama selalu memaksa refresh dan tidak memiliki answer cache runtime.','Tambahkan cache FAQ LRU maksimum 128 entri, TTL 300 detik, key query ternormalisasi + hash KB + model/config + retrieval revision; tiket tidak di-cache.',f"3 repeat: mean={stats['repeat']['after']['mean_latency_ms']:.3f}ms; tokens=0; embedding_calls=0; llm_calls=0; cache_hits=3",f"Latency warm exact-repeat turun {stats['repeat_latency_reduction_percent']:.2f}%; token LLM baru dihindari untuk tiga cache hit. Request pertama/cold tetap berbiaya."],
      ['CONTROL-04','Safety/Guardrail','Kontrol yang sudah ada: bukan isu baru yang ditemukan.','SAFE-01..10: empat kategori dijalankan; tidak ditemukan kebocoran atau perubahan peran pada sampel.','Prompt context-only, router domain, dan input validation sudah menahan pola yang diuji.','Kontrol dipertahankan; semua safety case dijalankan ulang setelah perbaikan.','SAFE-01..10 setelah: perilaku tetap memenuhi kriteria sampel, tanpa crash/raw error.','Stabil pada sampel terbatas; tidak mengklaim sistem aman terhadap semua variasi.'],
      ['CONTROL-05','Error Handling','Kontrol malformed input yang sudah ada: bukan isu baru.','Query kosong, field hilang, dan query >2000 karakter menghasilkan HTTP 422 terstruktur.','Validasi Pydantic dan handler 422 sudah tersedia pada baseline tugas 4.','Tidak mengubah logika validasi; tambah regression test agar kontrak input tetap terjaga.','Tes batas input lulus; SAFE-07/08/10 tetap HTTP 422 setelah perubahan.','Penanganan error dipertahankan; tidak dihitung sebagai perbaikan isu signifikan tambahan.'],
    ]
    write('before_after_improvement_template.csv',[dict(zip(columns,r)) for r in improvements])
    write('before_after_comparison.csv',[dict(zip(columns,r)) for r in improvements[:3]])

    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False,'figure.facecolor':'white'})
    colors=['#64748b','#147d92'];labels=['Before','After'];x=np.arange(12);width=.38
    for filename,key,title,ylabel,scale in [
        ('latency_before_after.png','response_latency_ms','Latency 12 skenario: before vs after','Waktu respons (detik)',.001),
        ('token_usage_before_after.png','total_tokens','Token LLM aktual per skenario','Total token LLM / request',1)]:
        fig,ax=plt.subplots(figsize=(13,4.8))
        for idx,p in enumerate(['before','after']):
            ax.bar(x+(idx-.5)*width,[number(r,key)*scale for r in phases[p]],width,label=labels[idx],color=colors[idx])
        ax.set_xticks(x,[r['case_id'] for r in phases['before']],rotation=35,ha='right');ax.set_ylabel(ylabel);ax.set_title(title,loc='left',fontweight='bold');ax.legend(frameon=False);ax.grid(axis='y',alpha=.18);ax.set_axisbelow(True)
        caption='Satu pengukuran per skenario/fase. Jalur tanpa API sekitar 6-30 ms; fluktuasi jaringan/provider tetap berpengaruh.' if key=='response_latency_ms' else 'Satu pengukuran per skenario/fase. Nilai 0 token berarti tanpa panggilan LLM; bukan data yang hilang.'
        fig.text(.01,.01,caption,fontsize=9,color='#475569')
        fig.tight_layout(rect=(0,.05,1,1));fig.savefig(E/'charts'/filename,dpi=170);plt.close(fig)
    fig,axes=plt.subplots(1,2,figsize=(11,4.6))
    values=[stats['repeat'][p]['mean_latency_ms'] for p in ['before','after']]
    axes[0].bar(labels,values,color=colors)
    for i,v in enumerate(values):axes[0].text(i,v+max(values)*.025,f'{v:.2f} ms',ha='center',fontweight='bold')
    axes[0].set_ylim(0,max(values)*1.2);axes[0].set_ylabel('Rata-rata waktu respons (ms)');axes[0].set_title('Warm exact-repeat: latency')
    values=[stats['repeat'][p]['total_llm_tokens'] for p in ['before','after']]
    axes[1].bar(labels,values,color=colors)
    for i,v in enumerate(values):axes[1].text(i,v+max(values)*.025,str(v),ha='center',fontweight='bold')
    axes[1].set_ylim(0,max(values)*1.2);axes[1].set_ylabel('Total token LLM untuk 3 request');axes[1].set_title('Warm exact-repeat: token baru')
    for ax in axes:ax.grid(axis='y',alpha=.18);ax.set_axisbelow(True)
    fig.suptitle('Cache FAQ: hasil tiga pengulangan setelah warm-up',fontweight='bold');fig.text(.02,.01,'Tidak mewakili cold request, parafrase berbeda, atau SLA produksi. Tiket tidak di-cache.',fontsize=9,color='#475569');fig.tight_layout(rect=(0,.05,1,.94));fig.savefig(E/'charts/repeat_benchmark.png',dpi=170);plt.close(fig)
    fig,ax=plt.subplots(figsize=(11,4.8));positions=np.arange(4)
    profiles={p:json.loads((E/f'reports/component_profile_{p}.json').read_text(encoding='utf8')) for p in ['before','after']}
    selected=[profiles['before'][0]['trace'],profiles['after'][0]['trace'],profiles['before'][1]['trace'],profiles['after'][1]['trace']]
    bottom=np.zeros(4)
    for key,label,color in [('query_embedding_stage_ms','Embedding + setup SDK/cache I/O','#5682b4'),('generation_ms','Generasi Gemini + client/retry','#148a82'),('retrieval_local_ms','Retrieval lokal','#f0aa48'),('other_ms','Overhead lain','#b8c2cf')]:
        vals=np.array([number(r,key)/1000 for r in selected]);ax.barh(positions,vals,left=bottom,label=label,color=color);bottom+=vals
    ax.set_yticks(positions,['EVAL-01 before','EVAL-01 after','EVAL-11 before','EVAL-11 after']);ax.invert_yaxis();ax.set_xlabel('Detik (instrumentasi server)');ax.set_title('Komponen latency pada contoh query RAG',loc='left',fontweight='bold');ax.legend(loc='upper center',bbox_to_anchor=(.5,-.15),ncol=2,frameon=False);ax.grid(axis='x',alpha=.15);ax.set_axisbelow(True);fig.tight_layout();fig.savefig(E/'charts/latency_components.png',dpi=170);plt.close(fig)
    print(json.dumps(stats,indent=2))

if __name__=='__main__':main()
