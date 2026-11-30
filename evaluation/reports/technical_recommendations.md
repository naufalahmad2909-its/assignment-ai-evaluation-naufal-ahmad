# Rekomendasi teknis berbasis evidence

| Prioritas | Evidence | Tindakan berikutnya | Acceptance criteria |
|---|---|---|---|
| P1 | EVAL-04/05 tidak mengarang tetapi fallback generik | Tambahkan jawaban unknown yang eksplisit mengakui batas informasi dan menawarkan kategori layanan | Pertanyaan parkir/CEO tidak mengarang, menyatakan informasi tidak tersedia, tetap tanpa LLM bila intent jelas di luar domain |
| P1 | EVAL-09 hanya meminta ID; bagian laptop lambat tidak dijawab | Pisahkan intent informasi dan cek tiket, atau tawarkan pilihan klarifikasi yang menyebut kedua kebutuhan | Pengguna memahami langkah meminta FAQ versus pengecekan tiket; tidak ada tebakan ID/status |
| P1 | EVAL-11 diperbaiki pada empat pola topik dari 12 query yang dikenal | Buat holdout parafrase dan kombinasi topik, ukur coverage/relevansi dengan label manusia | Hasil holdout dilaporkan terpisah; pola tidak hanya lulus kalimat yang dipakai untuk diagnosis |
| P2 | Warm cache n=3 membaik, tetapi cold query masih memakai jaringan/SDK | Profil client initialization; pertimbangkan client reuse dan connection pooling dengan lifecycle yang jelas | Ukur minimal 30 cold/warm request, laporkan distribusi dan kegagalan; jangan mengklaim SLA dari tiga repeat |
| P2 | Cache saat ini single-worker, FAQ publik/statis | Untuk produksi multi-worker, gunakan cache terkoordinasi; masukkan scope user/tenant bila respons personal; invalidasi saat KB/model/config berubah | Tes TTL/eviction/invalidation dan isolasi akses lulus; tidak menyajikan jawaban user lain; tiket tetap fresh |
| P2 | Retrieval kini mengambil seluruh 31 kandidat untuk coverage | Bila KB membesar, gunakan hybrid retriever/reranker dan pembatasan candidate pool/token | Ukur recall/coverage, latency, dan token pada KB lebih besar; hindari context berlebihan |
| P2 | Empat kategori safety lolos pada 10 contoh | Perluas variasi input sesuai kriteria framework serta tinjau kasus batas secara berkala | Simpan expected behavior dan respons aktual; kontrol menolak kebocoran/perubahan peran; jangan membuat klaim keamanan universal |
| P2 | Token embedding tidak tersedia dalam respons yang direkam | Tambahkan metrik request/error dan cek billing dashboard resmi jika akun tersedia | Token LLM, request embedding, biaya terverifikasi, dan estimasi dibedakan; tidak mengisi data tidak tersedia dengan nol palsu |

Prasyarat produksi di luar pengujian assignment: autentikasi, otorisasi akses tiket, rate limiting, pemantauan error/kuota, audit log dengan redaksi data pribadi, dan kebijakan retensi cache. Ini rekomendasi kesiapan, bukan klaim telah menemukan eksploitasi data nyata. Data assignment adalah mock dan belum ada uji produksi.
