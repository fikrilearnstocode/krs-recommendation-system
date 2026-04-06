# pages/3_Perbandingan_Algoritma.py
import streamlit as st
import pandas as pd

st.set_page_config(page_title="Perbandingan Algoritma", page_icon="📊", layout="wide")
st.title("📊 Perbandingan Algoritma: TF-IDF vs IndoBERT")

if "results" not in st.session_state or st.session_state["results"].empty:
    st.info("Jalankan rekomendasi di halaman **Rekomendasi** terlebih dahulu.")
    st.stop()

results = st.session_state["results"].copy()
alpha = st.session_state.get("alpha", 0.7)

# ── Build ranking tables ───────────────────────────────────────────────────────

tfidf_ranked = (
    results[["nama_matkul", "kode", "tfidf_score", "status"]]
    .sort_values("tfidf_score", ascending=False)
    .reset_index(drop=True)
)
tfidf_ranked.index += 1
tfidf_ranked.columns = ["Mata Kuliah", "Kode", "Skor TF-IDF", "Status"]

indobert_ranked = (
    results[["nama_matkul", "kode", "indobert_score", "status"]]
    .sort_values("indobert_score", ascending=False)
    .reset_index(drop=True)
)
indobert_ranked.index += 1
indobert_ranked.columns = ["Mata Kuliah", "Kode", "Skor IndoBERT", "Status"]

# ── Find rank differences ─────────────────────────────────────────────────────

tfidf_ranks = {row["Kode"]: i + 1 for i, row in tfidf_ranked.iterrows()}
indobert_ranks = {row["Kode"]: i + 1 for i, row in indobert_ranked.iterrows()}

insights = []
for kode in tfidf_ranks:
    diff = abs(tfidf_ranks[kode] - indobert_ranks.get(kode, len(tfidf_ranks)))
    if diff >= 2:
        nama = results[results["kode"] == kode]["nama_matkul"].values[0]
        insights.append({
            "Mata Kuliah": nama,
            "Rank TF-IDF": tfidf_ranks[kode],
            "Rank IndoBERT": indobert_ranks.get(kode, "-"),
            "Selisih Rank": diff,
        })

# ── Display ────────────────────────────────────────────────────────────────────

st.markdown(f"**Bobot saat ini:** IndoBERT `{alpha:.0%}` · TF-IDF `{1-alpha:.0%}`")
st.divider()

col1, col2 = st.columns(2)

with col1:
    st.subheader("📝 TF-IDF Ranking")
    st.caption("Keyword-based exact matching")
    st.dataframe(
        tfidf_ranked.style.format({"Skor TF-IDF": "{:.3f}"}),
        use_container_width=True,
    )

with col2:
    st.subheader("🧠 IndoBERT Ranking")
    st.caption("Semantic similarity — ngerti konteks & sinonim Bahasa Indonesia")
    st.dataframe(
        indobert_ranked.style.format({"Skor IndoBERT": "{:.3f}"}),
        use_container_width=True,
    )

# ── Insights ───────────────────────────────────────────────────────────────────

st.divider()
st.subheader("🔍 Insight: Perbedaan Ranking")

if insights:
    df_insights = pd.DataFrame(insights).sort_values("Selisih Rank", ascending=False)
    st.dataframe(df_insights, use_container_width=True)
    st.info(
        "Matkul di atas punya ranking yang berbeda signifikan antara dua algoritma. "
        "Ini terjadi karena TF-IDF mencocokkan kata secara literal, "
        "sedangkan IndoBERT memahami makna dan konteks — termasuk sinonim dan frasa yang mirip secara semantik."
    )
else:
    st.success("Kedua algoritma menghasilkan ranking yang hampir sama untuk input ini.")

# ── Explanation ────────────────────────────────────────────────────────────────

st.divider()
with st.expander("📖 Penjelasan singkat kedua algoritma"):
    st.markdown("""
    **TF-IDF (Term Frequency–Inverse Document Frequency)**
    - Menghitung seberapa sering sebuah kata muncul di suatu dokumen vs seluruh korpus
    - Cocok untuk: exact keyword matching, cepat, mudah diinterpretasi
    - Kelemahan: tidak mengerti sinonim atau konteks (misalnya "belajar mesin" ≠ "machine learning" di TF-IDF)

    **IndoBERT / Multilingual Sentence Transformer**
    - Mengubah teks menjadi vektor embedding yang merepresentasikan *makna* semantik
    - Dilatih pada data Bahasa Indonesia + banyak bahasa lain
    - Cocok untuk: semantic search, memahami sinonim, frasa informal
    - Kelemahan: butuh lebih banyak memori dan waktu komputasi
    """)
