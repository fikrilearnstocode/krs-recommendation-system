# core/text_utils.py
# Extracted and cleaned from rekomendasi_logic.py

kamus_alay = {
    "gk": "tidak", "ga": "tidak", "gak": "tidak", "nggak": "tidak",
    "pgn": "ingin", "pengen": "ingin", "mau": "ingin",
    "tp": "tapi", "yg": "yang", "utk": "untuk", "dgn": "dengan",
    "ai": "kecerdasan buatan",
    "datascience": "data science", "ds": "data science",
    "ml": "machine learning",
    "kosong": "libur", "free": "libur", "nganggur": "libur",
    "padet": "padat", "full": "padat",
    "numpuk": "padat", "rapel": "padat", "efisien": "padat",
}

kamus_singkatan = {
    "pacd": "pengolahan dan analisis citra digital",
    "pcd": "pengolahan dan analisis citra digital",
    "kdis": "kecerdasan digital dan informatika sosial",
    "stbi": "sistem temu balik informasi",
    "pka": "prinsip kecerdasan artifisial",
    "kkpm": "kecerdasan komputasional",
    "rfpp": "rekayasa fitur",
    "jkl": "jaringan komputer lanjut",
    "pabd": "platform dan arsitektur big data",
    "visdat": "visualisasi data",
    "dwbi": "data warehouse",
    "dw": "data warehouse",
    "kaks": "komputasi awan",
    "metopen": "metodologi riset",
}


def normalize_text(text: str) -> str:
    """Normalisasi teks: lowercase + ganti slang/singkatan ke bentuk formal."""
    if not text:
        return ""
    words = text.lower().strip().split()
    result = []
    for word in words:
        word = kamus_singkatan.get(word, word)
        word = kamus_alay.get(word, word)
        result.append(word)
    return " ".join(result)
