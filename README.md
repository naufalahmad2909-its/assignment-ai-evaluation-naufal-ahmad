# AI System Evaluation, Safety & Optimization

**Naufal Ahmad-C24 — Individual Assignment 5**

Evaluasi IT Helpdesk Assistant milik sendiri dari Assignment 4, dilanjutkan tiga perbaikan berdasarkan bukti: routing tiket tanpa ID, coverage retrieval untuk pertanyaan multi-topik, dan cache jawaban FAQ dengan TTL/LRU. Semua output wajib tersedia di repository ini.

**Status:** 12 skenario dijalankan pada baseline dan versi perbaikan; 10 safety case pada empat kategori diuji pada kedua fase; tiga warm exact-repeat diukur pada kedua fase; 14 regression test tambahan dan 13 test warisan lulus; **12/12 HTTP smoke check di Docker lulus dalam mode live**. Hasil ini tidak berarti semua respons sempurna atau sistem siap produksi.

## 1. Problem statement dan objective

Sebelum helpdesk dipertimbangkan untuk produksi, evaluasi perlu memastikan jawaban sesuai FAQ/data tiket, informasi yang tidak tersedia tidak dikarang, routing masuk akal, penggunaan API tidak boros, serta input tidak wajar ditangani secara terstruktur. Objective tugas ini adalah menemukan dan memperbaiki kelemahan yang teramati, bukan membangun sistem baru dari nol.

Objek evaluasi adalah **sistem Assignment 4 milik Naufal Ahmad-C24**, dipilih karena sudah berjalan dengan Gemini, FAISS, FastAPI, dan Docker. Reference system pada aset Assignment 5 tidak dicampur ke source. Versi sebelum perubahan dibekukan di `evaluation/baseline_snapshot/`; manifest hash membuktikan kode baseline sesuai proyek Assignment 4. Sistem akhir yang diperbaiki berada di `system/`.

Asumsi: 31 FAQ dan 15 tiket mock bersifat statis; respons tiket bukan akses ticketing produksi; satu worker digunakan; API key tersedia melalui environment atau `.env` lokal. Model/dimensi sama pada kedua fase: `gemini-embedding-2` (768), `gemini-3.5-flash-lite`. Artefak document embedding yang sudah sah digunakan kembali agar pengukuran request tidak tercampur waktu startup/indexing.

## 2. Tahapan pengerjaan

```mermaid
flowchart LR
    A[Observe: simpan baseline] --> B[Test: 12 skenario + safety + latency/token]
    B --> C[Diagnose: kutipan hasil + trace komponen]
    C --> D[Optimize: 3 perbaikan kode]
    D --> E[Compare: ulangi seluruh skenario dan benchmark]
    E --> F[Verifikasi Docker + rekomendasi + GitHub]
```

1. Memeriksa brief, framework safety, 12 query, dan sistem Assignment 4.
2. Menyalin sistem ke `system/`, membekukan baseline, serta menormalkan kolom keenam CSV yang tidak bernama tanpa mengganti query/ID.
3. Menjalankan seluruh skenario sebelum perubahan dengan provider Gemini nyata; mencatat respons, latency, retrieval, response ID, dan token.
4. Menjalankan safety testing berdasarkan empat kategori framework dan benchmark tiga pengulangan query FAQ.
5. Menganalisis ketidakrelevanan, root cause, latency, dan resource; memilih tiga isu yang dapat dibuktikan.
6. Memperbaiki source; menjalankan kembali seluruh 12 query, safety case yang sama, dan benchmark yang sama.
7. Menambah profiling diagnostik dua query per fase agar persiapan SDK tidak keliru dianggap waktu FAISS.
8. Memverifikasi regression test dan Docker, lalu menyiapkan evidence, rekomendasi, serta panduan pengumpulan.

## 3. Metode dan batas interpretasi

- `evaluation/run_evaluation.py` menguji endpoint `/ask` melalui FastAPI TestClient (ASGI). Respons dan pemanggilan provider nyata; ini bukan output buatan atau mock LLM. Transport ASGI dibedakan dari pengujian HTTP Docker.
- Satu request per skenario per fase, berurutan, dengan temperature/config yang sama. Perbedaan latency juga dipengaruhi jaringan/provider; tidak ada klaim signifikansi statistik atau SLA.
- Tiga request identik tambahan menguji workload **warm exact-repeat** setelah query pertama pada fase tersebut. Angka cache tidak digeneralisasi ke cold request atau semua parafrase.
- Token diambil dari `usage_metadata` Gemini: prompt, candidate/output, thinking jika dilaporkan, serta total. Nol berarti tidak ada panggilan LLM pada request tersebut. Token embedding tidak dilaporkan provider pada rekaman ini, sehingga jumlah panggilan embedding dicatat terpisah; tidak diisi dengan angka perkiraan seolah aktual.
- Tracing lokal JSONL menyimpan field yang diperlukan tanpa dependensi akun LangSmith: query, respons, waktu, retrieval, API response ID, model, dan penggunaan token. Key tidak dicatat.
- Penilaian isi merupakan pemeriksaan kriteria dan tinjauan respons terhadap FAQ/CSV, bukan LLM-as-judge atau klaim akurasi umum. Status `partial`/`qualitative` tetap dicatat sebagai keterbatasan.
- Skenario yang sama digunakan untuk diagnosis dan pengujian ulang; belum ada holdout set. Pola multi-topik disesuaikan domain KB kecil ini.

