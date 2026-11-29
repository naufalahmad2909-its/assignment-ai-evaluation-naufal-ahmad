# Sistem IT Helpdesk setelah perbaikan Assignment 5

Sistem ini berasal dari Assignment 4 milik Naufal Ahmad-C24. Perbaikan baru: router tiket tanpa ID, retrieval multi-topik, dan FAQ answer cache TTL/LRU. Penjelasan hasil tugas 5 ada pada [README utama](../README.md) dan [identified issues](../evaluation/reports/identified_issues.md).

Source `app/`, data, artefak embedding/index, Dockerfile dan dependency dapat dijalankan mandiri dari folder ini. Gunakan Python 3.13 dan `GEMINI_API_KEY` pada environment atau `.env` lokal. Salin `.env.example` hanya jika perlu membuat `.env`; jangan unggah key.

```powershell
uvicorn app.main:app --host 127.0.0.1 --port 8000
```

`RAG_MODE=live` menggunakan Gemini untuk cache miss. `ANSWER_CACHE_TTL_SECONDS=300` dan `ANSWER_CACHE_MAX_ENTRIES=128` mengatur cache FAQ; TTL 0 menonaktifkan cache. Model/config/hash KB dan revisi retrieval menjadi bagian key. Tiket tidak di-cache oleh answer cache. `RAG_MODE=replay` untuk pertanyaan yang memiliki rekaman jawaban/prompt sesuai.

Dokumentasi/script/test warisan Assignment 4 tetap disimpan sebagai provenance. Hasil dan skrip evaluasi **Assignment 5** yang menjadi bukti pengumpulan berada pada folder `../evaluation/`, termasuk `verify_docker.py` yang membangun image `helpdesk-evaluation:local` dan memakai port 18005.
