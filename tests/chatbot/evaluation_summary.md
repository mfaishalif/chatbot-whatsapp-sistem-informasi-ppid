# Chatbot Accuracy Evaluation (Official)

**Tanggal:** 21 Desember 2024
**Metode:** Evaluasi 20 Pertanyaan Spesifik dengan Konteks RAG
**Script:** `tests/chatbot/evaluate_accuracy.py` (Local Embedding + PgVector)

## Ringkasan Eksekutif

Evaluasi dilakukan untuk mengukur akurasi retrieval (Vector Search) dan kualitas jawaban LLM (Generation) terhadap 20 pertanyaan faktual mengenai PPID Bojonegoro.

| Metrik | Jumlah | Persentase |
| :--- | :--- | :--- |
| **✅ Accurate** | **18** | **90%** |
| **⚠️ Partial** | **2** | **10%** |
| **❌ Inaccurate** | **0** | **0%** |
| **Total** | **20** | **100%** |

## Detail Analisis

### ✅ Komponen yang Sangat Baik (Accurate)
Mayoritas pertanyaan (18/20) dijawab dengan sangat akurat karena **konteks retrieval yang tepat**.
*   **Visi Misi & Profil**: Retrieval berhasil mengambil dokumen "Visi Misi" dan "Profil PPID" dengan similarity score tinggi (>0.68).
*   **Data Pejabat**: LLM berhasil mengidentifikasi nama pejabat ("Heri Widodo", "Andik Sudjarwo", "Nurul Azizah") dari dokumen LHKPN.
*   **Prosedur & Maklumat**: Informasi mengenai cara permohonan, keberatan, dan maklumat pelayanan diambil dari dokumen SOP yang relevan.
*   **Handling "No Info"**: Untuk pertanyaan seperti "Upaya BPBD mengatasi kekeringan" atau "Berita RSUD", LLM dengan benar menyatakan **tidak memiliki informasi** karena memang tidak ada dokumen yang relevan di database, daripada melakukan halusinasi/mengarang jawaban.

### ⚠️ Area Peningkatan (Partial)
Ditemukan 2 pertanyaan yang hasilnya "Partial":

1.  **Hak Pemohon Informasi (Q5)**
    *   **Isu**: LLM memberikan daftar hak pemohon yang benar secara umum, tetapi daftar spesifik tersebut tidak ditemukan eksplisit dalam *snippet* konteks yang terambil.
    *   **Analisis**: Kemungkinan LLM menggunakan *general knowledge* atau informasi tersirat.
    *   **Rekomendasi**: Perkaya dokumen database dengan teks eksplisit UU KIP Pasal 4 (Hak Pemohon).

2.  **Daftar Aset (Q15)**
    *   **Isu**: User bertanya "Dimana bisa melihat daftar aset", LLM memberikan link ke dokumen tahun 2020. Padahal di konteks tersedia dokumen 2025.
    *   **Analisis**: LLM "terkecoh" dengan banyaknya dokumen aset (2017, 2018, 2020, 2021, 2025) dan memilih salah satu yang bukan terbaru.
    *   **Rekomendasi**: Filter retrieval untuk memprioritaskan dokumen dengan tahun terbaru di metadata.

### 📝 Catatan Kualitas Data (Q9 & Q14)
Ada dua kasus unik yang dikategorikan **Accurate** meskipun LLM menjawab "Tidak ada informasi detail":
*   **Q9 (Siapa Bupati 2025?)**: Konteks retrieval menemukan dokumen berjudul `BUPATI-SETYO-WAHONO-2025.pdf`, namun **isi teks** (hasil ekstraksi PDF) hanya berisi "Detail Pejabat: Bupati Bojonegoro 2025" tanpa menyebut nama "Setyo Wahono" secara eksplisit dalam teks. LLM benar untuk tidak menebak.
    *   *Solusi*: Perbaiki proses scraping/ingestion untuk memastikan nama file/URL juga masuk ke dalam *text content* yang dibaca LLM.
*   **Q14 (Data Aset 2025)**: Retrieval menemukan dokumen aset, tapi isinya hanya judul. LLM benar menolak menguraikan "apa saja datanya" karena isinya kosong.

## Kesimpulan
Sistem RAG berjalan sangat baik dengan akurasi **90%**. Mekanisme *retrieval* berhasil menemukan dokumen yang relevan (rata-rata similarity 0.6+). Kegagalan minor lebih disebabkan oleh **kualitas konten data (ingestion)** daripada logika chatbot itu sendiri.

---
*Dibuat otomatis oleh AI Assistant berdasarkan hasil `evaluation_results.json`.*
