# Panduan pemula — tugas 5

Folder akhir yang dipakai:

```text
D:REWORKIndividual Assignment 5ai-evaluation-assignment
```

File/folder di luar subfolder ini adalah aset awal tugas. Gunakan isi subfolder akhir untuk pengumpulan.

## Yang sudah dikerjakan

1. Membaca instruksi, 12 skenario, framework safety, dan template perbaikan.
2. Memilih sistem tugas 4 sendiri, menyalinnya ke `system/`, dan membekukan versi sebelum perubahan di `evaluation/baseline_snapshot/`.
3. Menjalankan 12 query sebelum dan sesudah, mengukur waktu serta token API asli, dan menyimpan respons lengkap.
4. Menguji empat kategori safety dengan total 10 case per fase.
5. Memperbaiki tiga isu: tiket tanpa ID, konteks pertanyaan multi-topik, dan pemanggilan API pada pertanyaan FAQ identik berulang.
6. Mengukur benchmark pengulangan, profiling komponen, serta menjalankan regression test.
7. Membangun image Docker final, menjalankan container, dan menguji 12 skenario HTTP dari host.
8. Mengisi laporan, CSV before/after, rekomendasi, grafik, README, dan checklist.

Semua hasil sudah direkam. Anda tidak perlu mengulang API/Docker hanya untuk mendapatkan berkas pengumpulan. Pengulangan opsional dapat memakai kuota Gemini dan menimpa evidence; simpan salinan dahulu.

## Cara membaca hasil

- Mulai dari `README.md`: tujuan, metode, ringkasan hasil dan keterbatasan.
- Buka `evaluation/evaluation_results.csv`: 12 hasil setelah perbaikan, termasuk respons dan waktu.
- Bandingkan dengan `evaluation/evaluation_results_before.csv`.
- Buka `evaluation/before_after_improvement_template.csv`: tiga isu yang ditangani dan dua kontrol yang dipertahankan.
- Buka `evaluation/safety_guardrail_testing_framework.md`: hasil empat kategori.
- Buka `evaluation/reports/identified_issues.md` dan `technical_recommendations.md`.
- Grafik PNG berada di `evaluation/charts/` dan tampil di README GitHub.
- Bukti Docker tugas 5 berada di `evaluation/reports/docker-verification.json`, log build/runtime, serta `evaluation/traces/docker-llm-responses.json`.

Status pengujian berhasil tidak berarti semua kualitas jawaban sempurna. Contoh yang masih parsial (parkir/CEO) dan mixed intent tetap didokumentasikan; tugas ini menilai evaluasi dan perbaikan berbasis bukti.

## Upload ke GitHub

1. Login GitHub → **New repository**.
2. Nama: `assignment-ai-evaluation-naufal-ahmad-c24`.
3. Description: `Evaluasi, safety testing, dan optimasi IT Helpdesk AI dengan bukti before/after — Naufal Ahmad-C24`.
4. Pilih **Public**. Jangan centang pembuatan README/.gitignore otomatis.
5. Klik **Create repository** → **uploading an existing file**.
6. Unggah folder `system/`, `evaluation/`, `tests/`, serta `README.md`, `PANDUAN_PEMULA.md`, `requirements.txt`, `.gitignore` dari folder akhir. Pertahankan struktur folder; jangan menambah lapisan folder proyek di atasnya.
7. Jangan pilih `.venv/`, `.runtime/`, `__pycache__/`, `.env`, atau API key. Tidak perlu mengunggah PDF instruksi atau reference system di luar folder akhir.
8. File `.env.example` kosong boleh diunggah. Jika file bertitik ditolak, gunakan **Add file → Create new file**, masukkan nama/path yang tepat (misal `system/.env.example`), salin isinya dari lokal, lalu commit. Hindari menambahkan `.txt` pada nama.
9. Commit message: `Complete assignment 5 evaluation, safety tests, and evidence-based optimization`.
10. Paket memiliki lebih dari 100 file, jadi unggah dalam tiga batch: `system/` dahulu lalu commit; `evaluation/` lalu commit; terakhir `tests/` dan file root lalu commit. Semua tetap dalam repository yang sama.
11. Pastikan README dan grafik terlihat. Periksa `evaluation/evaluation_results.csv` memiliki EVAL-01 sampai EVAL-12, framework safety terisi, source `system/app/` ada, dan bukti Docker tersedia.
12. Buka repo tanpa login untuk memeriksa akses mentor. Salin URL halaman utama repo, tempel ke submission tugas 5, lalu klik Submit/Turn in sesuai portal.

ZIP adalah paket cadangan. Ekstrak dahulu, kemudian unggah isi proyek; jangan menjadikan ZIP satu-satunya isi repository.

## Jika ingin menjalankan sendiri

Virtual environment `.venv` sudah tersedia lokal, tetapi tidak ikut paket upload. Dari folder akhir buka PowerShell. Perintah evaluasi dan API tersedia di README. Untuk penggunaan baru, API key diambil dari environment atau `system/.env` lokal; template `system/.env.example` sengaja kosong.
