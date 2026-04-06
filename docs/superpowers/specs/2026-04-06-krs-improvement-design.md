# KRS Recommendation System — Full Upgrade Design

**Date:** 2026-04-06
**Course:** PSTBI (Pencarian Semantik dan Temu Balik Informasi)

---

## Context

The existing KRS system is a Flask web app using TF-IDF + cosine similarity to recommend courses based on student interest. It has Indonesian text normalization, schedule conflict detection, and a separate Knowledge Graph visualization (Streamlit + pyvis) that was never integrated into the main app. The goal is a full upgrade: modern UI via Streamlit, IndoBERT semantic embeddings, hybrid scoring, and KG integration — all in one cohesive app impressive enough for a class presentation.

---

## Architecture

### Stack
- **Frontend + Backend:** Streamlit (multi-page)
- **Semantic Model:** `sentence-transformers` with `paraphrase-multilingual-MiniLM-L12-v2` (lightweight, supports Bahasa Indonesia well)
- **Classic IR:** TF-IDF via scikit-learn (existing)
- **Graph:** NetworkX + pyvis (existing, from Knowledge Graph folder)
- **Data:** `Data Matkul Fix.xlsx` (unchanged)

### File Structure
```
Tugas Kelompok Rekomendasi/
├── Home.py                          ← Streamlit entry point (landing page)
├── pages/
│   ├── 1_Rekomendasi.py             ← Main recommendation page
│   ├── 2_Knowledge_Graph.py         ← Interactive KG visualization
│   └── 3_Perbandingan_Algoritma.py  ← TF-IDF vs IndoBERT comparison
├── core/
│   ├── text_utils.py                ← kamus_alay + kamus_singkatan (reused from rekomendasi_logic.py)
│   ├── recommendation.py            ← Hybrid scoring logic
│   └── knowledge_graph.py           ← Graph builder + pyvis renderer
├── Data Matkul Fix.xlsx
└── requirements.txt
```

Old Flask files (`app.py`, `templates/`, `static/`) can be left in place or deleted — they won't conflict.

---

## Core Logic: Hybrid Recommendation (`core/recommendation.py`)

### Data Loading
- Load `Data Matkul Fix.xlsx` with pandas (same as existing)
- Extract category (R251/R242/R250) via regex from `kelas` column
- Parse schedule strings with existing `pecah_jadwal()` logic (reuse from `rekomendasi_logic.py`)

### Scoring
Two scores computed independently, then combined:

```
final_score = α × indobert_sim + (1 - α) × tfidf_sim
```

- `α` is user-controlled via slider (default 0.7 — weights IndoBERT more)
- `tfidf_sim`: cosine similarity between user interest vector and `nama_matkul + keywords` (existing logic)
- `indobert_sim`: cosine similarity between IndoBERT embeddings of user interest and each course's `nama_matkul + keywords`

### IndoBERT Embeddings
- Model: `paraphrase-multilingual-MiniLM-L12-v2` via `sentence-transformers`
- Course embeddings computed once at startup and cached with `@st.cache_resource`
- User interest encoded on each query (fast, ~50ms)

### Filtering & Conflict Detection
- Reuse `cek_bentrok()` and `tandai_bentrok()` from `rekomendasi_logic.py` unchanged
- Avoid topics: set score to -1 (same as existing)
- History filter: exclude matched course names from Semester 2 pool

### Text Normalization
- Reuse `kamus_alay` and `kamus_singkatan` dicts verbatim from `rekomendasi_logic.py`
- Extract into `core/text_utils.py` as `normalize_text(text: str) -> str`

---

## Page 1: Rekomendasi (`pages/1_Rekomendasi.py`)

### Sidebar Inputs
- `st.selectbox` — Semester (1 / 2)
- `st.text_area` — Minat (free text, accepts slang/abbreviations)
- `st.text_area` — Riwayat matkul (shown only for Semester 2)
- `st.text_input` — Topik yang dihindari
- `st.slider` — Bobot IndoBERT (α): 0.0–1.0, default 0.7
- `st.button` — "Cari Rekomendasi"

### Main Area Output
Results displayed as **cards** using `st.container()` + columns, one card per course:
- Course name (bold) + code + schedule
- Badge: `WAJIB` (green) / `PEMINATAN` (blue) / `PILIHAN` (gray)
- `st.progress(score)` — relevance bar
- `st.warning("⚠️ JADWAL BENTROK")` if conflict detected
- Sorted by `final_score` descending

Session state: store last inputs so Perbandingan page can read them without re-entering.

---

## Page 2: Knowledge Graph (`pages/2_Knowledge_Graph.py`)

### Graph Construction (`core/knowledge_graph.py`)
Built dynamically from current user input (not from `data_mahasiswa.json`):
- **Mahasiswa node** (blue, large) — labeled "Kamu" or optional name input
- **Keyword nodes** (red) — split from user's minat input after normalization
- **Mata Kuliah nodes** (yellow) — all recommended courses (top N)
- **Edges:** Mahasiswa → Keyword (labeled "Minat"), Keyword → Matkul (if keyword appears in course keywords)

Reuse pyvis `Network` setup from `Knowledge Graph/app.py`.

### Streamlit Rendering
- Render pyvis to temp HTML file, embed via `st.components.v1.html(html_content, height=600)`
- Toggle: "Tampilkan semua matkul" vs "Hanya matkul relevan (score > 0.3)"
- Show node count + edge count as `st.metric`

---

## Page 3: Perbandingan Algoritma (`pages/3_Perbandingan_Algoritma.py`)

### Input
- Read from `st.session_state` (populated by Rekomendasi page)
- If session empty: show prompt to run Rekomendasi first

### Display
Side-by-side columns:
- Left: TF-IDF ranking (course name + score)
- Right: IndoBERT ranking (course name + score)

Highlight rows where rank differs by more than 2 positions between the two algorithms — shown as an "insight" callout explaining why semantic search diverges from keyword matching.

Short explanation section below the table:
- TF-IDF: exact term matching, fast, interpretable
- IndoBERT: understands synonyms & context in Bahasa Indonesia

---

## Home Page (`Home.py`)

Simple landing page:
- App title + short description
- Navigation instructions
- `st.info` card explaining the 3 available pages

---

## Dependencies (`requirements.txt`)

```
streamlit
pandas
openpyxl
scikit-learn
sentence-transformers
networkx
pyvis
```

---

## Verification

1. `streamlit run Home.py` — app starts, shows landing page
2. Navigate to Rekomendasi → input "data science", semester 1 → cards appear with progress bars and correct badges
3. Navigate to Knowledge Graph → graph renders with student, keyword, and course nodes connected
4. Navigate to Perbandingan → side-by-side table shows TF-IDF vs IndoBERT ranking differences
5. Test slang input: "pgn ambil ml" → normalized correctly → recommendations match machine learning courses
6. Test conflict: two overlapping courses → ⚠️ BENTROK badge appears on one
