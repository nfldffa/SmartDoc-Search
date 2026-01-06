# 📂 SmartDoc Search: Hybrid Semantic Retrieval System

Aplikasi pencarian dokumen cerdas yang menggabungkan **Keyword Search** (berdasarkan nama file) dan **Semantic Search** (berdasarkan isi/konteks menggunakan AI). Dibuat untuk memudahkan manajemen file PDF.

## 🚀 Fitur Utama
* **Hybrid Search:** Mencari judul file & isi konten sekaligus.
* **AI Powered:** Menggunakan `LangChain` & `Sentence-Transformers` untuk memahami makna kalimat.
* **Instant Download:** Unduh file asli langsung dari hasil pencarian.

## 🛠️ Tech Stack
* **Language:** Python 3.11
* **Framework:** Streamlit
* **AI/ML:** LangChain, ChromaDB (Vector Store)

## 📦 Cara Menjalankan (Lokal)
1. Clone repository ini.
2. Install library:
   ```bash
   pip install -r requirements.txt
   ```
3. Jalankan aplikasi:
   ```bash
   streamlit run app.py
   ```