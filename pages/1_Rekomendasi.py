# pages/1_Rekomendasi.py
import streamlit as st
from sentence_transformers import SentenceTransformer
from core.recommendation import load_data, get_recommendations

st.set_page_config(page_title="Rekomendasi KRS", page_icon="🎯", layout="wide")

# ── Cache expensive resources ─────────────────────────────────────────────────

@st.cache_resource(show_spinner="Memuat model IndoBERT...")
def get_model():
    return SentenceTransformer("paraphrase-multilingual-MiniLM-L12-v2")

@st.cache_data(show_spinner="Memuat data matkul...")
def get_df():
    return load_data()

# ── Sidebar inputs ────────────────────────────────────────────────────────────

st.title("🎯 Rekomendasi Mata Kuliah")

with st.sidebar:
    st.header("⚙️ Preferensi Kamu")
    semester = st.selectbox("Semester", [1, 2])
    minat = st.text_area(
        "Minat / Topik yang ingin dipelajari",
        placeholder="Contoh: pgn ambil ml, data science, nlp",
        help="Boleh pakai bahasa informal, singkatan, atau slang.",
    )
    riwayat = ""
    if semester == 2:
        riwayat = st.text_area(
            "Riwayat matkul yang sudah diambil",
            placeholder="Contoh: pacd, pka, rfpp",
            help="Pisahkan dengan koma.",
        )
    hindari = st.text_input(
        "Topik yang ingin dihindari",
        placeholder="Contoh: software engineering",
    )
    alpha = st.slider(
        "Bobot IndoBERT vs TF-IDF",
        min_value=0.0, max_value=1.0, value=0.7, step=0.1,
        help="1.0 = full IndoBERT, 0.0 = full TF-IDF",
    )
    search_btn = st.button("🔍 Cari Rekomendasi", use_container_width=True, type="primary")

# ── Main area ─────────────────────────────────────────────────────────────────

if search_btn:
    if not minat.strip():
        st.warning("Isi dulu minat kamu di sidebar.")
    else:
        model = get_model()
        df = get_df()

        with st.spinner("Menghitung rekomendasi..."):
            results = get_recommendations(semester, minat, riwayat, hindari, alpha, df, model)

        # Save to session state for other pages
        st.session_state["results"] = results
        st.session_state["minat"] = minat
        st.session_state["semester"] = semester
        st.session_state["alpha"] = alpha

        if results.empty:
            st.error("Tidak ada rekomendasi yang ditemukan.")
        else:
            st.success(f"Ditemukan **{len(results)}** mata kuliah")
            st.divider()

            # Badge colors
            STATUS_COLOR = {"WAJIB": "🟢", "PEMINATAN": "🔵", "PILIHAN": "🟡"}

            for _, row in results.iterrows():
                score = max(row["final_score"], 0)
                is_bentrok = row.get("is_bentrok", False)

                with st.container(border=True):
                    col1, col2 = st.columns([3, 1])
                    with col1:
                        emoji = STATUS_COLOR.get(row["status"], "⚪")
                        st.markdown(f"**{emoji} {row['nama_matkul']}**")
                        st.caption(f"`{row['kode']}` · {row.get('jadwal_full', '-')}")
                        if is_bentrok:
                            st.warning("⚠️ Jadwal bentrok dengan matkul wajib/peminatan")
                    with col2:
                        st.metric("Relevansi", f"{score:.0%}")
                        st.progress(float(score))
                        st.caption(f"Badge: **{row['status']}**")
else:
    st.info("Isi preferensi di sidebar dan klik **Cari Rekomendasi** untuk memulai.")
