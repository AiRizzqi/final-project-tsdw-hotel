import json
import os

def create_notebook():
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
## Task A: Data Gathering and Understanding
**Program Studi:** S1 Sains Data, Institut Teknologi Sepuluh Nopember (ITS)  
**Dataset:** Hotel Bookings Demand Dataset (H1: Resort Hotel & H2: City Hotel)  
**Porsi Tugas:** Anggota 1 (Lead Ingestion & Dictionary - 10%) & Anggota 2 (Lead Formulasi Pertanyaan & Validasi Skema)
---""")

    # 1. Overview
    md("""### 1. Project Background and Objective
Dataset *Hotel Booking Demand* berasal dari data operasional riil dua hotel di Portugal:
- **H1 (Resort Hotel):** Berlokasi di wilayah resor Algarve, memiliki pola musiman liburan yang kuat.
- **H2 (City Hotel):** Berlokasi di kota metropolitan Lisbon, didominasi perjalanan bisnis dan wisata perkotaan.

Tujuan utama dari fase **Data Gathering and Understanding** adalah:
1. Memuat seluruh sumber data mentah (*raw files*) dan menginspeksi struktur dasarnya.
2. Mengidentifikasi unit observasi, relasi antar tabel, tipe data awal, serta anomali representasi data.
3. Menyusun kamus data (*data dictionary*) komprehensif.
4. Merumuskan 3 pertanyaan analitis utama yang akan dijawab pada tahap Exploratory Data Analysis (Task E).
5. Memetakan diagram alur pemrosesan data (*workflow diagram*) dari data mentah hingga produk akhir yang siap dianalisis.""")

    # Code 1: Ingestion
    code("""import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import os

# Set visual style
plt.style.use('seaborn-v0_8-whitegrid' if 'seaborn-v0_8-whitegrid' in plt.style.available else 'default')
pd.set_option('display.max_columns', None)

# Path definisi (menggunakan relative paths sesuai standar reproduktibilitas)
PATH_H1 = '../data/raw/H1.csv'
PATH_H2 = '../data/raw/H2.csv'
PATH_HOTELS = '../data/raw/hotels.csv'

# Memuat dataset
df_h1 = pd.read_csv(PATH_H1)
df_h2 = pd.read_csv(PATH_H2)
df_hotels = pd.read_csv(PATH_HOTELS)

print(f"H1 (Resort Hotel) Dimensions      : {df_h1.shape[0]:,} baris, {df_h1.shape[1]} kolom")
print(f"H2 (City Hotel) Dimensions        : {df_h2.shape[0]:,} baris, {df_h2.shape[1]} kolom")
print(f"Hotels (Combined Data) Dimensions : {df_hotels.shape[0]:,} baris, {df_hotels.shape[1]} kolom")
print(f"Total Observasi H1 + H2           : {len(df_h1) + len(df_h2):,} baris")""")

    # 2. Unit of Observation & Schema Inspection
    md("""### 2. Unit Observasi dan Pemeriksaan Skema
- **Unit Observasi:** Satu baris mewakili **satu transaksi reservasi hotel** (*one unique booking transaction*) yang dicatat dalam kurun waktu antara 1 Juli 2015 hingga 31 Agustus 2017.
- **File Input:** 
  - `H1.csv`: 40.060 baris, 31 variabel, header berformat *PascalCase*, tanpa kolom identitas jenis hotel.
  - `H2.csv`: 79.330 baris, 31 variabel, header berformat *PascalCase*, tanpa kolom identitas jenis hotel.
  - `hotels.csv`: 119.390 baris, 32 variabel, header berformat *snake_case*, memiliki kolom `hotel` ('Resort Hotel' vs 'City Hotel').""")

    code("""# Komparasi Skema Kolom H1 vs hotels.csv
schema_comparison = pd.DataFrame({
    'Index': range(1, 32),
    'H1_Columns (PascalCase)': df_h1.columns,
    'hotels_Columns (snake_case)': [c for c in df_hotels.columns if c != 'hotel']
})
schema_comparison.head(10)""")

    code("""# Deteksi string whitespace dan representasi nilai NULL pada data mentah
print("Sampel nilai mentah kolom string pada H1:")
for col in ['Meal', 'ReservedRoomType', 'DepositType', 'Agent', 'Company']:
    sample_val = df_h1[col].iloc[0]
    print(f"- {col:<18}: {repr(sample_val)}")""")

    # 3. Data Dictionary
    md("""### 3. Data Dictionary
