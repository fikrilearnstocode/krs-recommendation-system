import pandas as pd
import pytest
from core.recommendation import (
    pecah_jadwal,
    cek_bentrok,
    tandai_bentrok,
    load_data,
)

def test_pecah_jadwal_valid():
    hari, mulai, selesai = pecah_jadwal("Senin 07:30-10:00")
    assert hari == "senin"
    assert abs(mulai - 7.5) < 0.01
    assert abs(selesai - 10.0) < 0.01

def test_pecah_jadwal_invalid():
    hari, mulai, selesai = pecah_jadwal("tidak valid")
    assert mulai == 0
    assert selesai == 0

def test_cek_bentrok_same_day_overlap():
    j1 = ("senin", 7.5, 10.0)
    j2 = ("senin", 9.0, 11.5)
    assert cek_bentrok(j1, j2) is True

def test_cek_bentrok_different_day():
    j1 = ("senin", 7.5, 10.0)
    j2 = ("selasa", 7.5, 10.0)
    assert cek_bentrok(j1, j2) is False

def test_cek_bentrok_same_day_no_overlap():
    j1 = ("senin", 7.5, 10.0)
    j2 = ("senin", 10.5, 13.0)
    assert cek_bentrok(j1, j2) is False

def test_load_data_returns_dataframe():
    df = load_data()
    assert isinstance(df, pd.DataFrame)
    assert "nama_matkul" in df.columns
    assert "kategori_kurikulum" in df.columns
    assert "data_gabungan" in df.columns
