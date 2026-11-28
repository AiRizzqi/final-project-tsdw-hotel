import json

def create_notebook_02():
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
## Task B: Data Quality Assessment
**Program Studi:** S1 Sains Data, Institut Teknologi Sepuluh Nopember (ITS)  
**Dataset:** Hotel Bookings Demand Dataset (H1 & H2)  
**Porsi Tugas:** 
- **Anggota 1 (5%):** Investigasi *missing values* (kuantifikasi & pola) & duplikat (*exact/potential*), serta perhitungan Indikator Kelengkapan (*Completeness*) & Keunikan (*Uniqueness*).
- **Anggota 2 (15%):** Investigasi *invalid values*, inkonsistensi kategori, *outliers*, anomali format/struktural, perhitungan Indikator Validitas & Konsistensi, serta kompilasi `quality_issue_log.csv`.
---""")

    # 1. Background
    md("""### 1. Metodologi Asesmen Kualitas Data
Tahap evaluasi kualitas data dilakukan secara sistematis mengacu pada 6 dimensi kualitas data standar:
1. **Completeness (Kelengkapan):** Mengukur sejauh mana data yang diharapkan tersedia (kuantifikasi missing values dan klasifikasi mekanisme missingness: MCAR, MAR, MNAR).
2. **Uniqueness (Keunikan):** Mengidentifikasi duplikasi baris eksak maupun duplikasi potensial pada atribut profil tamu.
3. **Validity (Validitas Domain):** Menguji apakah nilai-nilai memenuhi batasan domain bisnis (misal: jumlah tamu > 0, ADR >= 0).
4. **Consistency (Konsistensi Kategori & Struktur):** Mendeteksi inkonsistensi penamaan kategori (misal 'Undefined' vs 'SC') serta spasi tersembunyi.
5. **Accuracy / Outlier Detection:** Mendeteksi nilai ekstrem yang mendistorsi statistik deskriptif (misal: ADR 5,400 EUR).
6. **Structural Consistency:** Memeriksa keselarasan skema antara file terpisah (`H1.csv` Resort Hotel vs `H2.csv` City Hotel).""")

    # Code: Setup
    code("""import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from IPython.display import Image, display

# Konfigurasi visualisasi
plt.style.use('seaborn-v0_8-whitegrid' if 'seaborn-v0_8-whitegrid' in plt.style.available else 'default')
pd.set_option('display.max_columns', None)

# Memuat data
PATH_HOTELS = '../data/raw/hotels.csv'
df = pd.read_csv(PATH_HOTELS)
n_total = len(df)
print(f"Total baris data mentah: {n_total:,} observasi")""")

    # 2. Missing Values (Anggota 1)
    md("""### 2. Investigasi Missing Values (Lead: Anggota 1)
Analisis kuantitatif missing values pada data gabungan menunjukkan terdapat 4 fitur yang memiliki data kosong:
- `company`: 112,593 missing (94.31%) -> **MNAR (Missing Not at Random)**. Reservasi non-korporat tidak memiliki Company ID.
- `agent`: 16,340 missing (13.69%) -> **MNAR**. Tamu yang memesan langsung (*direct booking*) tidak melalui agensi.
- `country`: 488 missing (0.41%) -> **MAR/MCAR**. Kegagalan penangkapan kode negara pada saat input.
- `children`: 4 missing (0.003%) -> **MCAR**. Seluruhnya terjadi pada City Hotel (`H2.csv`).""")

    code("""# Kuantifikasi Missing Values
null_counts = df.isnull().sum()
null_pct = (null_counts / n_total) * 100
missing_df = pd.DataFrame({
    'Fitur': null_counts.index,
    'Jumlah_Missing': null_counts.values,
    'Persentase_Missing (%)': null_pct.values
})
missing_df = missing_df[missing_df['Jumlah_Missing'] > 0].sort_values(by='Jumlah_Missing', ascending=False)
missing_df""")

    code("""# Visualisasi Distribusi Missing Values
display(Image(filename='../figures/missing_values_bar.png'))""")

    # 3. Duplicates (Anggota 1)
    md("""### 3. Investigasi Duplikasi Data (Lead: Anggota 1)
- **Exact Duplicates:** Ditemukan sebanyak **31.994 baris (26.80%)** duplikat persis di seluruh kolom.
- **Konteks Hospitality PMS:** Dalam sistem manajemen hotel, pemesanan rombongan (*group bookings*) atau pemesanan berulang sering dicatat dengan atribut yang sama persis karena tidak tersedianya kolom ID transaksi unik.
- **Rencana Treatment:** Pada Task C, kita akan membandingkan dampak retensi vs deduplikasi terhadap metrik bisnis melalui *Sensitivity Analysis (C5)*.""")

    code("""exact_duplicates = df.duplicated().sum()
print(f"Jumlah baris duplikat persis : {exact_duplicates:,} baris ({exact_duplicates/n_total*100:.2f}%)")
print(f"Jumlah baris unik           : {n_total - exact_duplicates:,} baris ({(n_total - exact_duplicates)/n_total*100:.2f}%)")""")

    # 4. Invalid Values & Domain Constraints (Anggota 2)
    md("""### 4. Investigasi Nilai Invalid & Pelanggaran Domain (Lead: Anggota 2)
