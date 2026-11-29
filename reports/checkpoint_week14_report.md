# LAPORAN MANDATORY CHECKPOINT — MINGGU 14
## Final Project: Advanced Data Wrangling — From Raw Data to Reproducible Data Products
**Mata Kuliah:** Teknik Sampling dan Data Wrangling (TSDW)  
**Program Studi:** S1 Sains Data, Institut Teknologi Sepuluh Nopember (ITS)  
**Dataset Terpilih:** Hotel Bookings Demand Dataset (`H1.csv` Resort Hotel & `H2.csv` City Hotel)  
**Waktu Checkpoint:** Akhir Minggu ke-14  

---

### Identitas Kelompok & Pembagian Tugas (Porsi 50% : 50%)

| Identitas | Anggota 1 | Anggota 2 |
|---|---|---|
| **Nama / NRP** | [Nama Anggota 1 / NRP] | [Nama Anggota 2 / NRP] |
| **Fokus Teknis Minggu 13** | **Task A:** Ingestion, Profiling, `data_dictionary.csv`, Workflow Diagram.<br>**Task B (5%):** Missing values & duplicates analysis. | **Task A:** Formulasi 3 Pertanyaan Analitis.<br>**Task B (15%):** Domain constraints, outliers, category consistency, & `quality_issue_log.csv`. |
| **Fokus Teknis Minggu 14** | **Task C1 & C2:** Perbandingan strategi missing data & fungsi pembersihan pada `notebooks/03_cleaning_transformation.ipynb`. | **Task C3, C4, & C5:** Integrasi H1+H2, feature engineering, sensitivity analysis & fungsi transformasi pada `notebooks/03_cleaning_transformation.ipynb`. |
| **Bagian Notebook 03 yang Dimiliki** | Fungsi pembersihan (C1-C2) | Fungsi transformasi, integrasi, dan sensitivity (C3-C5) |

---

## 1. Masalah Kualitas Data yang Teridentifikasi & Bukti Empiris (Task B)

Berdasarkan investigasi sistematis pada 119.390 observasi data mentah, teridentifikasi 11 isu kualitas data lintas 6 dimensi kualitas data yang terdokumentasi lengkap di `reports/quality_issue_log.csv`:

1. **Missing Values Struktural & Acak (Completeness):**
   - `company`: 112.593 baris missing (94,31%) -> MNAR (*Missing Not at Random*), merupakan pemesanan non-korporat.
   - `agent`: 16.340 baris missing (13,69%) -> MNAR, pemesanan mandiri (*direct booking*).
   - `country`: 488 baris missing (0,41%) -> bukan MCAR: cancellation rate baris kosong 13,73% berbanding 37,14% pada baris terisi (chi-square p < 0,001).
   - `children`: 4 baris missing (0,003%) pada City Hotel.
2. **Duplikasi Data Signifikan (Uniqueness):**
   - **31.994 baris (26,80%)** duplikat persis. Merupakan ciri khas sistem reservasi hotel tanpa ID transaksi pelanggan sintetis.
3. **Pelanggaran Domain Bisnis (Validity):**
   - **Zero Guests:** 180 baris tercatat dengan `adults = 0`, `children = 0`, dan `babies = 0` (kamar tanpa tamu).
   - **Negative ADR:** 1 baris memiliki `adr = -6.38` (anomali akuntansi/refund).
   - **Zero Nights:** 715 baris memiliki total menginap 0 malam.
4. **Outlier Ekstrem (Accuracy):**
   - Ditemukan nilai tunggal **`adr = 5.400,00 EUR`** (sementara Q3 = 126 EUR dan persentil 99,9 = 326,2 EUR).
5. **Inkonsistensi Kategori & Format (Consistency & Structural):**
   - Kategori `meal = 'Undefined'` sebanyak 1.169 baris (0,98%).
   - Teks mentah `H1.csv` dan `H2.csv` memuat leading/trailing whitespace dan string `'       NULL'`.

### Indikator Kuantitatif Kualitas Data Baseline (Raw Data)
- **Completeness Score:** $96,61\%$
- **Uniqueness Ratio:** $73,20\%$
- **Validity Rate:** $99,85\%$
- **Consistency Index:** $99,02\%$

---

## 2. Prosedur Pembersihan yang Telah Diterapkan (Task C1 & C2)

Diimplementasikan sebagai fungsi modular pada **`notebooks/03_cleaning_transformation.ipynb`**:
1. **Pembersihan String:** Fungsi `strip_whitespace_and_nulls()` memangkas whitespace tersembunyi dan mengonversi string `'NULL'` menjadi missing standar.
2. **Penanganan Missing Values Kontekstual:**
   - `children` diimputasi dengan nilai **0** (modus).
   - `country` diimputasi label khusus **`'Unknown'`** (hasil justifikasi empiris Task C1).
   - `agent` dan `company` dikonversi menjadi fitur flag biner `has_agent` dan `has_company`, lalu diimputasi `'0'` untuk reservasi mandiri.
3. **Standarisasi Kategori:**
   - Memetakan `meal = 'Undefined'` menjadi `'SC'` (*Self Catering* sesuai referensi resmi Antonio et al., 2019).
   - Mengganti label Undefined pada `market_segment` dan `distribution_channel` ke modus kategori dominan.
4. **Pembersihan Nilai Invalid & Outlier:**
   - Mengeliminasi 180 baris reservasi tanpa tamu (`total_guests == 0`).
   - Mengeliminasi 1 baris ADR negatif (`adr < 0`).
   - Mengeliminasi 1 baris outlier ekstrem (`adr = 5400.00`).
