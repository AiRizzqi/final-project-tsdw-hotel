import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

def generate_figures():
    df = pd.read_csv('data/raw/hotels.csv')
    
    # 1. Missing Values Bar Chart
    missing = df.isnull().sum()
    missing = missing[missing > 0].sort_values(ascending=False)
    missing_pct = (missing / len(df)) * 100

    fig, ax = plt.subplots(figsize=(8, 4.5), dpi=200)
    bars = ax.bar(missing.index, missing_pct, color=['#E53E3E', '#DD6B20', '#3182CE', '#38A169'], edgecolor='black', alpha=0.85)
    ax.set_title('Persentase Missing Values per Kolom (Raw Data)', fontsize=12, fontweight='bold', pad=12)
    ax.set_ylabel('Persentase Missing (%)', fontsize=10)
    ax.set_ylim(0, 105)
    for bar in bars:
        h = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2., h + 2, f'{h:.2f}%\n({int(missing[bar.get_x()]):,} rows)' if False else f'{h:.2f}%', 
                ha='center', va='bottom', fontsize=9, fontweight='bold')
    plt.tight_layout()
    plt.savefig('figures/missing_values_bar.png')
    plt.close()

    # 2. ADR Outlier & Boxplot
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.5), dpi=200)
    ax1.boxplot(df['adr'], vert=True, patch_artist=True, boxprops=dict(facecolor='#FEB2B2', color='#C53030'))
    ax1.set_title('Boxplot ADR (Sebelum Penanganan Outlier 5400)', fontsize=10, fontweight='bold')
    ax1.set_ylabel('ADR (Euro)', fontsize=9)
    ax1.annotate('Outlier Ekstrem: 5,400 EUR', xy=(1, 5400), xytext=(1.1, 4500),
                 arrowprops=dict(facecolor='#C53030', shrink=0.05, width=1, headwidth=5),
                 fontsize=9, color='#C53030', fontweight='bold')

    filtered_adr = df[(df['adr'] >= 0) & (df['adr'] <= 500)]['adr']
    ax2.hist(filtered_adr, bins=50, color='#3182CE', edgecolor='black', alpha=0.75)
    ax2.set_title('Distribusi ADR Normal (Rentang 0 - 500 EUR)', fontsize=10, fontweight='bold')
    ax2.set_xlabel('ADR (Euro)', fontsize=9)
    ax2.set_ylabel('Frekuensi', fontsize=9)
    plt.tight_layout()
    plt.savefig('figures/adr_outlier_distribution.png')
    plt.close()

    # 3. Baseline Data Quality Indicators Bar Chart
    indicators = ['Completeness', 'Uniqueness', 'Validity', 'Consistency']
    scores = [96.61, 73.20, 99.85, 99.02]
    colors = ['#4299E1', '#F6AD55', '#48BB78', '#9F7AEA']

    fig, ax = plt.subplots(figsize=(7, 4), dpi=200)
    bars = ax.bar(indicators, scores, color=colors, edgecolor='black', alpha=0.85, width=0.55)
    ax.set_title('4 Indikator Kuantitatif Kualitas Data (Baseline Raw Data)', fontsize=11, fontweight='bold', pad=12)
    ax.set_ylabel('Skor Kualitas (%)', fontsize=9)
    ax.set_ylim(0, 115)
    for bar in bars:
        h = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2., h + 2, f'{h:.2f}%', ha='center', va='bottom', fontsize=9, fontweight='bold')
    ax.axhline(100, color='gray', linestyle='--', linewidth=0.8)
    plt.tight_layout()
    plt.savefig('figures/quality_indicators_bar.png')
    plt.close()

    print('Task B figures generated successfully in figures/')

if __name__ == '__main__':
    generate_figures()