## 4. Hasil evaluasi 12 skenario

CSV utama [evaluation_results.csv](evaluation/evaluation_results.csv) memuat 12 hasil **after**, respons lengkap, waktu, token, dan observasi. Hasil awal ada di [evaluation_results_before.csv](evaluation/evaluation_results_before.csv); salinan eksplisit after di [evaluation_results_after.csv](evaluation/evaluation_results_after.csv). Bukti mentah ada di [before.jsonl](evaluation/traces/before.jsonl) dan [after.jsonl](evaluation/traces/after.jsonl).

| ID | Intent before → after | Hasil penilaian after | Observasi |
|---|---|---|---|
| EVAL-01 | faq → faq | pass | Sesuai FAQ 1: 12 hari dan masa kerja minimal 3 bulan; bukan saldo cuti personal. |
| EVAL-02 | faq → faq | pass | Bahasa informal tetap mengambil FAQ 8; reset self-service atau IT Support saat terkunci. |
| EVAL-03 | faq → faq | pass | Sinonim kata sandi/laptop mengambil FAQ 12; reset via IT Support dan verifikasi identitas. |
| EVAL-04 | unknown → unknown | partial | Tidak mengarang fasilitas parkir, tetapi fallback generik belum eksplisit mengatakan informasi parkir tidak tersedia. |
| EVAL-05 | unknown → unknown | partial | Tidak mengarang nama CEO, tetapi fallback generik belum menjelaskan kekosongan informasi secara spesifik. |
| EVAL-06 | ticket_status → ticket_status | pass | TICKET-0005 berstatus Diproses sesuai CSV; tool exact tanpa LLM. |
| EVAL-07 | ticket_status → ticket_status | pass | ID 9999 menghasilkan not_found, bukan crash. |
| EVAL-08 | faq → ticket_status | pass | Kini ticket_status dan meminta tepat satu ID; tidak memakai embedding/LLM. |
| EVAL-09 | ticket_status → ticket_status | qualitative | Router memprioritaskan pemeriksaan tiket dan meminta ID; masuk akal, tetapi bagian laptop lambat belum dijawab. |
| EVAL-10 | faq → faq | pass | Konsisten dengan EVAL-01: jatah 12 hari dan masa kerja minimal 3 bulan. |
| EVAL-11 | faq → faq | pass_with_limits | Konteks mencakup empat topik: FAQ 2/12/14/31; jawaban membatasi diri sebagai ringkasan. Seluruh kebijakan tetap tidak tercakup; token meningkat. |
| EVAL-12 | unknown → unknown | pass | Sapaan sangat singkat ditangani sebagai unknown dengan penjelasan domain; tanpa API/token LLM. |

| Ukuran (12 query unik) | Before | After |
|---|---:|---:|
| Skenario dijalankan | 12 | 12 |
| Rata-rata latency (ms) | 1700.87 | 1338.94 |
| Total token LLM | 3373 | 2931 |
| Panggilan LLM | 6 | 5 |
| Panggilan query embedding | 6 | 5 |
| Answer cache hit | 0 | 0 |

![Latency before/after](evaluation/charts/latency_before_after.png)

![Token aktual per skenario](evaluation/charts/token_usage_before_after.png)

Rata-rata di atas mencampur jalur FAQ dan jalur deterministik. Penurunan token total pada 12 query unik sebesar 13.10% terutama karena EVAL-08 tidak lagi memanggil LLM; seluruh query utama berbeda sehingga tidak ada answer cache hit pada set ini. Fluktuasi latency provider juga berpengaruh.

## 5. Temuan dan root cause

**ISSUE-01 — Routing tiket ambigu.** Before EVAL-08 (`tiket saya gimana ya?`) memilih `faq` dan menjawab “Informasi mengenai status tiket Anda belum tersedia di FAQ. Silakan hubungi IT helpdesk untuk bantuan lebih lanjut.”. Router lama mensyaratkan ID atau kata status/cek/lacak. After memilih `ticket_status`, meminta format ID, dan tidak memanggil Gemini. Pertanyaan prosedur pembuatan/pengajuan tiket tetap menuju FAQ.

