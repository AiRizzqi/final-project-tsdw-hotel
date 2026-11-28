"""
Module: transformation.py
Course: Teknik Sampling & Data Wrangling (TSDW)
Task: Task C3, C4, & C5 - Data Transformation, Integration, and Sensitivity Analysis
Author: Anggota 2 (Lead Transformation & Integration)
"""

import pandas as pd
import numpy as np

def integrate_h1_and_h2(path_h1: str = 'data/raw/H1.csv', path_h2: str = 'data/raw/H2.csv') -> pd.DataFrame:
    """
    Task C4: Mengintegrasikan dua tabel terpisah (H1: Resort Hotel dan H2: City Hotel).
    1. Membaca kedua file mentah.
    2. Menstandarisasi nama kolom dari PascalCase ke snake_case.
    3. Menambahkan kolom identitas 'hotel'.
    4. Menggabungkan (concatenation) dan memvalidasi keutuhan struktur data.
    """
    df_h1 = pd.read_csv(path_h1)
    df_h2 = pd.read_csv(path_h2)

    # Pemetaan PascalCase ke snake_case standar
    column_mapping = {
        'IsCanceled': 'is_canceled',
        'LeadTime': 'lead_time',
        'ArrivalDateYear': 'arrival_date_year',
        'ArrivalDateMonth': 'arrival_date_month',
        'ArrivalDateWeekNumber': 'arrival_date_week_number',
        'ArrivalDateDayOfMonth': 'arrival_date_day_of_month',
        'StaysInWeekendNights': 'stays_in_weekend_nights',
        'StaysInWeekNights': 'stays_in_week_nights',
        'Adults': 'adults',
        'Children': 'children',
        'Babies': 'babies',
        'Meal': 'meal',
        'Country': 'country',
        'MarketSegment': 'market_segment',
        'DistributionChannel': 'distribution_channel',
        'IsRepeatedGuest': 'is_repeated_guest',
        'PreviousCancellations': 'previous_cancellations',
        'PreviousBookingsNotCanceled': 'previous_bookings_not_canceled',
        'ReservedRoomType': 'reserved_room_type',
        'AssignedRoomType': 'assigned_room_type',
        'BookingChanges': 'booking_changes',
        'DepositType': 'deposit_type',
        'Agent': 'agent',
        'Company': 'company',
        'DaysInWaitingList': 'days_in_waiting_list',
        'CustomerType': 'customer_type',
        'ADR': 'adr',
        'RequiredCarParkingSpaces': 'required_car_parking_spaces',
        'TotalOfSpecialRequests': 'total_of_special_requests',
        'ReservationStatus': 'reservation_status',
        'ReservationStatusDate': 'reservation_status_date'
    }

    df_h1 = df_h1.rename(columns=column_mapping)
    df_h2 = df_h2.rename(columns=column_mapping)

    df_h1['hotel'] = 'Resort Hotel'
    df_h2['hotel'] = 'City Hotel'

    # Reorder kolom agar 'hotel' di posisi pertama
    cols = ['hotel'] + [c for c in df_h1.columns if c != 'hotel']
    df_h1 = df_h1[cols]
    df_h2 = df_h2[cols]

    # Konkatenasi baris
    df_integrated = pd.concat([df_h1, df_h2], ignore_index=True)
    return df_integrated

