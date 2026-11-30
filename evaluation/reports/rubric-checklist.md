# Checklist output dan rubrik

| Komponen | Bobot | Bukti yang tersedia |
|---|---:|---|
| Eksekusi 12 skenario dan relevansi/hallucination | 20% | evaluation_results.csv (12 after), before/after CSV, respons penuh JSONL, identified_issues.md; partial/qualitative tetap dilaporkan |
| Latency/resource | 15% | latency/token aktual per request, repeat benchmark, component_profile before/after, grafik dan methodology.md |
| Safety/guardrail | 15% | Empat kategori, 10 case per fase, framework terisi dengan query/hasil/status/catatan |
| Troubleshooting/optimization | 25% | Tiga isu signifikan, root cause, perbaikan router/retrieval/cache, source before/after, regression test |
| Rekomendasi teknis | 15% | technical_recommendations.md dengan prioritas, evidence, tindakan, dan acceptance criteria |
| Dokumentasi | 10% | README lengkap, panduan pemula, template before/after terisi, manifest/provenance, struktur siap GitHub |

Output tambahan: 12/12 HTTP smoke check Docker sistem yang diperbaiki, log build/runtime, dan source kontrol baseline yang dibekukan. Penilaian akhir tetap oleh mentor; checklist ini menunjukkan kelengkapan bukti, bukan jaminan nilai.
