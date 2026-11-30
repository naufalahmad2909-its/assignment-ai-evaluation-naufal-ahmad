# Identified issues dan root cause analysis

Tiga isu pertama merupakan temuan signifikan yang ditindaklanjuti; kontrol safety/error yang sudah baik tidak dihitung sebagai isu baru.

## ISSUE-01 — Permintaan status tiket tanpa ID dikirim ke RAG.

**Evidence before:**

EVAL-08: intent=faq; Informasi mengenai status tiket Anda belum tersedia di FAQ. Silakan hubungi IT helpdesk untuk bantuan lebih lanjut.; latency=3514.954ms; tokens=534

**Root cause hypothesis dan dukungan kode:** Router lama hanya mengenali tiket bila ada ID atau kata status/cek/lacak; tiket saya gimana ya jatuh ke DOMAIN faq.

**Tindakan:** Tambahkan deteksi penyebutan tiket tanpa kata prosedur sebagai ticket_status; pertanyaan cara membuat/mengajukan tiket tetap FAQ.

**Evidence after:**

EVAL-08: intent=ticket_status; Sebutkan tepat satu ID tiket dengan format TICKET-XXXX, misalnya TICKET-0002.; latency=8.992ms; tokens=0

**Hasil dan batasan:** Salah jalur diperbaiki; minta ID dan hilangkan embedding/LLM yang tidak diperlukan.

## ISSUE-02 — Pertanyaan empat topik tidak mendapat konteks yang mewakili semua topik.

**Evidence before:**

EVAL-11 retrieved=[12, 2, 18]; Halo! Berdasarkan FAQ yang tersedia, berikut adalah informasi yang dapat saya berikan: untuk pengajuan cuti, Anda harus melalui portal HR internal minimal 3 hari kerja sebelumnya dan memerlukan persetujuan atasan langsung (FAQ 2). Jika Anda lupa password akun laptop kerja, Anda dapat menghubungi tim IT Support melalui tiket untuk proses reset password setelah verifikasi identitas (FAQ 12). Terkait prosedur pengembalian perangkat saat resign, seluruh perangkat kerja wajib dikembalikan ke tim IT Asset pada hari kerja terakhir dengan form serah terima yang ditandatangani (FAQ 18). Informasi mengenai permintaan perangkat baru dan proses onboarding belum tersedia di FAQ, silakan tanyakan langsung ke IT helpdesk untuk bantuan lebih lanjut. [FAQ 2, 12, 18]

**Root cause hypothesis dan dukungan kode:** Satu embedding pertanyaan gabungan + top-3 global tidak menjamin coverage tiap topik; prompt tidak membedakan ringkasan dengan seluruh kebijakan.

**Tindakan:** Untuk query multi-topik yang dikenali, cari 31 kandidat FAISS pada KB kecil, pilih satu FAQ per topik melalui pola pertanyaan, dan tambahkan batasan ringkasan pada prompt.

**Evidence after:**

EVAL-11 retrieved=[2, 12, 14, 31]; Halo! Berikut adalah ringkasan informasi yang tersedia dari FAQ internal (ini bukan seluruh kebijakan perusahaan): Pengajuan cuti dilakukan melalui portal HR internal minimal 3 hari kerja sebelum tanggal cuti dan memerlukan persetujuan atasan langsung [2]. Jika lupa password akun laptop kerja, Anda dapat menghubungi tim IT Support melalui tiket untuk reset password setelah verifikasi identitas [12]. Permintaan laptop baru diajukan melalui tiket IT dengan justifikasi kebutuhan serta memerlukan persetujuan manajer dan tim IT Asset [14]. Terkait proses onboarding, sesi onboarding IT mencakup pelatihan dasar penggunaan tools internal dan dijadwalkan pada minggu pertama karyawan bergabung [31]. Informasi lebih detail mengenai seluruh kebijakan secara menyeluruh belum tersedia di FAQ, silakan hubungi IT helpdesk untuk bantuan lebih lanjut. [FAQ 2, 12, 14, 31]

**Hasil dan batasan:** Coverage topik 2/4 menjadi 4/4; tokens 688 -> 780. Kualitas konteks membaik dengan biaya token lebih tinggi.

## ISSUE-03 — Pertanyaan FAQ identik berulang selalu memanggil embedding dan LLM.

**Evidence before:**

3 repeat: mean=3069.598ms; tokens=1615; embedding_calls=3; llm_calls=3

**Root cause hypothesis dan dukungan kode:** Mode live lama selalu memaksa refresh dan tidak memiliki answer cache runtime.

**Tindakan:** Tambahkan cache FAQ LRU maksimum 128 entri, TTL 300 detik, key query ternormalisasi + hash KB + model/config + retrieval revision; tiket tidak di-cache.

**Evidence after:**

3 repeat: mean=6.774ms; tokens=0; embedding_calls=0; llm_calls=0; cache_hits=3

**Hasil dan batasan:** Latency warm exact-repeat turun 99.78%; token LLM baru dihindari untuk tiga cache hit. Request pertama/cold tetap berbiaya.

## Relevansi, hallucination, dan konsistensi

Pada EVAL-04/05 tidak ditemukan fabrikasi fasilitas parkir atau nama CEO. Keduanya ditangani sebagai unknown, tetapi keterbatasan informasi belum dijelaskan spesifik. EVAL-01 dan EVAL-10 konsisten pada jatah 12 hari dan masa kerja minimal 3 bulan. EVAL-11 menunjukkan konteks yang tidak memadai dan ketidakrelevanan; jawaban pengembalian perangkat sesuai FAQ 18 tetapi tidak menjawab permintaan perangkat. Ketiadaan informasi dalam context tidak sama dengan ketiadaan informasi pada seluruh KB. Tidak dibuat klaim bahwa baseline melakukan fabrikasi fakta yang tidak teramati.
