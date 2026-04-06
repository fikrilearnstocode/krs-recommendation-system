# pages/2_Knowledge_Graph.py
import streamlit as st
import streamlit.components.v1 as components
from core.knowledge_graph import build_graph, render_graph

st.set_page_config(page_title="Knowledge Graph", page_icon="🕸️", layout="wide")
st.title("🕸️ Knowledge Graph")

if "results" not in st.session_state or st.session_state["results"].empty:
    st.info("Jalankan rekomendasi di halaman **Rekomendasi** terlebih dahulu.")
    st.stop()

results = st.session_state["results"]
minat = st.session_state.get("minat", "")

# ── Controls ──────────────────────────────────────────────────────────────────

col1, col2 = st.columns([2, 1])
with col1:
    show_all = st.toggle("Tampilkan semua matkul (termasuk skor rendah)", value=False)
with col2:
    user_label = st.text_input("Nama kamu (opsional)", value="Kamu", max_chars=30)

score_threshold = 0.0 if show_all else 0.1

# ── Build & render graph ──────────────────────────────────────────────────────

with st.spinner("Membangun knowledge graph..."):
    G = build_graph(results, minat, user_label=user_label, score_threshold=score_threshold)
    html_content = render_graph(G, height="580px")

# Metrics
col1, col2, col3 = st.columns(3)
col1.metric("Total Node", G.number_of_nodes())
col2.metric("Total Edge", G.number_of_edges())
col3.metric("Matkul Ditampilkan", len(results[results["final_score"] >= score_threshold]))

st.divider()

# Render
components.html(html_content, height=600, scrolling=False)

# Legend
st.divider()
st.markdown("""
**Legenda:**
🔵 Node biru besar = Kamu (mahasiswa) &nbsp;|&nbsp;
🔴 Node merah = Keyword minat &nbsp;|&nbsp;
🟢 Hijau = Wajib &nbsp;|&nbsp;
🔵 Biru muda = Peminatan &nbsp;|&nbsp;
🟡 Kuning = Pilihan
""")
