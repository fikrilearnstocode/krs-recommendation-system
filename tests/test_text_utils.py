from core.text_utils import normalize_text

def test_normalize_alay_basic():
    assert normalize_text("gk mau ml") == "tidak ingin machine learning"

def test_normalize_singkatan():
    assert normalize_text("pacd") == "pengolahan dan analisis citra digital"

def test_normalize_mixed():
    assert normalize_text("pgn ambil stbi") == "ingin ambil sistem temu balik informasi"

def test_normalize_lowercase():
    assert normalize_text("Data Science") == "data science"

def test_normalize_empty():
    assert normalize_text("") == ""
