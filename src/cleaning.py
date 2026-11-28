"""
Module: cleaning.py
Course: Teknik Sampling & Data Wrangling (TSDW)
Task: Task C1 & C2 - Data Cleaning and Standardization Pipeline
Author: Anggota 1 (Lead Cleaning Core)
"""

import pandas as pd
import numpy as np

def strip_whitespace_and_nulls(df: pd.DataFrame) -> pd.DataFrame:
    """
    Menghapus whitespace tersembunyi pada seluruh kolom bertipe string
    dan mengonversi representasi string 'NULL' menjadi NaN.
    """
    df_clean = df.copy()
    for col in df_clean.select_dtypes(include=['object', 'string']).columns:
        df_clean[col] = df_clean[col].astype(str).str.strip()
        df_clean[col] = df_clean[col].replace({'NULL': np.nan, 'nan': np.nan, '': np.nan})
    return df_clean

def compare_missing_country_strategies(df: pd.DataFrame) -> pd.DataFrame:
    """
    Task C1: Eksperimen perbandingan 3 strategi penanganan missing values pada kolom 'country'.
    - Strategi 1: Listwise Deletion (Drop baris missing)
    - Strategi 2: Mode Imputation (Imputasi modus negara 'PRT')
    - Strategi 3: Category Flagging (Imputasi 'Unknown' - Strategi Terpilih)
    """
    country_series = df['country'].copy()
    missing_mask = country_series.isnull()
    n_missing = missing_mask.sum()
    n_total = len(df)

    # 1. Deletion
    df_del = df.dropna(subset=['country'])
    cancellation_rate_del = df_del['is_canceled'].mean() * 100

    # 2. Mode Imputation
    mode_country = country_series.mode()[0]
    df_mode = df.copy()
    df_mode['country'] = df_mode['country'].fillna(mode_country)
    cancellation_rate_mode = df_mode['is_canceled'].mean() * 100

    # 3. Category Flagging ('Unknown')
    df_flag = df.copy()
    df_flag['country'] = df_flag['country'].fillna('Unknown')
    cancellation_rate_flag = df_flag['is_canceled'].mean() * 100

    comparison_results = pd.DataFrame([
        {
            'Strategi': '1. Listwise Deletion (Drop Rows)',
            'Asumsi': 'Data hilang secara acak (MCAR)',
            'Ukuran Sampel Akhir': len(df_del),
            'Data Loss (Baris)': n_missing,
            'Data Loss (%)': (n_missing / n_total) * 100,
            'Cancellation Rate (%)': cancellation_rate_del,
            'Distorsi Distribusi': 'Kehilangan 488 observasi reservasi valid',
            'Keputusan': 'Ditolak (Mengurangi sampel tanpa justifikasi kuat)'
        },
        {
            'Strategi': '2. Mode Imputation (Isi PRT)',
            'Asumsi': 'Tamu tanpa data negara berasal dari pasar domestik dominan',
            'Ukuran Sampel Akhir': len(df_mode),
            'Data Loss (Baris)': 0,
            'Data Loss (%)': 0.0,
            'Cancellation Rate (%)': cancellation_rate_mode,
            'Distorsi Distribusi': f'Menambah frekuensi semu pada {mode_country} (+{n_missing})',
            'Keputusan': 'Ditolak (Menyuntikkan bias kebangsaan artifisial)'
        },
        {
            'Strategi': "3. Domain Flagging ('Unknown')",
            'Asumsi': 'Ketiadaan kode negara adalah kategori informatif tersendiri',
            'Ukuran Sampel Akhir': len(df_flag),
            'Data Loss (Baris)': 0,
            'Data Loss (%)': 0.0,
            'Cancellation Rate (%)': cancellation_rate_flag,
            'Distorsi Distribusi': 'Preservasi 100% sampel tanpa mengubah frekuensi negara asli',
            'Keputusan': 'DITERIMA & DIJADIKAN STANDAR'
        }
    ])
    return comparison_results