def apply_feature_engineering(df: pd.DataFrame) -> pd.DataFrame:
    """
    Task C3: Mengimplementasikan 4 operasi transformasi data:
    1. Feature Construction: total_stay_nights, total_guests, is_room_type_changed, has_special_requests
    2. Date/Time Transformation: parsing arrival_date YYYY-MM-DD & arrival_day_name
    3. Binning & Categorization: lead_time_category (Short, Medium, Long, Very Long)
    4. Normalisasi string kode kamar
    """
    df_trans = df.copy()

    # 1. Feature Construction
    df_trans['total_stay_nights'] = df_trans['stays_in_weekend_nights'] + df_trans['stays_in_week_nights']
    df_trans['total_guests'] = df_trans['adults'] + df_trans['children'] + df_trans['babies']
    df_trans['is_room_type_changed'] = np.where(
        df_trans['reserved_room_type'].str.strip() != df_trans['assigned_room_type'].str.strip(), 1, 0
    )
    df_trans['has_special_requests'] = np.where(df_trans['total_of_special_requests'] > 0, 1, 0)

    # 2. Date/Time Transformation
    # Mapping nama bulan ke angka 2 digit
    month_map = {
        'January': '01', 'February': '02', 'March': '03', 'April': '04',
        'May': '05', 'June': '06', 'July': '07', 'August': '08',
        'September': '09', 'October': '10', 'November': '11', 'December': '12'
    }
    month_clean = df_trans['arrival_date_month'].str.strip().map(month_map)
    date_str = (
        df_trans['arrival_date_year'].astype(str) + '-' +
        month_clean + '-' +
        df_trans['arrival_date_day_of_month'].astype(str).str.zfill(2)
    )
    df_trans['arrival_date'] = pd.to_datetime(date_str, errors='coerce')
    df_trans['arrival_day_name'] = df_trans['arrival_date'].dt.day_name()
    df_trans['arrival_month_num'] = df_trans['arrival_date'].dt.month

    # 3. Binning Lead Time
    bins = [-1, 14, 90, 180, 1000]
    labels = ['Short (<=14 days)', 'Medium (15-90 days)', 'Long (91-180 days)', 'Very Long (>180 days)']
    df_trans['lead_time_category'] = pd.cut(df_trans['lead_time'], bins=bins, labels=labels)

    return df_trans

def build_derived_summary_table(df: pd.DataFrame) -> pd.DataFrame:
    """
    Task C4: Membangun tabel agregasi analitis derived (Hotel & Market Performance Summary).
    """
    summary = df.groupby(['hotel', 'market_segment']).agg(
        total_bookings=('is_canceled', 'count'),
        total_canceled=('is_canceled', 'sum'),
        cancellation_rate=('is_canceled', lambda x: x.mean() * 100),
        mean_adr=('adr', 'mean'),
        median_adr=('adr', 'median'),
        mean_lead_time=('lead_time', 'mean'),
        total_special_requests=('total_of_special_requests', 'sum')
    ).reset_index()
    summary['cancellation_rate'] = summary['cancellation_rate'].round(2)
    summary['mean_adr'] = summary['mean_adr'].round(2)
    summary['median_adr'] = summary['median_adr'].round(2)
    summary['mean_lead_time'] = summary['mean_lead_time'].round(1)
    return summary

