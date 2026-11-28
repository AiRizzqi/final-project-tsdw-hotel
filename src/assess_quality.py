import pandas as pd
import numpy as np

def run_assessment():
    df = pd.read_csv('data/raw/hotels.csv')
    n_total = len(df)
    print(f"Total observations: {n_total}")

    # 1. Missing Values
    print("\n--- 1. MISSING VALUES ---")
    null_counts = df.isnull().sum()
    null_pct = (null_counts / n_total) * 100
    missing_df = pd.DataFrame({'null_count': null_counts, 'null_pct': null_pct})
    print(missing_df[missing_df['null_count'] > 0])

    # 2. Duplicates
    print("\n--- 2. DUPLICATES ---")
    exact_dup_count = df.duplicated().sum()
    print(f"Exact duplicates: {exact_dup_count} ({exact_dup_count/n_total*100:.2f}%)")

    # 3. Invalid Values
    print("\n--- 3. INVALID VALUES ---")
    zero_guests = ((df['adults'] == 0) & (df['children'] == 0) & (df['babies'] == 0)).sum()
    print(f"Zero guests (adults=children=babies=0): {zero_guests} ({zero_guests/n_total*100:.2f}%)")
    neg_adr = (df['adr'] < 0).sum()
    zero_adr = (df['adr'] == 0).sum()
    print(f"Negative ADR: {neg_adr}, Zero ADR: {zero_adr}")
    zero_nights = ((df['stays_in_weekend_nights'] == 0) & (df['stays_in_week_nights'] == 0)).sum()
    print(f"Zero total nights: {zero_nights} ({zero_nights/n_total*100:.2f}%)")

    # 4. Inconsistent Categories
    print("\n--- 4. INCONSISTENT CATEGORIES ---")
    print("Meal counts:\n", df['meal'].value_counts())
    print("Market Segment Undefined:", (df['market_segment'] == 'Undefined').sum())
    print("Distribution Channel Undefined:", (df['distribution_channel'] == 'Undefined').sum())

    # 5. Outliers
    print("\n--- 5. OUTLIERS ---")
    print("ADR summary:\n", df['adr'].describe())
    outlier_adr = (df['adr'] > 1000).sum()
    print(f"ADR > 1000: {outlier_adr}")
    print("Adults max:", df['adults'].max(), "values > 10:", (df['adults'] > 10).sum())
    print("Babies max:", df['babies'].max(), "values > 5:", (df['babies'] > 5).sum())

    # 6. Quantitative Indicators
    total_cells = df.size
    total_null_cells = df.isnull().sum().sum()
    completeness = ((total_cells - total_null_cells) / total_cells) * 100
    uniqueness = ((n_total - exact_dup_count) / n_total) * 100
    valid_records = ((df['adults'] + df['children'].fillna(0) + df['babies'] > 0) & (df['adr'] >= 0)).sum()
    validity = (valid_records / n_total) * 100
    consistent_records = (~df['meal'].isin(['Undefined']) & ~df['market_segment'].isin(['Undefined']) & ~df['distribution_channel'].isin(['Undefined'])).sum()
    consistency = (consistent_records / n_total) * 100

    print("\n--- QUANTITATIVE QUALITY INDICATORS (BASELINE RAW DATA) ---")
    print(f"1. Completeness Score : {completeness:.2f}%")
    print(f"2. Uniqueness Ratio   : {uniqueness:.2f}%")
    print(f"3. Validity Rate      : {validity:.2f}%")
    print(f"4. Consistency Index  : {consistency:.2f}%")

if __name__ == '__main__':
    run_assessment()
