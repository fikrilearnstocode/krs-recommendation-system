# KRS Recommendation System

A course enrollment recommendation system for Master's-level Computer Science students at Universitas Gadjah Mada (UGM). Built using Knowledge Graph modeling and NLP-based similarity to match student interests with the most relevant courses.

## Features

- **Course Recommendation** — Input your interests and get ranked course suggestions
- **Knowledge Graph Visualization** — Interactive graph showing relationships between student interests, keywords, and courses
- **Algorithm Comparison** — Side-by-side comparison of TF-IDF vs IndoBERT similarity scores
- **Schedule Conflict Detection** — Automatically flags courses with overlapping schedules
- **Multi-semester Support** — Handles both Semester 1 (mandatory + elective) and Semester 2 (specialization + elective)

## Tech Stack

- **Frontend:** Streamlit
- **NLP:** TF-IDF (scikit-learn) + IndoBERT (sentence-transformers)
- **Knowledge Graph:** NetworkX + PyVis
- **Data:** JSON-based course catalog

## How It Works

1. Student inputs their interests, semester, and previously taken courses
2. System normalizes input text and extracts keywords
3. Two similarity scores are computed:
   - **TF-IDF** — keyword frequency-based similarity
   - **IndoBERT** — semantic similarity using Indonesian BERT embeddings
4. Final score = `α × IndoBERT + (1-α) × TF-IDF` (α adjustable by user)
5. Results ranked by final score with schedule conflict detection

## Installation

```bash
pip install -r requirements.txt
```

## Usage

```bash
streamlit run Home.py
```

## Project Structure

```
├── Home.py                    # Main Streamlit app entry point
├── pages/
│   ├── 1_Rekomendasi.py       # Course recommendation page
│   ├── 2_Knowledge_Graph.py   # Knowledge graph visualization
│   └── 3_Perbandingan_Algoritma.py  # TF-IDF vs IndoBERT comparison
├── core/
│   ├── recommendation.py      # Scoring & recommendation logic
│   ├── knowledge_graph.py     # Graph building & rendering
│   └── text_utils.py          # Text normalization utilities
├── data/
│   └── data_mata_kuliah.json  # Course catalog
├── tests/                     # Unit tests
└── requirements.txt
```

---

*Academic project — Sistem Temu Balik Informasi, Universitas Gadjah Mada*
