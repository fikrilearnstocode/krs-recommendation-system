# core/recommendation.py
import re
import pandas as pd
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sentence_transformers import SentenceTransformer
from core.text_utils import normalize_text, kamus_singkatan

# ── Schedule parsing (reused from rekomendasi_logic.py) ──────────────────────

_MAP_HARI = {
    "senin": "senin", "selasa": "selasa", "rabu": "rabu",
    "kamis": "kamis", "jumat": "jumat", "jum'at": "jumat",
    "sabtu": "sabtu", "minggu": "minggu",
}

def pecah_jadwal(teks):
    try:
        parts = str(teks).strip().split()
        if len(parts) < 2:
            return None, 0, 0
        hari = _MAP_HARI.get(parts[0].lower(), parts[0].lower())
        jam = parts[-1]
        if "-" not in jam:
            return hari, 0, 0
        jam_mulai, jam_selesai = jam.split("-")
        def to_float(x):
            h, m = x.strip().split(":")
            return int(h) + int(m) / 60
        return hari, to_float(jam_mulai), to_float(jam_selesai)
    except Exception:
        return None, 0, 0


# ── Conflict detection (reused from rekomendasi_logic.py) ────────────────────

def cek_bentrok(j1, j2):
    hari1, s1, e1 = j1
    hari2, s2, e2 = j2
    if hari1 != hari2:
        return False
    return (s1 < e2) and (s2 < e1)


def tandai_bentrok(df_kandidat, daftar_diambil):
    hasil = []
    for _, row in df_kandidat.iterrows():
        j1 = (row["hari"], row["jam_mulai"], row["jam_selesai"])
        bentrok = any(
            cek_bentrok(j1, (mk["hari"], mk["jam_mulai"], mk["jam_selesai"]))
            for mk in daftar_diambil
        )
        hasil.append(bentrok)
    return hasil


# ── Data loading ─────────────────────────────────────────────────────────────

def load_data(filepath="data/data_mata_kuliah.json") -> pd.DataFrame:
    import json
    with open(filepath, encoding="utf-8") as f:
        records = json.load(f)
    df = pd.DataFrame(records)
    # keywords_nodes is a list — join into single string for TF-IDF
    df["keywords_clean"] = df["keywords_nodes"].apply(lambda kws: " ".join(kws) if isinstance(kws, list) else "")
    df["data_gabungan"] = (df["nama_matkul"] + " " + df["keywords_clean"]).str.lower()
    # kelas in JSON is plain "R251", not "(R251)" — no regex needed
    df["kategori_kurikulum"] = df["kelas"].str.strip()
    df[["hari", "jam_mulai", "jam_selesai"]] = df["jadwal_full"].apply(
        lambda x: pd.Series(pecah_jadwal(x))
    )
    return df


# ── Scoring ───────────────────────────────────────────────────────────────────

def get_tfidf_scores(df: pd.DataFrame, minat_norm: str) -> np.ndarray:
    corpus = df["data_gabungan"].tolist()
    vectorizer = TfidfVectorizer()
    tfidf_matrix = vectorizer.fit_transform(corpus + [minat_norm])
    user_vec = tfidf_matrix[-1]
    course_vecs = tfidf_matrix[:-1]
    return cosine_similarity(user_vec, course_vecs).flatten()


def get_indobert_scores(
    df: pd.DataFrame, minat_norm: str, model: SentenceTransformer
) -> np.ndarray:
    course_embeddings = model.encode(df["data_gabungan"].tolist())
    user_embedding = model.encode([minat_norm])
    return cosine_similarity(user_embedding, course_embeddings).flatten()


# ── Main recommendation function ─────────────────────────────────────────────

def get_recommendations(
    semester: int,
    minat: str,
    riwayat: str,
    hindari: str,
    alpha: float,
    df: pd.DataFrame,
    model: SentenceTransformer,
) -> pd.DataFrame:
    """
    Returns DataFrame sorted by final_score descending.
    Columns added: status, tfidf_score, indobert_score, final_score, is_bentrok
    """
    minat_norm = normalize_text(minat)
    hindari_norm = normalize_text(hindari)

    # Filter history (semester 2)
    drop_idx = []
    if semester == 2 and riwayat:
        for item in riwayat.lower().split(","):
            item_norm = normalize_text(item.strip())
            matched = df[
                df["kode"].str.lower().str.contains(item_norm, na=False) |
                df["nama_matkul"].str.lower().str.contains(item_norm, na=False)
            ]
            drop_idx.extend(matched.index.tolist())

    df_active = df.drop(index=drop_idx).copy()

    # Split by category
    if semester == 1:
        wajib = df_active[df_active["kategori_kurikulum"] == "R251"].copy()
        wajib["status"] = "WAJIB"
        pilihan = df_active[df_active["kategori_kurikulum"] == "R250"].copy()
        pilihan["status"] = "PILIHAN"
    else:
        wajib = df_active[df_active["kategori_kurikulum"] == "R242"].copy()
        wajib["status"] = "PEMINATAN"
        pilihan = df_active[df_active["kategori_kurikulum"] == "R250"].copy()
        pilihan["status"] = "PILIHAN"

    # Score all candidates
    candidates = pd.concat([wajib, pilihan]).reset_index(drop=True)
    if candidates.empty:
        return candidates

    tfidf_scores = get_tfidf_scores(candidates, minat_norm)
    indobert_scores = get_indobert_scores(candidates, minat_norm, model)
    candidates["tfidf_score"] = tfidf_scores
    candidates["indobert_score"] = indobert_scores
    candidates["final_score"] = alpha * indobert_scores + (1 - alpha) * tfidf_scores

    # Penalti topik dihindari
    if hindari_norm:
        mask = candidates["data_gabungan"].str.contains(
            hindari_norm.split()[0], na=False
        )
        candidates.loc[mask, "final_score"] = -1.0

    # Conflict detection
    if semester == 1:
        ref = candidates[candidates["status"] == "WAJIB"].to_dict("records")
        pilihan_mask = candidates["status"] == "PILIHAN"
        bentrok_list = tandai_bentrok(candidates[pilihan_mask], ref)
        candidates.loc[pilihan_mask, "is_bentrok"] = bentrok_list
        candidates.loc[~pilihan_mask, "is_bentrok"] = False
    else:
        top3 = (
            candidates[candidates["status"] == "PEMINATAN"]
            .sort_values("final_score", ascending=False)
            .head(3)
            .to_dict("records")
        )
        pilihan_mask = candidates["status"] == "PILIHAN"
        bentrok_list = tandai_bentrok(candidates[pilihan_mask], top3)
        candidates.loc[pilihan_mask, "is_bentrok"] = bentrok_list
        candidates.loc[~pilihan_mask, "is_bentrok"] = False

    return candidates.sort_values("final_score", ascending=False).reset_index(drop=True)