def handle_missing_values(df: pd.DataFrame) -> pd.DataFrame:
    """
    Menangani missing values berdasarkan justifikasi empiris:
    - children: diimputasi 0 (modus, non-child bookings)
    - country: diimputasi 'Unknown' (preserve sample, non-distortive)
    - agent: diimputasi '0' (menandakan direct booking) & tambahkan flag is_agent_booking
    - company: diimputasi '0' (menandakan personal booking) & tambahkan flag is_company_booking
    """
    df_clean = df.copy()
    df_clean['children'] = df_clean['children'].fillna(0)
    df_clean['country'] = df_clean['country'].fillna('Unknown')
    
    # Indikator biner untuk missingness struktural agent & company
    df_clean['has_agent'] = np.where(df_clean['agent'].notnull() & (df_clean['agent'].astype(str) != '0'), 1, 0)
    df_clean['has_company'] = np.where(df_clean['company'].notnull() & (df_clean['company'].astype(str) != '0'), 1, 0)
    
    df_clean['agent'] = df_clean['agent'].fillna(0).astype(str).replace({'0.0': '0', 'nan': '0'})
    df_clean['company'] = df_clean['company'].fillna(0).astype(str).replace({'0.0': '0', 'nan': '0'})
    return df_clean

def standardize_categories(df: pd.DataFrame) -> pd.DataFrame:
    """
    Task C2: Standarisasi nilai kategori:
    - meal: 'Undefined' dipetakan ke 'SC' (Self Catering)
    - market_segment & distribution_channel: 'Undefined' diubah ke modus dominan
    """
    df_clean = df.copy()
    df_clean['meal'] = df_clean['meal'].replace({'Undefined': 'SC'})
    
    # Standarisasi segment dan channel
    dom_seg = df_clean['market_segment'].mode()[0]
    dom_dist = df_clean['distribution_channel'].mode()[0]
    df_clean['market_segment'] = df_clean['market_segment'].replace({'Undefined': dom_seg})
    df_clean['distribution_channel'] = df_clean['distribution_channel'].replace({'Undefined': dom_dist})
    return df_clean

def treat_invalid_and_outliers(df: pd.DataFrame) -> pd.DataFrame:
    """
    Task C2: Menangani nilai cacat domain dan outlier ekstrem:
    1. Filter out reservasi tanpa tamu (adults + children + babies == 0) -> 180 baris
    2. Filter out ADR negatif (adr < 0) -> 1 baris
    3. Filter out ADR anomali ekstrem (adr > 5000) -> 1 baris (nilai 5400 EUR)
    """
    df_clean = df.copy()
    # Aturan domain: minimal harus ada 1 tamu
    valid_guests_mask = (df_clean['adults'] + df_clean['children'] + df_clean['babies']) > 0
    # Aturan domain: tarif kamar non-negatif dan dalam batas wajar (< 5000 EUR)
    valid_adr_mask = (df_clean['adr'] >= 0) & (df_clean['adr'] < 5000)
    
    df_clean = df_clean[valid_guests_mask & valid_adr_mask].copy()
    return df_clean

def convert_dtypes(df: pd.DataFrame) -> pd.DataFrame:
    """
    Mengonversi tipe data ke representasi efisien dan benar.
    """
    df_clean = df.copy()
    df_clean['children'] = df_clean['children'].astype(int)
    
    # Konversi tanggal
    if 'reservation_status_date' in df_clean.columns:
        df_clean['reservation_status_date'] = pd.to_datetime(df_clean['reservation_status_date'], errors='coerce')
        
    return df_clean

def clean_dataset(df: pd.DataFrame) -> pd.DataFrame:
    """
    Pipeline lengkap C1 dan C2:
    Raw -> Strip Whitespace -> Missing Treatment -> Categorical Standard -> Outlier Filtering -> Type Casting.
    """
    df_step1 = strip_whitespace_and_nulls(df)
    df_step2 = handle_missing_values(df_step1)
    df_step3 = standardize_categories(df_step2)
    df_step4 = treat_invalid_and_outliers(df_step3)
    df_step5 = convert_dtypes(df_step4)
    return df_step5

if __name__ == '__main__':
    print("Testing src/cleaning.py pipeline...")
    raw_df = pd.read_csv('data/raw/hotels.csv')
    print("Raw rows:", len(raw_df))
    clean_df = clean_dataset(raw_df)
    print("Clean rows:", len(clean_df))
    print("Missing remaining:\n", clean_df.isnull().sum()[clean_df.isnull().sum() > 0])
    
    # Save C1 missing strategies comparison
    strat_comp = compare_missing_country_strategies(raw_df)
    strat_comp.to_csv('reports/missing_strategies_comparison.csv', index=False)
    print("Saved missing strategies comparison to reports/missing_strategies_comparison.csv")
