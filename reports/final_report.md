# Laporan Akhir — Data Wrangling Hotel Booking Demand

**Mata Kuliah:** Teknik Sampling dan Data Wrangling (TSDW), S1 Sains Data, ITS  
**Dataset:** Hotel Booking Demand (`H1.csv` Resort Hotel dan `H2.csv` City Hotel)

Seluruh angka pada laporan ini berasal dari keluaran notebook yang telah dijalankan (`notebooks/01` sampai `04`) dan tabel pada folder `reports/`.

## 1. Ringkasan Data

- Tiga file mentah: `H1.csv` (40.060 baris), `H2.csv` (79.330 baris), dan `hotels.csv` (119.390 baris, 32 kolom). Jumlah H1 + H2 sama dengan `hotels.csv`.
- Unit observasi: satu reservasi hotel, periode Juli 2015 sampai Agustus 2017.
- Dataset olahan: 119.208 baris dan 42 kolom (31 kolom asli, `hotel`, 10 fitur turunan).

## 2. Masalah Kualitas Data

Sebelas isu terdokumentasi di `reports/quality_issue_log.csv` dengan bukti, usulan perlakuan, dan keputusan akhir.

| Dimensi | Temuan |
|---|---|
| Completeness | `company` 94,31% kosong, `agent` 13,69%, `country` 0,41%, `children` 4 baris |
| Uniqueness | 31.994 baris duplikat persis pada data mentah (26,80%) |
| Validity | 180 reservasi tanpa tamu, 1 ADR negatif |
| Accuracy | 1 ADR ekstrem (5.400 EUR; persentil 99,9 sekitar 326 EUR) |
| Consistency | `meal = Undefined` 1.169 baris; 7 baris `Undefined` pada segmen/channel |
| Format | Whitespace tersembunyi dan string `NULL` pada `H1.csv` dan `H2.csv` |

## 3. Pembersihan dan Transformasi

- **Missing value (C1):** untuk `country`, penghapusan baris (data loss 0,41%) dan imputasi modus `PRT` ditolak. Baris dengan `country` kosong memiliki cancellation rate 13,73% berbanding 37,14% pada baris terisi (p < 0,001), sehingga label `Unknown` dipilih.
- **Standardisasi (C2):** strip whitespace, `NULL` menjadi missing, `meal` `Undefined` menjadi `SC`, flag `has_agent` dan `has_company`, penghapusan 182 baris tidak valid.
- **Transformasi (C3):** `total_stay_nights`, `total_guests`, `is_room_type_changed`, `has_special_requests`, `arrival_date` beserta hari dan bulan, serta `lead_time_category`.
- **Integrasi (C4):** konkatenasi H1 dan H2 ke skema snake_case; tabel turunan `market_segment_summary.csv`.
- **Sensitivity (C5):** mempertahankan vs menghapus duplikat.

| Metrik | Duplikat dipertahankan | Dideduplikasi | Dampak |
|---|---:|---:|---|
| Jumlah baris | 119.208 | 87.228 | -31.980 (-26,83%) |
| Cancellation rate | 37,08% | 27,52% | -9,55 poin |
| Mean ADR | 101,93 EUR | 106,46 EUR | +4,53 EUR (+4,45%) |
| Mean lead time | 104,1 hari | 80,0 hari | -24,1 hari |

Baris duplikat memiliki cancellation rate 63,13% dan lead time rata-rata 169,95 hari; 75,13% baris segmen Groups adalah duplikat. Dataset utama mempertahankan duplikat, dan versi tanpa duplikat disimpan terpisah.

## 4. Validasi dan Kualitas Sebelum-Sesudah

Sepuluh pengecekan otomatis (`reports/validation_results.csv`) seluruhnya **PASS**. Perbandingan indikator ada di `reports/quality_comparison.csv`: completeness 96,61% menjadi 100%, validity 99,85% menjadi 100%, consistency 99,02% menjadi 100%, format teks bersih 53,91% menjadi 100%, dan uniqueness 73,20% (tetap 73,17% karena duplikat dipertahankan; 100% pada versi deduplikasi).

## 5. Analisis Eksploratif

1. **Pembatalan.** Cancellation rate meningkat dengan lead time pada kedua hotel (City Hotel 15,97% sampai 64,07%; Resort Hotel 8,72% sampai 41,59%). Tamu dengan riwayat pembatalan membatalkan 91,68% reservasinya (33,94% tanpa riwayat). Deposit `Non Refund` dibatalkan 99,36%, pola kontra-intuitif yang tidak dapat dijelaskan dari data dan tidak ditafsirkan kausal.
2. **ADR musiman dan segmen.** Pada 2016, mean ADR Resort Hotel berkisar 45,36 EUR (Januari) sampai 187,08 EUR (Agustus); City Hotel 75,30 sampai 122,21 EUR. Segmen Direct (114,10 EUR) dan Online TA (114,04 EUR) tertinggi; tipe pelanggan Transient (104,98 EUR) tertinggi.
3. **Alokasi kamar.** Ketidaksesuaian tipe kamar 12,41% (Resort Hotel 19,27%, City Hotel 8,94%). Hubungan dengan special request lemah (Cramer's V = 0,066). Pembatalan pada reservasi dengan kamar berbeda hanya 5,41% (41,56% pada kamar sesuai), tetapi ini artefak pencatatan karena kamar aktual umumnya ditetapkan saat check-in.

**Pengaruh preprocessing.** Pada lead time >180 hari, cancellation rate turun dari 57,01% menjadi 39,74% setelah deduplikasi, sedangkan pada <=14 hari hanya turun 1,36 poin. Urutan kesimpulan tidak berubah, tetapi besaran efek lead time bergantung pada keputusan menangani duplikat.

## 6. Keterbatasan

- Duplikat tidak dapat dipastikan sebagai kesalahan input atau pemesanan sah karena tidak ada ID transaksi.
- Label `Unknown` dan imputasi modus pada 7 baris menyederhanakan informasi yang tidak diketahui.
- Beberapa variabel mencerminkan proses bisnis (kamar aktual, status deposit), dan `reservation_status` tidak dipakai karena merupakan hasil akhir yang identik dengan target.
- Data mencakup dua hotel di Portugal; pola musiman memakai satu tahun penuh (2016); seluruh hubungan bersifat asosiasi.
