"""
Data Cleaning and Preprocessing Script
Dataset: netflix_titles.csv (Netflix Movies and TV Shows)
Tools: Python, Pandas, NumPy, Matplotlib
"""

import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

# Use the directory where this script resides so paths work regardless of CWD
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
RAW_DATA_PATH = os.path.join(BASE_DIR, "raw_data_with_mistakes.csv")
CLEANED_DATA_PATH = os.path.join(BASE_DIR, "cleaned_data.csv")
PLOT_PATH = os.path.join(BASE_DIR, "outliers_boxplot.png")


def main() -> None:
    print("=" * 60)
    print("STEP 1: LOAD DATA & INITIAL INSPECTION")
    print("=" * 60)
    df = pd.read_csv(RAW_DATA_PATH)
    initial_rows, initial_cols = df.shape

    print(f"Dataset shape (rows, columns): {df.shape}")
    print(f"Column names: {df.columns.tolist()}")
    print("\nData types:")
    print(df.dtypes)
    print("\nNull count per column:")
    print(df.isnull().sum())

    print("\n" + "=" * 60)
    print("STEP 2: INSPECT DUPLICATES & INCONSISTENT TEXT")
    print("=" * 60)
    exact_dupes = int(df.duplicated().sum())
    print(f"Exact duplicate rows found: {exact_dupes}")

    # Check for leading/trailing whitespace in text columns (common in date_added, title, etc.)
    text_cols = df.select_dtypes(include=["object", "string"]).columns.tolist()
    for col in text_cols:
        non_null = df[col].dropna().astype(str)
        ws_count = int((non_null != non_null.str.strip()).sum())
        if ws_count > 0:
            print(f"Column '{col}' has {ws_count} values with leading/trailing whitespace.")

    print(f"Unique 'type' values: {df['type'].dropna().unique().tolist()}")
    print(f"Unique 'rating' values: {df['rating'].dropna().unique().tolist()}")

    print("\n" + "=" * 60)
    print("STEP 3: HANDLE MISSING VALUES")
    print("=" * 60)
    # Strategy per column:
    # - show_id, title: Drop rows if missing, since they uniquely identify each title.
    # - director (2,389 nulls, ~30.7%): Fill with placeholder "Unknown" because
    #   director names cannot be reliably guessed and dropping 30% of rows would
    #   discard valuable catalog records.
    # - cast (718 nulls, ~9.2%): Fill with placeholder "Unknown" (common for
    #   documentaries and stand-up specials) to retain all rows.
    # - country (507 nulls, ~6.5%): Fill with mode (most frequent country) to
    #   preserve dataset size for regional analysis.
    # - date_added (10 nulls, ~0.13%): Fill with mode (most frequent date) after
    #   stripping whitespace so all rows have a valid date for datetime conversion.
    # - rating (7 nulls, ~0.09%): Fill with mode (most frequent rating, "TV-MA")
    #   because missingness is negligible (<0.1%).
    nulls_before = df.isnull().sum().to_dict()

    if df["show_id"].isnull().any() or df["title"].isnull().any():
        df = df.dropna(subset=["show_id", "title"])

    df["director"] = df["director"].fillna("Unknown")
    df["cast"] = df["cast"].fillna("Unknown")

    if df["country"].isnull().any():
        df["country"] = df["country"].fillna(df["country"].mode()[0])

    # Strip whitespace on date_added before computing mode so mode is clean
    df["date_added"] = df["date_added"].astype("string").str.strip()
    if df["date_added"].isnull().any():
        df["date_added"] = df["date_added"].fillna(df["date_added"].mode()[0])

    if df["rating"].isnull().any():
        df["rating"] = df["rating"].fillna(df["rating"].mode()[0])

    print("Null counts before handling:", nulls_before)
    print("Null counts after handling: ", df.isnull().sum().to_dict())

    print("\n" + "=" * 60)
    print("STEP 4: REMOVE DUPLICATE ROWS")
    print("=" * 60)
    rows_before_dedup = len(df)
    df = df.drop_duplicates().reset_index(drop=True)
    duplicates_removed = rows_before_dedup - len(df)
    print(f"Duplicate rows removed: {duplicates_removed}")

    print("\n" + "=" * 60)
    print("STEP 5: STANDARDIZE TEXT COLUMNS")
    print("=" * 60)
    # Trim leading/trailing whitespace across all text columns
    for col in df.select_dtypes(include=["object", "string"]).columns:
        df[col] = df[col].astype(str).str.strip()

    # Standardize casing for categorical columns:
    # - type: Title Case ('Movie', 'TV Show') with 'Tv Show' normalized to 'TV Show'
    # - rating: Uppercase (e.g., 'TV-MA', 'PG-13', 'R')
    # - country: Map common variant spellings if present (e.g., USA/U.S.A. -> United States)
    df["type"] = df["type"].str.title().replace({"Tv Show": "TV Show"})
    df["rating"] = df["rating"].str.upper()

    country_variants = {
        "USA": "United States",
        "U.S.A.": "United States",
        "usa": "United States",
        "United_states": "United States",
        "UK": "United Kingdom",
        "U.K.": "United Kingdom",
    }
    df["country"] = df["country"].replace(country_variants)

    print(f"Standardized 'type' values: {df['type'].unique().tolist()}")
    print(f"Standardized 'rating' values: {df['rating'].unique().tolist()}")
    print(f"Top 5 'country' values:\n{df['country'].value_counts().head(5).to_string()}")

    print("\n" + "=" * 60)
    print("STEP 6: RENAME COLUMN HEADERS TO SNAKE_CASE")
    print("=" * 60)
    # Convert all column headers to lowercase with underscores instead of spaces
    df.columns = [
        col.strip().lower().replace(" ", "_").replace("-", "_")
        for col in df.columns
    ]
    print(f"Renamed columns: {df.columns.tolist()}")

    print("\n" + "=" * 60)
    print("STEP 7: FIX DATA TYPES & DATE FORMATS")
    print("=" * 60)
    # Convert numeric column release_year explicitly to int64
    df["release_year"] = pd.to_numeric(df["release_year"], errors="coerce").astype("int64")

    # Convert date_added to datetime, then format as dd-mm-yyyy for export
    df["date_added"] = pd.to_datetime(df["date_added"], errors="coerce")
    print(f"Parsed 'date_added' dtype: {df['date_added'].dtype} (nulls: {df['date_added'].isnull().sum()})")
    df["date_added"] = df["date_added"].dt.strftime("%d-%m-%Y")

    print("Updated data types:")
    print(df.dtypes)
    print("\nSample formatted 'date_added' values:", df["date_added"].head(5).tolist())

    print("\n" + "=" * 60)
    print("STEP 8: CHECK FOR OUTLIERS (IQR METHOD)")
    print("=" * 60)
    # Check numeric columns using the IQR method (1.5 * IQR).
    # Policy: Report outliers, but do NOT delete them unless there is a clear
    # data-entry error (e.g., future year > current year or negative year).
    numeric_cols = ["release_year"]
    for col in numeric_cols:
        q1 = float(df[col].quantile(0.25))
        q3 = float(df[col].quantile(0.75))
        iqr = q3 - q1
        lower_bound = q1 - 1.5 * iqr
        upper_bound = q3 + 1.5 * iqr

        outliers = df[(df[col] < lower_bound) | (df[col] > upper_bound)]
        print(
            f"{col}: Q1={q1:.2f}, Q3={q3:.2f}, IQR={iqr:.2f}, "
            f"Bounds=[{lower_bound:.2f}, {upper_bound:.2f}], "
            f"Outliers={len(outliers)}"
        )
        if not outliers.empty:
            print(
                f"  Min/Max outlier values in '{col}': "
                f"{int(outliers[col].min())} to {int(outliers[col].max())}"
            )
            print(
                "  Decision: Kept in dataset — older release years represent valid "
                "classic movies and TV shows, not data-entry errors."
            )

    # Generate boxplot for visual inspection using matplotlib
    fig, ax = plt.subplots(figsize=(6, 4))
    ax.boxplot(df["release_year"].dropna(), orientation="vertical")
    ax.set_title("Netflix Titles — release_year Distribution & Outliers (IQR)")
    ax.set_ylabel("Release Year")
    ax.grid(axis="y", linestyle="--", alpha=0.5)
    plt.tight_layout()
    plt.savefig(PLOT_PATH, dpi=150)
    plt.close(fig)
    print(f"\nSaved outlier boxplot to: {PLOT_PATH}")

    print("\n" + "=" * 60)
    print("STEP 9: SAVE CLEANED DATASET")
    print("=" * 60)
    df.to_csv(CLEANED_DATA_PATH, index=False)
    final_rows, final_cols = df.shape
    print(f"Saved cleaned dataset to: {CLEANED_DATA_PATH}")
    print(f"Before shape: ({initial_rows}, {initial_cols})")
    print(f"After shape:  ({final_rows}, {final_cols})")


if __name__ == "__main__":
    main()