Pengujian aturan domain mendeteksi adanya pelanggaran logika bisnis:
1. **Zero Guests:** Terdapat **180 baris (0.15%)** di mana `adults = 0`, `children = 0`, dan `babies = 0`. Reservasi tanpa satupun tamu adalah invalid.
2. **Negative ADR:** Terdapat **1 baris** dengan `adr = -6.38`. Rata-rata tarif kamar harian bernilai negatif mengindikasikan anomali akuntansi/refund.
3. **Zero Total Nights:** Terdapat **715 baris (0.60%)** di mana masa inap akhir pekan dan hari kerja bernilai 0.""")

    code("""# Deteksi Pelanggaran Domain
zero_guests = ((df['adults'] == 0) & (df['children'].fillna(0) == 0) & (df['babies'] == 0)).sum()
neg_adr = (df['adr'] < 0).sum()
zero_nights = ((df['stays_in_weekend_nights'] == 0) & (df['stays_in_week_nights'] == 0)).sum()

pd.DataFrame({
    'Domain Constraint': ['Total Tamu (Dewasa+Anak+Bayi) > 0', 'ADR >= 0.0 EUR', 'Total Durasi Menginap > 0 Malam'],
    'Jumlah Pelanggaran': [zero_guests, neg_adr, zero_nights],
    'Persentase Pelanggaran': [f"{zero_guests/n_total*100:.3f}%", f"{neg_adr/n_total*100:.4f}%", f"{zero_nights/n_total*100:.3f}%"]
})""")

    # 5. Inconsistent Categories & Outliers (Anggota 2)
    md("""### 5. Investigasi Inkonsistensi Kategori & Outliers (Lead: Anggota 2)
1. **Meal Package:** Terdapat **1.169 baris (0.98%)** dengan kategori `'Undefined'`. Menurut dokumentasi resmi (Antonio et al., 2019), `Undefined` setara dengan `SC` (*Self Catering*).
2. **Market Segment & Distribution Channel:** Terdapat 2 baris `Undefined` pada `market_segment` dan 5 baris pada `distribution_channel`.
3. **Outlier Ekstrem ADR:** Terdapat satu nilai pencilan luar biasa sebesar **5.400,00 EUR**, padahal persentil ke-75 ADR hanya 126,00 EUR dan persentil 99,9 adalah 508,00 EUR.""")

    code("""# Visualisasi Distribusi dan Outlier ADR
display(Image(filename='../figures/adr_outlier_distribution.png'))""")

    # 6. Quantitative Indicators
    md("""### 6. Perhitungan 4 Indikator Kuantitatif Kualitas Data (Baseline Raw Data)
Untuk memenuhi rubrik Task B, berikut perhitungan empat indikator kualitas data sebelum preprocessing:
1. **Completeness Score:** $96,61\%$ (persentase sel terisi dari total sel matriks data).
2. **Uniqueness Ratio:** $73,20\%$ (rasio baris non-duplikat terhadap total baris data).
3. **Validity Rate:** $99,85\%$ (persentase baris yang mematuhi aturan validitas tamu dan tarif).
4. **Consistency Index:** $99,02\%$ (persentase baris dengan kategori standar tanpa label 'Undefined').""")

    code("""# Visualisasi 4 Indikator Kualitas Data
display(Image(filename='../figures/quality_indicators_bar.png'))""")

    # 7. Quality Issue Log
    md("""### 7. Quality Issue Log (`quality_issue_log.csv`)
Seluruh temuan masalah kualitas data, metrik bukti, usulan perlakuan (*treatment*), serta justifikasinya telah dikompilasi ke dalam `reports/quality_issue_log.csv`.""")

    code("""# Menampilkan isi Quality Issue Log
issue_log = pd.read_csv('../reports/quality_issue_log.csv')
issue_log[['issue_id', 'variable_affected', 'quality_dimension', 'affected_rows_count', 'proposed_treatment', 'owner']]""")

    # 8. Kesimpulan Task B
    md("""### 8. Kesimpulan & Rekomendasi Preprocessing (Task B)
Hasil asesmen menunjukkan bahwa dataset memerlukan pipeline pembersihan yang terarah pada Task C:
1. Imputasi nilai missing secara kontekstual: `children` diimputasi modus (0), `country` diisi 'Unknown', `agent` dan `company` diubah menjadi flag biner ketersediaan.
2. Pembersihan nilai cacat domain: Eliminasi 180 baris reservasi tanpa tamu dan 1 baris ADR negatif.
3. Standarisasi kategori: Pemetaan `meal = 'Undefined'` menjadi `'SC'`, serta penanganan label Undefined pada channel.
4. Penanganan outlier ADR (eliminasi nilai 5400 EUR).
5. Pengujian sensitivitas (C5) terhadap keputusan penanganan 31.994 baris duplikat.""")

    nb = {
        "cells": cells,
        "metadata": {
            "language_info": {"name": "python"},
            "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"}
        },
        "nbformat": 4,
        "nbformat_minor": 2
    }

    with open("notebooks/02_quality_assessment.ipynb", "w", encoding="utf-8") as f:
        json.dump(nb, f, indent=2)
    print("Notebook 02_quality_assessment.ipynb successfully created!")

if __name__ == '__main__':
    create_notebook_02()
