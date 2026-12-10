# Changes Summary — Netflix Movies and TV Shows Data Cleaning

## Dataset Overview
- **Original dataset:** `netflix_titles.csv`
- **Header-only template:** `cleaned_data_without_data.csv` (column headers only, `0` rows × `12` columns)
- **Input file (raw with mistakes):** `raw_data_with_mistakes.csv` (`7,792` rows × `12` columns)
- **Output file (solution after cleaning):** `cleaned_data.csv` (`7,786` rows × `12` columns)

---

## Step-by-Step Changes Made

| Step | Check / Operation | Findings & Action Taken |
| :--- | :--- | :--- |
| **1. Initial Inspection** | Shape, columns, dtypes, null counts | Loaded `(7792, 12)` dataset with `1` numeric column (`release_year`: `int64`) and `11` string columns. Found `3,634` total nulls across 6 columns: `show_id` (`1`), `director` (`2,390`), `cast` (`719`), `country` (`507`), `date_added` (`10`), and `rating` (`7`). |
| **2. Duplicate & Text Inspection** | Checked exact duplicates, whitespace, and casing | Found `5` exact duplicate rows. Detected leading/trailing whitespace in `date_added` (`88`), `title` (`1`), `type` (`1`), `country` (`1`), and `rating` (`1`). Found inconsistent casing/variants in `type` (`' tv show '`, `'MOVIE'`), `rating` (`' tv-ma '`, `'pg-13'`), and `country` (`'USA'`, `' U.S.A. '`, `'usa'`, `'UK'`). |
| **3. Missing Values** | Applied column-specific imputation/drop rules | • `show_id`: dropped `1` row with missing ID<br>• `director`: filled `2,390` nulls with `"Unknown"`<br>• `cast`: filled `719` nulls with `"Unknown"`<br>• `country`: filled `507` nulls with mode (`"United States"`)<br>• `date_added`: stripped whitespace, filled `10` nulls with mode<br>• `rating`: filled `7` nulls with mode (`"TV-MA"`)<br>Total nulls reduced from `3,634` to `0`. |
| **4. Duplicate Removal** | `df.drop_duplicates()` | Removed `5` exact duplicate rows (`7,791` → `7,786` rows). |
| **5. Text Standardization** | Whitespace trim, casing, variant map | Trimmed whitespace across all text columns; standardized `type` to `['TV Show', 'Movie']` and `rating` to uppercase; mapped `USA`/`U.S.A.`/`usa` → `United States` and `UK` → `United Kingdom`. |
| **6. Column Renaming** | Normalized headers to `snake_case` | Verified all 12 column names are lowercase `snake_case`: `show_id`, `type`, `title`, `director`, `cast`, `country`, `date_added`, `release_year`, `rating`, `duration`, `listed_in`, `description`. |
| **7. Data Types & Dates** | Enforced types & formatted dates | Cast `release_year` to `int64`. Parsed `date_added` to `datetime64` (`0` parse errors) and formatted all dates as `dd-mm-yyyy` (e.g., `14-08-2020`). |
| **8. Outlier Detection (IQR)** | Checked `release_year` via `1.5 × IQR` | `release_year`: `Q1 = 2013.00`, `Q3 = 2018.00`, `IQR = 5.00`, Bounds = `[2005.50, 2025.50]`, Outliers = `745` (ranging from `1925` to `2005`).<br>**Decision:** Retained all `745` outliers because older release years represent legitimate classic movies and TV shows rather than data-entry errors. Visualized in `outliers_boxplot.png`. |
| **9. Export** | Saved cleaned dataset | Exported `cleaned_data.csv` with `index=False` (`7,786` rows × `12` columns). |
