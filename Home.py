# Home.py
import streamlit as st

st.set_page_config(
    page_title="Sistem Rekomendasi KRS",
    page_icon="📚",
    layout="wide",
)

st.title("📚 Sistem Rekomendasi KRS")
st.markdown("**PSTBI — Pencarian Semantik dan Temu Balik Informasi**")
st.divider()

col1, col2, col3 = st.columns(3)

with col1:
    st.info("### 🎯 Rekomendasi\nMasukkan minat dan semester kamu untuk mendapat rekomendasi matkul yang relevan menggunakan **TF-IDF + IndoBERT hybrid scoring**.")

with col2:
    st.success("### 🕸️ Knowledge Graph\nLihat visualisasi interaktif hubungan antara minat kamu, keyword, dan mata kuliah yang direkomendasikan.")

with col3:
    st.warning("### 📊 Perbandingan Algoritma\nBandingkan hasil ranking antara **TF-IDF** (keyword matching) vs **IndoBERT** (semantic similarity) untuk memahami perbedaan keduanya.")

st.divider()
st.markdown("""
**Cara pakai:**
1. Buka halaman **Rekomendasi** di sidebar kiri
2. Isi semester, minat, dan preferensi kamu
3. Klik **Cari Rekomendasi**
4. Explore hasil di halaman Knowledge Graph dan Perbandingan Algoritma

> 💡 Input boleh pakai bahasa informal — "pgn ambil ml", "pacd", "stbi" semua diterima.
""")
