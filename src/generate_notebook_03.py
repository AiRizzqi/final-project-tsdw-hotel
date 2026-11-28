import json

def create_notebook_03():
    cells = []

    def md(text):
        cells.append({
            "cell_type": "markdown",
            "metadata": {},
            "source": [line + "\n" for line in text.strip().split("\n")]
        })

    def code(text):
        cells.append({
            "cell_type": "code",
            "execution_count": None,
            "metadata": {},
            "outputs": [],
            "source": [line + "\n" for line in text.strip().split("\n")]
        })

    # Header
    md("""# Final Project — Teknik Sampling & Data Wrangling (TSDW)
## Task C: Data Cleaning, Transformation, & Sensitivity Analysis
**Program Studi:** S1 Sains Data, Institut Teknologi Sepuluh Nopember (ITS)  
**Dataset:** Hotel Bookings Demand Dataset (H1 & H2)  
**Porsi Tugas:** 
- **Anggota 1 (12.5%):** C1 (Eksperimen Strategi Missing Data) & C2 (Pembersihan, Standardisasi, Tipe Data, Eliminasi Nilai Cacat Domain) -> `src/cleaning.py`.
- **Anggota 2 (12.5%):** C3 (Transformasi 4 Operasi Fitur & Waktu), C4 (Integrasi H1+H2 & Tabel Turunan), C5 (Sensitivity Analysis Keputusan Preprocessing) -> `src/transformation.py`.
---""")

    # 1. Pipeline Architecture
    md("""### 1. Arsitektur Pipeline Preprocessing
Pipeline dibangun secara modular pada folder `src/` untuk menjamin reproduktibilitas penuh:
- `src/cleaning.py`: Modul pembersihan data mentah, imputasi terjustifikasi, dan penanganan nilai invalid.
- `src/transformation.py`: Modul integrasi multi-tabel, feature engineering, dan eksperimen sensitivitas.

Pada notebook ini, kita akan mengeksekusi pipeline end-to-end dan memverifikasi setiap tahapannya.""")

    # Code: Setup
    code("""import sys
import os
import pandas as pd
import numpy as np

# Menambahkan folder src ke path agar modul dapat diimpor
sys.path.insert(0, os.path.abspath('../src'))

from cleaning import (
    strip_whitespace_and_nulls,
    compare_missing_country_strategies,
    handle_missing_values,
    standardize_categories,
    treat_invalid_and_outliers,
    convert_dtypes,
    clean_dataset
)

from transformation import (
    integrate_h1_and_h2,
    apply_feature_engineering,
    build_derived_summary_table,
    run_sensitivity_analysis
)

print("Modul src/cleaning.py dan src/transformation.py berhasil diimpor!")""")

    # 2. Task C4: Integrasi Data (Anggota 2)
    md("""### 2. Task C4: Integrasi Data H1 (Resort) dan H2 (City) (Lead: Anggota 2)
Dua tabel terpisah (`H1.csv` dan `H2.csv`) digabungkan:
1. Kolom dipetakan dari format *PascalCase* ke standar *snake_case*.
2. Kolom baru `hotel` ditambahkan ('Resort Hotel' untuk H1, 'City Hotel' untuk H2).
3. Dilakukan verifikasi dimensi gabungan.""")

    code("""# Integrasi tabel H1 dan H2
df_integrated = integrate_h1_and_h2(path_h1='../data/raw/H1.csv', path_h2='../data/raw/H2.csv')
print(f"Dimensi setelah integrasi: {df_integrated.shape[0]:,} baris, {df_integrated.shape[1]} kolom")
df_integrated[['hotel', 'lead_time', 'arrival_date_year', 'arrival_date_month', 'adr']].head()""")

    # 3. Task C1: Missing-Data Treatment Comparison (Anggota 1)
    md("""### 3. Task C1: Komparasi Strategi Penanganan Missing Data (Lead: Anggota 1)
Pada fitur `country` (488 missing values), dilakukan komparasi empiris terhadap 3 strategi:
- **Strategi 1 (Listwise Deletion):** Menghapus baris missing (mengasumsikan MCAR).
- **Strategi 2 (Mode Imputation):** Mengimputasi negara dengan modus terbesar ('PRT').
- **Strategi 3 (Domain Flagging 'Unknown'):** Mempertahankan baris dengan kategori khusus 'Unknown'.""")

    code("""# Menjalankan perbandingan strategi missing values country
df_strategies = compare_missing_country_strategies(df_integrated)
df_strategies""")

    # 4. Task C2: Cleaning & Standardization (Anggota 1)
    md("""### 4. Task C2: Pembersihan & Standarisasi Nilai (Lead: Anggota 1)
Langkah-langkah pembersihan yang diimplementasikan:
1. Menghilangkan leading/trailing whitespace pada kolom teks dan mengonversi representasi string `'NULL'` menjadi missing standar.
2. Imputasi `children` dengan 0 (modus).
3. Imputasi `country` dengan label `'Unknown'` (sesuai evaluasi C1).
4. Penambahan flag biner `has_agent` dan `has_company` untuk mempertahankan informasi missingness struktural.
5. Pemetaan `meal = 'Undefined'` menjadi `'SC'`.
6. Eliminasi **180 baris tanpa tamu** (`adults + children + babies == 0`).
7. Eliminasi **1 baris ADR negatif** (`adr = -6.38`) dan **1 baris outlier ekstrem** (`adr = 5400.00`).""")

    code("""# Eksekusi fungsi clean_dataset dari src/cleaning.py
df_cleaned = clean_dataset(df_integrated)
print(f"Jumlah baris awal mentah : {len(df_integrated):,} baris")
print(f"Jumlah baris setelah clean : {len(df_cleaned):,} baris")
print(f"Jumlah baris yang difilter : {len(df_integrated) - len(df_cleaned):,} baris (180 nol tamu + 2 ADR anomali)")
print(f"Sisa missing values        : {df_cleaned.isnull().sum().sum()}")""")

    # 5. Task C3: Data Transformation & Feature Engineering (Anggota 2)
    md("""### 5. Task C3: Transformasi Data & Rekayasa Fitur (Lead: Anggota 2)
Empat kategori operasi transformasi bermakna diimplementasikan:
1. **Konstruksi Fitur Menginap & Tamu:**
   - `total_stay_nights` = `stays_in_weekend_nights` + `stays_in_week_nights`
   - `total_guests` = `adults` + `children` + `babies`
   - `is_room_type_changed` = Flag jika `reserved_room_type != assigned_room_type`
   - `has_special_requests` = Flag jika `total_of_special_requests > 0`
2. **Transformasi Tanggal:**
   - Penggabungan tahun, bulan, dan hari menjadi `arrival_date` (tipe datetime).
   - Ekstraksi `arrival_day_name` dan `arrival_month_num`.
3. **Binning Lead Time:**
   - Kategorisasi `lead_time_category` menjadi 4 rentang operasional: Short (<=14 hari), Medium (15-90 hari), Long (91-180 hari), Very Long (>180 hari).""")

    code("""# Eksekusi rekayasa fitur
df_transformed = apply_feature_engineering(df_cleaned)
print(f"Dimensi setelah rekayasa fitur: {df_transformed.shape[0]:,} baris, {df_transformed.shape[1]} kolom")
df_transformed[['hotel', 'arrival_date', 'arrival_day_name', 'total_stay_nights', 'total_guests', 'lead_time_category', 'is_room_type_changed']].head()""")

    # 6. Task C4 (Lanjutan): Tabel Agregasi Turunan (Anggota 2)
    md("""### 6. Task C4 (Lanjutan): Tabel Agregasi Turunan Analitis (Lead: Anggota 2)
Membangun tabel turunan `market_segment_summary` untuk meringkas kinerja reservasi per hotel dan segmen pasar.""")

    code("""# Membuat tabel ringkasan kinerja segmen pasar
df_summary = build_derived_summary_table(df_transformed)
df_summary.head(10)""")

    # 7. Task C5: Sensitivity Analysis (Anggota 2)
    md("""### 7. Task C5: Sensitivity Analysis (Lead: Anggota 2)
Menguji dampak dua keputusan preprocessing yang masuk akal terkait penanganan **31.980 baris duplikat persis**:
- **Keputusan A (Retain Duplicates):** Mengasumsikan duplikasi terjadi secara alami dalam sistem PMS hotel (misal: rombongan/travel agent memesan beberapa kamar serupa).
- **Keputusan B (Drop Duplicates):** Mengasumsikan duplikasi disebabkan oleh pengulangan input data.""")

    code("""# Menjalankan Sensitivity Analysis
sensitivity_table = run_sensitivity_analysis(df_transformed)
sensitivity_table""")

    md("""#### **Pembahasan Dampak Analitis & Risiko Bias Preprocessing:**
1. **Dampak pada Tingkat Pembatalan (*Cancellation Rate*):**
   - Menghapus duplikat menurunkan angka pembatalan drastis sebesar **-9,55%** (dari 37,08% menjadi 27,53%).
   - Pada City Hotel, penurunannya bahkan mencapai **-11,69%**.
   - **Interpretasi:** Reservasi duplikat didominasi oleh pemesanan agen/grup yang dibatalkan secara kolektif. Menghapus duplikat secara serampangan akan menciptakan **optimisme palsu (*survivorship bias*)**, di mana manajemen hotel mengira tingkat pembatalan rendah, padahal risiko pembatalan riil jauh lebih tinggi.
2. **Dampak pada Rata-rata Tarif (ADR):**
   - Menghapus duplikat menaikkan rata-rata ADR sebesar **+4,53 EUR (+4,45%)**, karena pemesanan grup yang terhapus umumnya memiliki tarif diskon lebih rendah.
3. **Keputusan Metodologis Proyek:**
   - Untuk pipeline data utama, dataset lengkap tanpa drop duplikat (`hotel_bookings_cleaned.csv`) dipertahankan agar tidak kehilangan volume transaksi aktual, dan dataset terdeduplikasi disimpan terpisah untuk komparasi analitis.""")

    # 8. Export Processed Data
    md("""### 8. Penyimpanan Dataset Akhir yang Tervalidasi
Dataset hasil pembersihan dan transformasi disimpan ke `data/processed/hotel_bookings_cleaned.csv` untuk digunakan pada tahapan validasi (Task D) dan eksplorasi data (Task E).""")

    code("""# Ekspor dataset terproses
output_path = '../data/processed/hotel_bookings_cleaned.csv'
df_transformed.to_csv(output_path, index=False)
print(f"Dataset berhasil diekspor ke {output_path} ({len(df_transformed):,} baris, {df_transformed.shape[1]} kolom)")""")

    nb = {
        "cells": cells,
        "metadata": {
            "language_info": {"name": "python"},
            "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"}
        },
        "nbformat": 4,
        "nbformat_minor": 2
    }

    with open("notebooks/03_cleaning_transformation.ipynb", "w", encoding="utf-8") as f:
        json.dump(nb, f, indent=2)
    print("Notebook 03_cleaning_transformation.ipynb successfully created!")

if __name__ == '__main__':
    create_notebook_03()
