import streamlit as st
import os
import shutil

# --- IMPORT LIBRARY ---
from langchain_community.document_loaders import DirectoryLoader, PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter 
from langchain_community.embeddings import SentenceTransformerEmbeddings
from langchain_community.vectorstores import Chroma

# --- KONFIGURASI HALAMAN WEB ---
st.set_page_config(page_title="Smart Search", page_icon="🔍", layout="wide")

# --- JUDUL APLIKASI ---
st.header("🔍 Smart Search ")

# --- FUNGSI UTAMA (AI BACKEND) ---
@st.cache_resource
def generate_vector_store():
    data_folder = "data"
    persist_directory = "db_storage"

    # Cek apakah folder data ada dan berisi file
    if not os.path.exists(data_folder) or not os.listdir(data_folder):
        st.error("⚠️ Folder 'data' kosong! Masukkan file PDF dulu.")
        return None

    with st.spinner("⚙️ Sedang membaca dokumen & melatih AI..."):
        try:
            # 1. Load semua PDF
            loader = DirectoryLoader(data_folder, glob="./*.pdf", loader_cls=PyPDFLoader)
            documents = loader.load()
            
            if not documents:
                st.warning("File PDF ditemukan tapi tidak bisa dibaca.")
                return None

            # 2. Pecah teks panjang jadi potongan kecil
            text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
            chunks = text_splitter.split_documents(documents)
            
            # 3. Siapkan Model Embedding (Otak AI)
            embedding_model = SentenceTransformerEmbeddings(model_name="all-MiniLM-L6-v2")
            
            # 4. Masukkan ke Database ChromaDB
                
            db = Chroma.from_documents(
                documents=chunks, 
                embedding=embedding_model,
                persist_directory=persist_directory
            )
            
            st.success(f"✅ Sistem siap! Terhubung dengan {len(documents)} dokumen.")
            return db
            
        except Exception as e:
            st.error(f"Terjadi Error: {e}")
            return None

# --- SIDEBAR ---
with st.sidebar:
    st.write("### ⚙️ Panel Kontrol")
    if st.button("🔄 Refresh Data Baru"):
        st.cache_resource.clear()
        st.rerun()
    st.info("Tip: Masukkan file PDF baru ke folder `data`, lalu klik tombol Refresh di atas.")

# --- JALANKAN PROSES AI ---
vector_db = generate_vector_store()

# --- INTERFACE PENCARIAN ---
st.divider()
col1, col2 = st.columns([3, 1])
with col1:
    query = st.text_input("Apa yang ingin Anda cari?", placeholder="Ketik judul file atau topik isinya...")

if query:
    # 1. PENCARIAN BERDASARKAN NAMA FILE (JUDUL)
    st.subheader("📂 Hasil Berdasarkan Nama File:")
    
    # Ambil daftar file di folder data
    try:
        all_files = os.listdir("data")
        # Filter file yang namanya mengandung kata kunci
        matching_files = [f for f in all_files if query.lower() in f.lower() and f.endswith(".pdf")]
        
        if matching_files:
            for f_name in matching_files:
                file_path = os.path.join("data", f_name)
                
                with st.container():
                    col_text, col_dl = st.columns([4, 1])
                    with col_text:
                        st.write(f"📄 **{f_name}**")
                    with col_dl:
                        try:
                            with open(file_path, "rb") as file:
                                st.download_button(
                                    label="⬇️ Download",
                                    data=file,
                                    file_name=f_name,
                                    mime="application/pdf",
                                    key=f"dl_title_{f_name}"
                                )
                        except:
                            st.error("File error")
                    st.divider()
        else:
            st.caption("❌ Tidak ada nama file yang cocok.")
            
    except Exception as e:
        st.error("Gagal membaca folder data.")

    # 2. PENCARIAN BERDASARKAN ISI (AI SEMANTIC SEARCH)
    
    if vector_db:
        st.subheader("🧠 Hasil Berdasarkan Isi:")
        
        results = vector_db.similarity_search(query, k=3)
        
        if results:
            for i, doc in enumerate(results):
                file_path = doc.metadata.get('source', '')
                file_name = os.path.basename(file_path)
                
                with st.expander(f"Hasil #{i+1}: Ditemukan di '{file_name}'"):
                    # Tampilkan cuplikan teks
                    st.info(f"... {doc.page_content[:400]} ...")
                    
                    # Tombol Download
                    try:
                        with open(file_path, "rb") as file:
                            st.download_button(
                                label=f"⬇️ Download {file_name}",
                                data=file,
                                file_name=file_name,
                                mime="application/pdf",
                                key=f"dl_ai_{i}"
                            )
                    except:
                        st.warning("File asli tidak ditemukan.")
        else:
            st.write("AI tidak menemukan isi dokumen yang relevan.")