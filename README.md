# Netflix Movies and TV Shows — Data Cleaning & Preprocessing

## Dataset
- **Name:** Netflix Movies and TV Shows (`netflix_titles.csv`)
- **Source:** [Kaggle — Netflix Movies and TV Shows](https://www.kaggle.com/datasets/shivamb/netflix-shows) (also mirrored in [TidyTuesday 2021-04-20](https://raw.githubusercontent.com/rfordatascience/tidytuesday/master/data/2021/2021-04-20/netflix_titles.csv))
- **Size:** 7,787 rows × 12 columns

## Tools Used
- **Python 3.12**
- **Pandas** (data loading, inspection, cleaning, datetime parsing, and CSV export)
- **NumPy** (numerical operations)
- **Matplotlib** (boxplot visualization for outlier inspection)
- **Antigravity AI Assistant** (used to structure the cleaning pipeline, documentation, and verification)

## Project Structure
- `netflix-movies-and-tv-shows_(1).ipynb` — Reference exploratory notebook
- `netflix_titles.csv` — Original Kaggle/TidyTuesday Netflix dataset
- `cleaned_data_without_data.csv` — Header-only CSV (`0` rows × `12` columns)
- `raw_data_with_mistakes.csv` — Raw input dataset with intentional mistakes (missing ID, duplicates, inconsistent casing/whitespace, country variants)
- `cleaning_script.py` — End-to-end Python cleaning script with comments explaining each decision
- `cleaned_data.csv` — Final cleaned solution dataset (`7,786` rows × `12` columns, `0` nulls, standardized text, `dd-mm-yyyy` dates)
- `outliers_boxplot.png` — Boxplot visualization of `release_year`
- `CHANGES_SUMMARY.md` — Detailed log of every change with before/after row and column counts
- `README.md` — Project overview, run instructions, and interview Q&A

## How to Run
1. Make sure Python 3 and the required free libraries are installed:
   ```bash
   pip install pandas numpy matplotlib
   ```
2. Run the cleaning script from the project folder:
   ```bash
   python cleaning_script.py
   ```
3. The script prints each inspection step to the terminal and outputs `cleaned_data.csv` and `outliers_boxplot.png`.

## Approach
The script follows a repeatable 9-step pipeline:
1. Load `netflix_titles.csv` and print shape, column names, data types, and null counts.
2. Inspect for exact duplicate rows and leading/trailing whitespace or inconsistent text values.
3. Handle missing values per column (`"Unknown"` placeholder for `director` and `cast`; mode for `country`, `date_added`, and `rating`; drop if unique ID/title is missing).
4. Remove exact duplicate rows and report how many were dropped.
5. Standardize text columns (trim whitespace, consistent casing for `type` and `rating`, and country variant mapping).
6. Ensure all column headers use lowercase `snake_case`.
7. Fix data types (`release_year` as `int64`, `date_added` parsed as `datetime` and exported in `dd-mm-yyyy` format).
8. Detect outliers in `release_year` using the IQR method (`1.5 × IQR`) and keep valid historical titles rather than deleting them.
9. Export the cleaned dataset to `cleaned_data.csv`.

---

## Interview Q&A (In My Own Words)

### How I handle missing values
First, I check where nulls exist using `.isnull().sum()`. Then I choose a strategy based on what each column means: if a unique identifier like `show_id` or `title` is missing, I drop the row; for text fields with many missing entries like `director` or `cast`, I fill them with `"Unknown"` so I don't throw away thousands of valid records; and for low-missingness categorical fields like `country`, `rating`, or `date_added`, I fill with the mode (the most common value).

### How I treat duplicates
I check for exact duplicate rows using `.duplicated().sum()`. If duplicates exist, I remove them with `.drop_duplicates()` and log how many rows were dropped so the same movie or show isn't counted twice in analysis.

### The difference between `dropna()` and `fillna()`
`dropna()` deletes rows (or columns) that have missing values, which is quick but can shrink your dataset if many rows have nulls (for example, dropping missing `director` values here would remove over 30% of the Netflix catalog). `fillna()` keeps those rows and replaces the missing values with a sensible placeholder, mean, median, or mode so we preserve the rest of the data.

### What outliers are and why they matter
Outliers are values that fall far outside the typical range of a column—for example, flagged by the IQR rule (below `Q1 - 1.5 * IQR` or above `Q3 + 1.5 * IQR`). They matter because extreme values can skew averages, charts, and models. However, I never delete outliers blindly: in this dataset, `release_year` values from `1925` to `2005` are flagged as IQR outliers because most Netflix titles are newer, but they are real classic movies and shows, not typos, so I keep them.

### How I check data quality
I check data quality across five areas: completeness (checking nulls with `.isnull().sum()`), uniqueness (checking duplicates with `.duplicated().sum()`), consistency (trimming extra whitespace and standardizing text casing), validity (ensuring years are integers and dates parse cleanly), and uniformity (clean `snake_case` headers and consistent `dd-mm-yyyy` date formatting).