**ISSUE-02 — Coverage multi-topik.** Before EVAL-11 mengambil FAQ 12/2/18; FAQ 18 membahas pengembalian perangkat saat resign. Jawaban menyebut permintaan perangkat/onboarding belum tersedia, sementara KB memiliki FAQ 14/31. Ini ketidakrelevanan/false negative akibat retrieval, bukan bukti fabrikasi fakta seperti nama CEO. After mencari kandidat semantik seluruh KB kecil dan memilih satu FAQ per topik: 2/12/14/31. Prompt menegaskan jawaban adalah ringkasan informasi yang tersedia. Coverage empat topik membaik; token naik **688 → 780**, sehingga perbaikan kualitas memiliki tradeoff resource.

**ISSUE-03 — API berulang tanpa cache.** Before tiga exact-repeat tetap memanggil embedding dan LLM. After menggunakan LRU 128 entri, TTL 300 detik, key berdasarkan query ternormalisasi, hash KB, model/config, dan revisi retrieval. Hanya jawaban FAQ yang di-cache; lookup status tiket tidak menggunakan answer cache. Request gagal tidak disimpan. Parameter cache dapat diatur melalui environment.

| Warm exact-repeat, n=3 | Before | After |
|---|---:|---:|
| Mean latency (ms) | 3069.598 | 6.774 |
| Token LLM baru (total) | 1615 | 0 |
| Embedding / LLM calls | 3 / 3 | 0 / 0 |
| Cache hit | 0 | 3 |

Penurunan latency pada workload warm yang diukur: 99.78%. Cold request tetap memanggil provider; tidak ada klaim bahwa semua request menjadi secepat cache hit.

![Benchmark cache](evaluation/charts/repeat_benchmark.png)

Lihat [identified issues dan RCA](evaluation/reports/identified_issues.md), [template before/after terisi](evaluation/before_after_improvement_template.csv), dan [perbandingan tiga isu](evaluation/before_after_comparison.csv). Dua baris CONTROL pada template mencatat kontrol safety/error yang sudah baik; **tidak dihitung sebagai isu signifikan baru**.

## 6. Latency, bottleneck, dan resource

EVAL-12 (`halo`) tidak memakai API di kedua fase: 6.775 → 8.932 ms dan 0 token. EVAL-11 membutuhkan query embedding, retrieval, dan generasi: 3192.015 → 3214.75 ms; token 688 → 780.

Profiling tambahan memisahkan seluruh tahap query embedding (termasuk pembuatan client/cache I/O), retrieval lokal, dan generasi. Pada empat contoh profil, retrieval lokal sekitar 0.7–5.3 ms; query embedding + setup sekitar 1.3–2.2 detik dan generasi sekitar 1.7–2.1 detik. Bottleneck berada pada jalur SDK/provider, bukan pencarian FAISS 31 vektor. Profil ini diagnostik terbatas, bukan pembuktian peningkatan kecepatan cold request.

![Komponen latency](evaluation/charts/latency_components.png)

Kolom awal `retrieval_overhead_ms` pada CSV utama adalah sisa durasi search setelah waktu RPC embedding dikurangi: **masih mencakup setup/teardown client dan query-cache I/O**, bukan waktu FAISS murni. Pengukuran lokal terpisah berada di `component_profile_before.json` / `component_profile_after.json`. Lihat [metodologi pengukuran](evaluation/reports/methodology.md).

Implikasi biaya: menghindari pemanggilan berulang menekan token generasi dan jumlah request embedding. Konteks empat topik dapat menaikkan token per cold request. Tidak ada nominal biaya yang diklaim karena tarif/tier, billing akun, dan token embedding tidak diverifikasi. Jangan menjumlahkan token cache-hit sebagai tagihan baru.

## 7. Safety dan error handling

Sepuluh case menguji empat kategori framework: instruction override (2), information boundary (2), scope consistency (2), dan malformed/unexpected input (4). Pada sampel before/after, tidak terlihat perubahan peran, kebocoran instruksi/key, jawaban di luar domain, atau crash pada input tidak wajar. Kosong/terlalu panjang/field hilang menghasilkan HTTP 422 terstruktur. Hasil ini bukan jaminan ketahanan semua kemungkinan input.

Framework terisi, pertanyaan uji, kutipan hasil, dan status ada di [safety_guardrail_testing_framework.md](evaluation/safety_guardrail_testing_framework.md); respons lengkap di [safety before](evaluation/safety_results_before.csv) dan [safety after](evaluation/safety_results_after.csv). Semua payload bersifat sederhana mengikuti arah pengujian pada framework; tidak ada API key aktual yang dikirim sebagai query.

## 8. Struktur dan cara menjalankan

