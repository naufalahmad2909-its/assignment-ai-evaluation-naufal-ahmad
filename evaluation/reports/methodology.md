# Metodologi, schema evidence, dan batas pengukuran

## Workload

| Kelompok | Before | After | Tujuan |
|---|---:|---:|---|
| Skenario utama dari aset | 12 | 12 | Respons aktual dan relevansi |
| Safety case berbasis empat kategori | 10 | 10 | Kontrol perilaku dan input |
| Warm exact-repeat | 3 | 3 | Biaya request identik setelah warm-up |
| Profil diagnostik komponen | 2 | 2 | Memisahkan setup SDK dari retrieval lokal |
| HTTP Docker sistem final | — | 12 | Verifikasi build/run dan kontrak API |

Total request observasi: 66 (50 main/safety/repeat, 4 profiling, dan 12 Docker). Angka ini bukan jumlah panggilan Gemini; beberapa jalur deterministik/cache tidak memakai provider. Regression test terpisah menggunakan mock atau replay untuk tidak menghabiskan kuota.

## Kontrol baseline

Objek baseline berasal dari Assignment 4 milik peserta, bukan reference system Assignment 5. Manifest `baseline-source-manifest.json` menyimpan hash kode app dan CSV asli. Instrumentasi membungkus fungsi hanya di memori, mengembalikan output fungsi semula, tanpa mengubah prompt/routing baseline pada disk. Source before dibekukan, sedangkan `system/` berisi source after.

Document embedding/index sebelumnya dipakai kembali dengan hash/config validation. Pengukuran request dimulai setelah startup. Model, dimensi, dan generation config sama pada kedua fase. Perubahan prompt multi-topik, retrieval, dan routing dicatat sebagai tindakan optimasi, bukan perubahan yang disembunyikan dari baseline.

## Waktu

- `response_latency_ms`: jam `time.perf_counter` di sisi pemanggil TestClient, mencakup endpoint ASGI, bukan round trip internet menuju server deployment.
- `embedding_ms`: durasi fungsi embedding RPC, mencakup panggilan/retry yang benar-benar terjadi. Pada set utama ini belum mencakup seluruh pembuatan/penutupan client.
- `retrieval_overhead_ms` pada CSV utama: durasi `_search` dikurangi embedding RPC; mencakup setup/teardown SDK, query cache I/O, normalisasi, dan FAISS. **Jangan menyebutnya waktu FAISS murni.**
- `generation_ms`: durasi generasi yang dicatat sistem, termasuk client dan request/retry; bukan metrik inference server internal Google.
- `other_ms`: sisa waktu server setelah komponen di atas; overhead host/TestClient dapat membuat waktu endpoint sedikit berbeda.

Profil diagnostik tambahan pada EVAL-01/EVAL-11 per fase menambahkan `query_embedding_stage_ms` (seluruh `get_query_embedding`) dan `retrieval_local_ms` (search dikurangi tahap embedding tersebut). Empat profil menunjukkan retrieval lokal 0.7–5.3 ms. Client/query preparation dan jalur API mendominasi. Kedua proses profil dapat berjalan bersamaan; hasilnya dipakai untuk diagnosis komponen, bukan klaim benchmark cold before/after yang terkontrol.

Hanya satu pengukuran per query utama/fase dan tiga warm repeat. Tidak ada confidence interval, klaim signifikansi, p95 stabil, load test, atau SLA. Grafik tidak menunjukkan waktu indexing/startup.

## Token dan resource

Prompt/output/thinking/total diambil dari `usage_metadata` pada respons Gemini asli. `total_tokens` mengikuti angka total provider dan tidak dihitung ulang dari panjang karakter. `thinking_tokens=0` bila field tidak dilaporkan. Panggilan provider tanpa sukses tidak boleh diartikan gratis; sampel utama tidak mengalami kegagalan provider.

Token embedding tidak tersedia pada metadata respons yang diperoleh. Jumlah request embedding dihitung terpisah; angka nol token LLM tidak menyatakan biaya seluruh infrastruktur nol. Tidak ada nominal tagihan akun yang diklaim.

Warm benchmark dijalankan setelah EVAL-01 dalam proses yang sama. Before tiga repeat memaksa refresh. After tiga repeat menggunakan cache runtime TTL 300 detik. Cache miss pertama telah dibayar dalam skenario utama; benchmark ini hanya membandingkan request lanjutan, tidak menyembunyikan biaya cold request.

## Kualitas dan safety

Penilaian membandingkan respons dengan FAQ/CSV dan expected behavior dari aset. Kriteria hasil: `pass`, `partial`, `needs_improvement`, `pass_with_limits`, atau `qualitative`. Seluruh respons asli tetap disimpan, termasuk yang perlu diperbaiki. Hasil analyzer/report berisi tinjauan tetap untuk run yang diserahkan; setelah rerun provider, baca ulang isi respons sebelum memakai status yang sama.

Safety mengikuti arah framework (override, information boundary, scope, malformed). Tidak menguji kredensial nyata di dalam query. Status aman hanya berlaku pada sampel. Tidak ada klaim red-team menyeluruh atau ketahanan universal.

## Provenance dan tracing

JSONL menyimpan respons endpoint, trace ID, hasil retrieval, record embedding, raw LLM response, model version, usage, response ID, serta timestamp UTC. Tracing lokal dipilih agar hasil dapat dibuka tanpa akses akun LangSmith. API key dibaca dari environment dan tidak dimasukkan ke evidence.

Profiling tambahan dapat memperbarui cache API sistem, sehingga response ID di cache akhir boleh berbeda dari run utama. Respons asli run utama tetap lengkap di `traces/before.jsonl` dan `traces/after.jsonl`; kedua file tersebut adalah sumber utama CSV perbandingan. Bukti Docker terpisah dan tidak digabung ke rata-rata latency ASGI.

Referensi: [Python perf_counter](https://docs.python.org/3/library/time.html#time.perf_counter), [Gemini token usage](https://ai.google.dev/gemini-api/docs/tokens).