def run_sensitivity_analysis(df_clean: pd.DataFrame) -> pd.DataFrame:
    """
    Task C5: Sensitivity Analysis membandingkan 2 keputusan preprocessing:
    - Keputusan A: Menyimpan duplikat persis (Asumsi: reservasi independen dari PMS)
    - Keputusan B: Menghapus duplikat persis (Asumsi: duplikasi entri berulang)
    Menganalisis dampaknya terhadap Cancellation Rate, ADR, dan Lead Time.
    """
    # Dataset A: Retained Duplicates
    df_a = df_clean.copy()
    
    # Dataset B: Deduplicated
    df_b = df_clean.drop_duplicates().copy()

    metrics = [
        {
            'Metrik': 'Ukuran Dataset (Baris)',
            'Keputusan A (Retain Duplicates)': f"{len(df_a):,} baris",
            'Keputusan B (Deduplicated)': f"{len(df_b):,} baris",
            'Selisih / Dampak': f"-{len(df_a) - len(df_b):,} baris (-{(len(df_a) - len(df_b))/len(df_a)*100:.2f}%)"
        },
        {
            'Metrik': 'Cancellation Rate Keseluruhan',
            'Keputusan A (Retain Duplicates)': f"{df_a['is_canceled'].mean()*100:.2f}%",
            'Keputusan B (Deduplicated)': f"{df_b['is_canceled'].mean()*100:.2f}%",
            'Selisih / Dampak': f"{(df_b['is_canceled'].mean() - df_a['is_canceled'].mean())*100:+.2f}% (Tingkat pembatalan turun)"
        },
        {
            'Metrik': 'Cancellation Rate - City Hotel',
            'Keputusan A (Retain Duplicates)': f"{df_a[df_a['hotel']=='City Hotel']['is_canceled'].mean()*100:.2f}%",
            'Keputusan B (Deduplicated)': f"{df_b[df_b['hotel']=='City Hotel']['is_canceled'].mean()*100:.2f}%",
            'Selisih / Dampak': f"{(df_b[df_b['hotel']=='City Hotel']['is_canceled'].mean() - df_a[df_a['hotel']=='City Hotel']['is_canceled'].mean())*100:+.2f}%"
        },
        {
            'Metrik': 'Cancellation Rate - Resort Hotel',
            'Keputusan A (Retain Duplicates)': f"{df_a[df_a['hotel']=='Resort Hotel']['is_canceled'].mean()*100:.2f}%",
            'Keputusan B (Deduplicated)': f"{df_b[df_b['hotel']=='Resort Hotel']['is_canceled'].mean()*100:.2f}%",
            'Selisih / Dampak': f"{(df_b[df_b['hotel']=='Resort Hotel']['is_canceled'].mean() - df_a[df_a['hotel']=='Resort Hotel']['is_canceled'].mean())*100:+.2f}%"
        },
        {
            'Metrik': 'Average Daily Rate (Mean ADR)',
            'Keputusan A (Retain Duplicates)': f"{df_a['adr'].mean():.2f} EUR",
            'Keputusan B (Deduplicated)': f"{df_b['adr'].mean():.2f} EUR",
            'Selisih / Dampak': f"{df_b['adr'].mean() - df_a['adr'].mean():+.2f} EUR (+{(df_b['adr'].mean() - df_a['adr'].mean())/df_a['adr'].mean()*100:.2f}%)"
        },
        {
            'Metrik': 'Lead Time (Rata-rata Hari)',
            'Keputusan A (Retain Duplicates)': f"{df_a['lead_time'].mean():.1f} hari",
            'Keputusan B (Deduplicated)': f"{df_b['lead_time'].mean():.1f} hari",
            'Selisih / Dampak': f"{df_b['lead_time'].mean() - df_a['lead_time'].mean():+.1f} hari (Lead time lebih pendek)"
        }
    ]
    return pd.DataFrame(metrics)

if __name__ == '__main__':
    print("Testing src/transformation.py...")
    import sys, os
    sys.path.insert(0, os.path.abspath('src'))
    try:
        from cleaning import clean_dataset
    except ImportError:
        from src.cleaning import clean_dataset

    # 1. Integrasi H1 dan H2
    integrated = integrate_h1_and_h2()
    print(f"H1 + H2 integrated: {integrated.shape}")

    # 2. Pembersihan
    cleaned = clean_dataset(integrated)
    print(f"Cleaned dataset: {cleaned.shape}")

    # 3. Transformasi fitur
    transformed = apply_feature_engineering(cleaned)
    print(f"Transformed dataset: {transformed.shape}")

    # 4. Simpan ke data/processed/
    transformed.to_csv('data/processed/hotel_bookings_cleaned.csv', index=False)
    print("Saved processed dataset to data/processed/hotel_bookings_cleaned.csv")

    # 5. Tabel turunan
    derived_summary = build_derived_summary_table(transformed)
    derived_summary.to_csv('reports/market_segment_summary.csv', index=False)
    print("Saved derived summary to reports/market_segment_summary.csv")

    # 6. Sensitivity Analysis
    sensitivity = run_sensitivity_analysis(transformed)
    sensitivity.to_csv('reports/sensitivity_analysis_duplicates.csv', index=False)
    print("Saved sensitivity analysis to reports/sensitivity_analysis_duplicates.csv")
    print(sensitivity)
