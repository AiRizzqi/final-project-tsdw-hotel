# Hotel Bookings Data Wrangling — Final Project TSDW

Proyek akhir mata kuliah **Teknik Sampling dan Data Wrangling** (S1 Sains Data, Institut Teknologi Sepuluh Nopember). Proyek ini membangun pipeline data wrangling end-to-end pada dataset *Hotel Booking Demand*, dari data mentah hingga dataset tervalidasi yang siap dianalisis. Instruksi proyek tersedia di [`Instructions/Final_Project_Instructions.md`](Instructions/Final_Project_Instructions.md).

## Tujuan Proyek

1. Mengidentifikasi dan mengkuantifikasi masalah kualitas data pada data reservasi hotel.
2. Membandingkan strategi preprocessing (penanganan missing value dan duplikat) secara berbasis bukti.
3. Membangun pipeline yang dapat dijalankan ulang dan tervalidasi secara otomatis.
4. Menjawab tiga pertanyaan analitis menggunakan data hasil preprocessing.

## Dataset

Dataset *Hotel Booking Demand* (Antonio, Almeida, & Nunes, 2019) berisi reservasi dua hotel di Portugal antara Juli 2015 dan Agustus 2017. Satu baris mewakili satu reservasi.

| File | Isi | Baris | Kolom |
|---|---|---:|---:|
| `data/raw/H1.csv` | Resort Hotel (Algarve) | 40.060 | 31 |
| `data/raw/H2.csv` | City Hotel (Lisbon) | 79.330 | 31 |
| `data/raw/hotels.csv` | Gabungan keduanya dengan kolom `hotel` | 119.390 | 32 |

Data mentah dipertahankan tanpa perubahan di `data/raw/`. Kamus data lengkap ada di [`reports/data_dictionary.csv`](reports/data_dictionary.csv).

## Metodologi

| Tahap | Notebook | Keluaran utama |
|---|---|---|
| A. Pemahaman data | `01_data_understanding.ipynb` | Kamus data, tiga pertanyaan analitis, diagram alur |
| B. Asesmen kualitas | `02_quality_assessment.ipynb` | `reports/quality_issue_log.csv` (11 isu), indikator kualitas |
| C. Pembersihan dan transformasi | `03_cleaning_transformation.ipynb` | Dataset olahan, perbandingan strategi missing data, sensitivity analysis, tabel turunan |
| D. Validasi | `04_validation_eda.ipynb` | `reports/validation_results.csv`, `reports/quality_comparison.csv` |
| E. EDA | `04_validation_eda.ipynb` | Enam visualisasi di `figures/`, tabel ringkasan, temuan |

Keputusan utama:
- **Missing value `country`:** tiga strategi dibandingkan (hapus baris, imputasi modus, label `Unknown`). Baris dengan `country` kosong memiliki cancellation rate 13,73% berbanding 37,14% pada baris lain (chi-square p < 0,001), sehingga asumsi MCAR ditolak dan label `Unknown` dipilih.
- **`agent` dan `company`:** missing diperlakukan sebagai informasi (reservasi tanpa perantara) melalui flag `has_agent` dan `has_company`.
- **Nilai tidak valid:** 180 reservasi tanpa tamu, 1 ADR negatif, dan 1 ADR ekstrem (5.400 EUR) dihapus (182 baris, 0,15%).
- **Duplikat:** 31.980 baris duplikat persis dipertahankan pada dataset utama dan disediakan versi tanpa duplikat sebagai pembanding, karena duplikat terkonsentrasi pada reservasi grup yang banyak dibatalkan.

## Temuan Utama

1. Cancellation rate naik seiring lead time pada kedua hotel (City Hotel 15,97% menjadi 64,07%, Resort Hotel 8,72% menjadi 41,59%); tamu dengan riwayat pembatalan membatalkan 91,68% reservasinya.
2. Pada 2016, mean ADR Resort Hotel naik dari 45,36 EUR (Januari) ke 187,08 EUR (Agustus), jauh lebih tajam daripada City Hotel (75,30 ke 122,21 EUR). Segmen Direct dan Online TA memiliki mean ADR tertinggi (sekitar 114 EUR).
3. Ketidaksesuaian tipe kamar terjadi pada 12,41% reservasi (Resort Hotel 19,27%, City Hotel 8,94%) dan hanya berhubungan lemah dengan special request.

Penghapusan duplikat mengubah besaran hasil (misalnya cancellation rate lead time >180 hari turun dari 57,01% ke 39,74%) tetapi tidak mengubah urutan kesimpulan. Pembahasan lengkap dan keterbatasannya ada di [`reports/final_report.md`](reports/final_report.md).

## Validasi dan Kualitas Data

Sepuluh pengecekan otomatis (kolom wajib, integrasi, missing value, tipe data, batasan domain, fitur turunan, standardisasi kategori, penelusuran baris, integritas versi deduplikasi) seluruhnya berstatus **PASS**.

| Indikator | Raw | Cleaned | Cleaned + Deduplicated |
|---|---:|---:|---:|
| Completeness (%) | 96,61 | 100,00 | 100,00 |
| Uniqueness (%) | 73,20 | 73,17 | 100,00 |
| Validity (%) | 99,85 | 100,00 | 100,00 |
| Consistency (%) | 99,02 | 100,00 | 100,00 |
| Format teks bersih (%) | 53,91 | 100,00 | 100,00 |

## Reproducibility

```bash
pip install -r requirements.txt
cd notebooks
jupyter nbconvert --to notebook --execute --inplace 03_cleaning_transformation.ipynb
jupyter nbconvert --to notebook --execute --inplace 04_validation_eda.ipynb
```

Notebook 03 membaca `data/raw/H1.csv` dan `data/raw/H2.csv` dengan path relatif dan menulis `data/processed/*.csv` serta tabel di `reports/`. Notebook 04 membaca keluaran tersebut. Notebook 01 dan 02 dapat dijalankan secara independen. Diuji dengan Python 3.11.

## Struktur Repositori

```text
data/raw/          data mentah (tidak diubah)
data/processed/    dataset hasil preprocessing
notebooks/         01-04, dijalankan berurutan
reports/           kamus data, issue log, hasil validasi, perbandingan, laporan
figures/           visualisasi
requirements.txt
```

## Kontribusi Anggota

| Anggota | Kontribusi |
|---|---|
| AiRizzqi | Struktur repositori, Task A dan B (profiling, kamus data, issue log), rancangan awal pembersihan dan transformasi (Task C) |
| Dapins05 | Perbaikan notebook 03 agar dapat dijalankan end-to-end dengan data mentah, diagnosis missingness dan bukti sensitivity analysis, Task D (validasi dan perbandingan kualitas), Task E (EDA), koreksi issue log dan laporan checkpoint, dokumentasi |

Nama dan NRP: _[isi nama / NRP anggota 1]_ dan _[isi nama / NRP anggota 2]_.

## Publikasi

Kaggle Notebook: _belum dipublikasikan_ (tautan akan ditambahkan setelah publikasi).

## Referensi

Antonio, N., Almeida, A., & Nunes, L. (2019). Hotel booking demand datasets. *Data in Brief, 22*, 41-49.