5. **Hasil Pembersihan:**
   - Total baris awal: **119.390** baris.
   - Total baris setelah pembersihan: **119.208** baris (182 baris cacat dieliminasi).
   - Sisa missing values: **0** (100% lengkap).

---

## 3. Perbandingan Strategi Preprocessing (Task C1 & C5)

### A. Komparasi Strategi Missing Data pada Fitur `country` (C1)
Tiga strategi diuji secara terkontrol:
1. **Listwise Deletion:** Menghapus 488 baris missing (Kehilangan 0,41% data valid; ditolak).
2. **Mode Imputation:** Mengisi dengan 'PRT' (Mendistorsi sebaran riil asal wisatawan mancanegara; ditolak).
3. **Category Flagging ('Unknown'):** Mempertahankan 100% sampel dan memberi informasi eksplisit bahwa negara asal tidak tercatat (**Diterima & distandarisasi**).

### B. Sensitivity Analysis Dampak Deduplikasi (C5)
Dianalisis dampak dari keputusan memperlakukan **31.980 baris duplikat persis**:

| Metrik Analitis | Keputusan A (Retain Duplicates) | Keputusan B (Deduplicated) | Dampak Metodologis |
|---|---|---|---|
| **Jumlah Baris** | 119.208 baris | 87.228 baris | Berkurang -26,83% |
| **Cancellation Rate Keseluruhan** | 37,08% | 27,52% | **Turun drastis -9,55 poin** |
| **Cancellation Rate - City Hotel** | 41,79% | 30,10% | **Turun drastis -11,69 poin** |
| **Cancellation Rate - Resort Hotel** | 27,77% | 23,48% | **Turun -4,28 poin** |
| **Average Daily Rate (Mean ADR)** | 101,93 EUR | 106,46 EUR | Naik +4,53 EUR (+4,45%) |
| **Lead Time Rata-rata** | 104,1 hari | 80,0 hari | Turun -24,1 hari |

**Temuan Kritis & Rekomendasi:**  
Baris duplikat memiliki cancellation rate 63,13% (baris unik 27,52%) dan 75,13% baris segmen Groups merupakan duplikat. Menghapus duplikat persis secara serampangan menyuntikkan **bias seleksi** yang menurunkan risiko pembatalan tampak, karena pembatalan massal pada rombongan/travel agent terhapus. Oleh karena itu, dataset operasional lengkap dipertahankan sebagai acuan utama, dan dataset terdeduplikasi disediakan sebagai pembanding.

---

## 4. Preliminary Processed Dataset & Transformasi Fitur (Task C3 & C4)

Diimplementasikan pada **`notebooks/03_cleaning_transformation.ipynb`** dengan hasil yang tersimpan di **`data/processed/hotel_bookings_cleaned.csv`** (119.208 baris, 42 variabel):

1. **Integrasi Data (C4):** `H1.csv` (40.060 baris) dan `H2.csv` (79.330 baris) berhasil disatukan dengan skema snake_case terstandarisasi dan penambahan atribut `hotel`.
2. **Fitur Turunan yang Dibangun (C3):**
   - `arrival_date`: Tanggal gabungan (YYYY-MM-DD tipe datetime).
   - `arrival_day_name`: Hari kedatangan tamu.
   - `total_stay_nights`: Total malam menginap (`weekend` + `weeknights`).
   - `total_guests`: Total tamu (`adults` + `children` + `babies`).
   - `is_room_type_changed`: Indikator perubahan tipe kamar alokasi vs pemesanan.
   - `has_special_requests`: Indikator permintaan khusus.
   - `lead_time_category`: Binning operasional masa tunggu reservasi.
3. **Tabel Turunan:** `reports/market_segment_summary.csv` dibuat untuk agregasi kinerja per segmen pasar.

---

## 5. Ringkasan Artefak Proyek yang Tersedia

```text
final-project-tsdw-hotel/
├── data/
│   ├── raw/                     (H1.csv, H2.csv, hotels.csv)
│   └── processed/
│       ├── hotel_bookings_cleaned.csv       (119.208 baris, 42 kolom)
│       └── hotel_bookings_deduplicated.csv  (87.228 baris, 42 kolom)
├── notebooks/
│   ├── 01_data_understanding.ipynb       (Task A)
│   ├── 02_quality_assessment.ipynb       (Task B)
│   ├── 03_cleaning_transformation.ipynb  (Task C)
│   └── 04_validation_eda.ipynb           (Task D dan E)
├── reports/
│   ├── data_dictionary.csv
│   ├── quality_issue_log.csv (11 isu, kolom final_decision)
│   ├── missing_strategies_comparison.csv
│   ├── sensitivity_analysis_duplicates.csv
│   ├── market_segment_summary.csv
│   ├── validation_results.csv
│   ├── quality_comparison.csv
│   └── checkpoint_week14_report.md
├── figures/
├── requirements.txt
└── .gitignore
```

---

## 6. Status Tahap Selanjutnya (Minggu 15: Task D & Task E)

1. **Task D:** sepuluh pengujian otomatis PASS/FAIL dan perbandingan kualitas data sebelum-sesudah tersedia pada `notebooks/04_validation_eda.ipynb`, dengan keluaran `reports/validation_results.csv` dan `reports/quality_comparison.csv`.
2. **Task E:** tiga pertanyaan analitis dijawab pada notebook yang sama dengan enam visualisasi, sejumlah tabel ringkasan, tiga temuan, serta pembahasan limitasi dan bias preprocessing.
3. **Berikutnya (Minggu 16):** publikasi Kaggle Notebook, laporan akhir, dan slide presentasi.