Kamus data lengkap mendokumentasikan setiap variabel, tipe data mentah, target tipe data setelah wrangling, format, deskripsi bisnis, serta batasan domain (*domain constraints*).""")

    code("""# Membaca kamus data dari reports/data_dictionary.csv
df_dict = pd.read_csv('../reports/data_dictionary.csv')
df_dict""")

    # 4. Formulasi 3 Pertanyaan Analitis
    md("""### 4. Formulasi Tiga Pertanyaan Analitis Utama (Analytical Questions)
Berdasarkan diskusi bersama antara Anggota 1 dan Anggota 2, dirumuskan 3 pertanyaan analitis strategis:

#### **Pertanyaan 1 (Cancellation Dynamics & Lead Time Risk):**
> *Apa faktor utama yang mendorong tingginya tingkat pembatalan pesanan (*cancellation rate*), dan bagaimana dinamika hubungan antara masa tunggu (*lead time*), jenis jaminan deposit (*deposit type*), serta riwayat pembatalan sebelumnya terhadap probabilitas pembatalan antara City Hotel dan Resort Hotel?*  
> **Relevansi Wrangling:** Memerlukan pembersihan anomali status pemesanan, standardisasi label deposit, serta binning kategori *lead time*.

#### **Pertanyaan 2 (Seasonal ADR & Revenue Contribution across Customer Segments):**
> *Bagaimana pola tren musiman dari Average Daily Rate (ADR) sepanjang tahun, dan segmen pasar (*market segment*) serta tipe pelanggan (*customer type*) mana yang memberikan kontribusi pendapatan rata-rata tertinggi per malam inap?*  
> **Relevansi Wrangling:** Memerlukan konversi tanggal kedatangan (`arrival_date`), pembersihan nilai ekstrem/negatif pada `adr`, dan eliminasi inkonsistensi kategori *market segment*.

#### **Pertanyaan 3 (Room Allocation Discrepancy & Guest Experience):**
> *Seberapa sering terjadi ketidaksesuaian antara tipe kamar yang dipesan (*reserved room type*) dengan kamar aktual yang diberikan (*assigned room type*), dan apakah ketidaksesuaian alokasi kamar berkorelasi dengan frekuensi permintaan khusus (*total special requests*) serta pembatalan sepihak?*  
> **Relevansi Wrangling:** Memerlukan pembuatan fitur turunan boolean `is_room_type_changed`, pembersihan spasi tersembunyi pada kode kamar, dan validasi integritas kode kamar.""")

    # 5. Workflow Diagram
    md("""### 5. Workflow Diagram Pemrosesan Data
Diagram di bawah ini menggambarkan arsitektur pipeline wrangling end-to-end yang menjembatani data mentah hingga produk data yang tervalidasi dan siap pakai.""")

    code("""from IPython.display import Image, display

# Menampilkan diagram workflow yang tersimpan di folder figures
display(Image(filename='../figures/workflow_diagram.png'))""")

    # 6. Ringkasan Task A
    md("""### 6. Ringkasan Capaian Task A
1. Seluruh dataset mentah (`H1.csv`, `H2.csv`, `hotels.csv`) telah berhasil dimuat dan diperiksa integritas dimensinya (total 119.390 observasi).
2. Unit observasi teridentifikasi dengan jelas sebagai transaksi reservasi hotel individual.
3. Inkonsistensi struktural (PascalCase vs snake_case, leading whitespace, string `'       NULL'`) telah terpetakan untuk ditindaklanjuti pada Task B dan C.
4. Kamus data resmi telah disusun di `reports/data_dictionary.csv`.
5. Tiga pertanyaan analitis strategis telah disepakati untuk menjawab kebutuhan bisnis perhotelan.
6. Diagram alur kerja pipeline data wrangling telah dibuat di `figures/workflow_diagram.png`.""")

    nb = {
        "cells": cells,
        "metadata": {
            "language_info": {"name": "python"},
            "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"}
        },
        "nbformat": 4,
        "nbformat_minor": 2
    }

    with open("notebooks/01_data_understanding.ipynb", "w", encoding="utf-8") as f:
        json.dump(nb, f, indent=2)
    print("Notebook 01_data_understanding.ipynb successfully created!")

if __name__ == "__main__":
    create_notebook()
