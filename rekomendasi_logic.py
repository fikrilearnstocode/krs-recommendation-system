import re
import pandas as pd
import itertools
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# ===========================
# 1. KAMUS NORMALISASI TEKS
# ===========================

kamus_alay = {
    "gk": "tidak", "ga": "tidak", "gak": "tidak", "nggak": "tidak",
    "pgn": "ingin", "pengen": "ingin", "mau": "ingin",
    "tp": "tapi", "yg": "yang", "utk": "untuk", "dgn": "dengan",
    "ai": "kecerdasan buatan",
    "datascience": "data science", "ds": "data science", "ml": "machine learning",
    "kosong": "libur", "free": "libur", "nganggur": "libur",
    "padet": "padat", "padat": "padat", "full": "padat",
    "numpuk": "padat", "rapel": "padat", "efisien": "padat"
}

kamus_singkatan = {
    "pacd": "pengolahan dan analisis citra digital", "pcd": "pengolahan dan analisis citra digital",
    "kdis": "kecerdasan digital dan informatika sosial", "stbi": "sistem temu balik informasi",
    "pka": "prinsip kecerdasan artifisial", "kkpm": "kecerdasan komputasional",
    "rfpp": "rekayasa fitur", "jkl": "jaringan komputer lanjut",
    "pabd": "platform dan arsitektur big data", "visdat": "visualisasi data",
    "dwbi": "data warehouse", "dw": "data warehouse",
    "kaks": "komputasi awan", "metopen": "metodologi riset"
}

def normalisasi_chat(teks):
    teks = teks.lower().split()
    hasil = []
    for kata in teks:
        if kata in kamus_alay:
            hasil.append(kamus_alay[kata])
        elif kata in kamus_singkatan:
            hasil.append(kamus_singkatan[kata])
        else:
            hasil.append(kata)
    return " ".join(hasil)

# ===========================
# 2. NORMALISASI JADWAL
# ===========================

map_hari = {
    "senin": "senin",
    "selasa": "selasa",
    "rabu": "rabu",
    "kamis": "kamis",
    "jumat": "jumat",
    "jum'at": "jumat",
    "sabtu": "sabtu",
    "minggu": "minggu"
}

def pecah_jadwal(teks):
    """
    Parser jadwal yang kuat untuk format:
    'Senin 07:30-10:00'
    """
    try:
        teks = teks.strip()
        parts = teks.split()

        # minimal harus ada hari + jam
        if len(parts) < 2:
            return None, 0, 0

        hari = parts[0].lower().strip()
        hari = map_hari.get(hari, hari)

        jam = parts[-1].strip()
        if "-" not in jam:
            return hari, 0, 0

        jam_mulai, jam_selesai = jam.split("-")

        def to_float(x):
            x = x.strip()
            h, m = x.split(":")
            return int(h) + int(m)/60

        jm = to_float(jam_mulai)
        js = to_float(jam_selesai)

        return hari, jm, js

    except:
        # fallback aman
        return None, 0, 0


def ekstrak_kategori(teks):
    m = re.search(r'\((R\d+)\)', str(teks))
    return m.group(1) if m else None


# ===========================
# 3. LOAD DATA EXCEL
# ===========================

try:
    df_master = pd.read_excel("Data Matkul Fix.xlsx")

    df_master["keywords_clean"] = df_master["keywords"].str.replace("|", " ", regex=False)
    df_master["data_gabungan"] = df_master["nama_matkul"] + " " + df_master["keywords_clean"]
    df_master["kategori_kurikulum"] = df_master["kelas"].apply(ekstrak_kategori)

    df_master[["hari", "jam_mulai", "jam_selesai"]] = df_master["jadwal_full"].apply(
        lambda x: pd.Series(pecah_jadwal(x))
    )

    tfidf = TfidfVectorizer()
    tfidf_matrix = tfidf.fit_transform(df_master["data_gabungan"])

except Exception as e:
    print("❌ ERROR LOAD DATA:", e)
    df_master = pd.DataFrame()


# ===========================
# 4. CEK BENTROK
# ===========================

def cek_bentrok(j1, j2):
    hari1, s1, e1 = j1
    hari2, s2, e2 = j2
    if hari1 != hari2:
        return False
    return (s1 < e2) and (s2 < e1)

def tandai_bentrok(df_kandidat, daftar_diambil):
    hasil = []
    for _, row in df_kandidat.iterrows():
        jad1 = [row['hari'], row['jam_mulai'], row['jam_selesai']]
        bentrok = False
        for mk in daftar_diambil:
            jad2 = [mk['hari'], mk['jam_mulai'], mk['jam_selesai']]
            if cek_bentrok(jad1, jad2):
                bentrok = True
                break
        hasil.append(bentrok)
    return hasil


# ===========================
# 5. LOGIKA REKOMENDASI UTAMA
# ===========================

def get_rekomendasi(semester, raw_history, raw_minat, raw_hindari):

    if df_master.empty:
        return [{"error": "Data tidak ditemukan"}]

    # proses history (hanya semester 2)
    list_history_index = []
    if semester == 2 and raw_history:
        for item in raw_history.lower().split(","):
            item = item.strip()
            if not item: continue

            if item in kamus_singkatan:
                item = kamus_singkatan[item]

            found = df_master[
                df_master["kode"].str.lower().str.contains(item) |
                df_master["nama_matkul"].str.lower().str.contains(item)
            ]
            if not found.empty:
                list_history_index.extend(found.index.tolist())

    df_active = df_master.drop(list_history_index).copy()

    # normalisasi input user
    minat = normalisasi_chat(raw_minat)
    hindari = normalisasi_chat(raw_hindari)

    # deteksi mode jadwal padat
    trigger = ["padat", "libur", "efisien", "full", "numpuk", "hari"]
    mode_jadwal = any(t in minat for t in trigger)

    # TF-IDF skor
    minat_vec = tfidf.transform([minat])
    skor = cosine_similarity(minat_vec, tfidf_matrix).flatten()
    df_active["score"] = skor[df_active.index]

    # hindari penalti
    if hindari:
        for idx, row in df_active.iterrows():
            for word in hindari.split():
                if word in row["data_gabungan"].lower():
                    df_active.loc[idx, "score"] = -1

    # SEMESTER 1
    if semester == 1:
        wajib = df_active[df_active["kategori_kurikulum"] == "R251"].copy()
        wajib["status"] = "WAJIB"

        pilihan = df_active[df_active["kategori_kurikulum"] == "R250"].sort_values("score", ascending=False).copy()
        pilihan["status"] = "PILIHAN"

        pilihan["is_bentrok"] = tandai_bentrok(pilihan, wajib.to_dict("records"))

        final = pd.concat([wajib, pilihan])

    # SEMESTER 2
    else:
        peminatan = df_active[df_active["kategori_kurikulum"] == "R242"].sort_values("score", ascending=False).copy()
        peminatan["status"] = "PEMINATAN"
        peminatan["is_bentrok"] = False

        pilihan = df_active[df_active["kategori_kurikulum"] == "R250"].sort_values("score", ascending=False).copy()
        pilihan["status"] = "PILIHAN"

        # ambil top 3 peminatan untuk dicek bentrok
        top3 = peminatan.head(3).to_dict("records")
        pilihan["is_bentrok"] = tandai_bentrok(pilihan, top3)

        final = pd.concat([peminatan, pilihan])

    final = final.sort_values("score", ascending=False)
    return final.to_dict("records")