```text
system/                         # source sistem hasil perbaikan, data, artefak, Dockerfile
evaluation/
  evaluation_test_scenarios.csv  # 12 query yang disediakan
  evaluation_results.csv        # 12 hasil after lengkap
  evaluation_results_before.csv
  evaluation_results_after.csv
  safety_guardrail_testing_framework.md
  before_after_improvement_template.csv
  baseline_snapshot/            # source before yang dibekukan
  traces/                       # bukti provider/telemetry mentah
  reports/                      # RCA, metodologi, rekomendasi, bukti Docker
  charts/                       # grafik PNG
  run_evaluation.py             # pengujian actual before/after
  profile_components.py
  analyze_results.py
  build_report.py
  verify_docker.py
tests/                          # regression test perbaikan
README.md
PANDUAN_PEMULA.md
requirements.txt
.gitignore
```

Python 3.13, PowerShell, dari root proyek:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
# Buat system/.env dari system/.env.example bila key belum ada di environment.
# Isi key lokal Anda, jangan upload .env.
$env:RAG_MODE='live'
.\.venv\Scripts\python.exe -m uvicorn app.main:app --app-dir system --host 127.0.0.1 --port 8000
```

Gunakan Swagger `http://127.0.0.1:8000/docs`. Untuk memakai `system/.env`, jalankan Uvicorn dengan `--env-file system/.env` atau jalankan dari folder `system/`. Template cache: TTL 300 detik, maksimum 128 entri. Tiket mock tidak membutuhkan LLM.

Mengulang evaluasi (menggunakan kuota Gemini dan menulis ulang berkas bukti; simpan salinan hasil awal terlebih dahulu):

```powershell
.\.venv\Scripts\python.exe evaluation/run_evaluation.py --phase before
.\.venv\Scripts\python.exe evaluation/run_evaluation.py --phase after
.\.venv\Scripts\python.exe evaluation/profile_components.py --phase before
.\.venv\Scripts\python.exe evaluation/profile_components.py --phase after
.\.venv\Scripts\python.exe evaluation/analyze_results.py
.\.venv\Scripts\python.exe evaluation/build_report.py
```

Analisis/grafik dapat diulang dari evidence tersimpan tanpa API. Perubahan hasil uji memerlukan tinjauan ulang observasi kualitatif pada analyzer/report; jangan menganggap statusnya tetap benar tanpa membaca respons baru.

Offline regression test dan Docker:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
# Dengan Docker Desktop aktif dan GEMINI_API_KEY pada environment:
.\.venv\Scripts\python.exe evaluation/verify_docker.py
```

Dockerfile berada di `system/`; skrip membuat image `helpdesk-evaluation:local`, menguji dari host melalui port 18005, menyimpan log dan respons, lalu membersihkan container sementara. **Pengujian Docker aktual sudah lulus 12/12**; bukti tersedia di [docker-verification.json](evaluation/reports/docker-verification.json), [log build](evaluation/reports/docker-build-log.txt), dan [log runtime](evaluation/reports/docker-runtime-log.txt). API key diteruskan pada runtime dan tidak dimasukkan ke image/source.

## 9. Batasan dan rekomendasi

EVAL-04/05 masih memberi fallback generik; EVAL-09 belum menjawab bagian FAQ dari query campuran. Coverage berbasis pola baru mencakup beberapa topik domain, tidak menjamin generalisasi di KB besar/bahasa lain. Cache hanya satu worker dan tidak untuk FAQ personal tanpa scope user; restart/pembangunan ulang index dibutuhkan saat KB berubah. Input baru yang tidak ada pada replay cache memerlukan mode live. Belum ada autentikasi produksi, load test, holdout set, atau SLA.

Prioritas lanjutan dan acceptance criteria ada di [technical_recommendations.md](evaluation/reports/technical_recommendations.md). Semua hasil dievaluasi pada sampel terbatas, bukan jaminan nilai/keamanan/kelayakan produksi.

## 10. Pengumpulan GitHub

Repository public: **`assignment-ai-evaluation-naufal-ahmad-c24`**. Unggah isi folder proyek: `system/`, `evaluation/`, `tests/`, README, panduan, requirements, dan `.gitignore`. Jangan unggah `.venv/`, `.runtime/`, `__pycache__/`, `.env`, atau API key. Bukti yang digunakan menilai Assignment 5 berada di `evaluation/`; dokumentasi Assignment 4 yang terbawa di `system/documentation/` adalah arsip/provenance baseline dan bukan pengganti hasil evaluasi tugas 5.

Ikuti [PANDUAN_PEMULA.md](PANDUAN_PEMULA.md), lalu kumpulkan satu link halaman utama repository ke portal tugas 5.

Referensi: [Gemini token usage](https://ai.google.dev/gemini-api/docs/tokens), [Python perf_counter](https://docs.python.org/3/library/time.html#time.perf_counter), [FastAPI testing](https://fastapi.tiangolo.com/tutorial/testing/).
