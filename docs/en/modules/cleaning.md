# `cleaning.py` – generic data-cleaning functions (Task 2)

**Purpose.** Dataset-independent functions: missing values, duplicates, text normalisation,
invalid values and outliers. Used by `sales.py` (shop sales) and `heart_data.py` (heart disease).
File length: 109 lines. Depends on `numpy`, `pandas`, `unicodedata`.

## Line-by-line walkthrough

| Lines | Code | What it does |
|---|---|---|
| 8–11 | imports | `unicodedata` (accent handling), `numpy`, `pandas`. |
| 13 | `_PL_ASCII = str.maketrans("ąćęłńóśźż", "acelnoszz")` | Translation table that turns Polish letters into ASCII (needed because `ł` has no Unicode decomposition). |
| 14 | `_OGONKI` | Set of Polish diacritic letters (lower and upper case); used to prefer the "correct" spelling. |
| 18–23 | `raport_brakow(df)` | `isnull().sum()` counts NaN per column; percentage = count / rows × 100; returns only columns with at least one gap, sorted descending. |
| 26–31 | `zamien_wartosc_na_nan(df, wartosc, kolumny)` | Copies the frame and replaces a "missing" code (default `-9`, used in raw UCI files) with `NaN` in the chosen columns. |
| 34–39 | `uzupelnij_mediana(s, grupy)` | Fills gaps with the median. Without `grupy`: global median. With `grupy`: median **within each group** (`groupby(...).transform("median")`), and if a group has no value at all the global median is the fallback (second `fillna`). |
| 42–45 | `uzupelnij_moda(s)` | Fills gaps with the mode (most frequent value) and returns both the filled Series and the value used (needed for the report: `ca = 0`, `thal = 3`). |
| 49–54 | `usun_duplikaty(df, subset)` | Counts duplicates (`duplicated(subset=…)`), drops them keeping the first occurrence, resets the index and returns `{przed, duplikaty, po}`. `subset` lets you compare only chosen columns – crucial for the sales data, where repeated purchases differ in `id` and date. |
| 58–61 | `_klucz(tekst)` | Comparison key: strip spaces → `casefold()` (lower case) → Polish→ASCII → Unicode NFKD decomposition with combining marks removed. `Kraków`, `Krakow`, `kraków` all become `krakow`. |
| 64–81 | `ujednolic_kategorie(serie, mapowanie)` | Unifies spelling variants. 71: strip whitespace; 72–73: apply an explicit mapping first (wins over automatic rules); 74–80: group values by `_klucz`, and inside each group choose the canonical form – the variant **with Polish letters** if any, otherwise the most frequent – capitalised; 81: map every value to its canonical form (non-strings such as NaN stay untouched). |
| 85–92 | `maska_poza_zakresem(s, dolna, gorna)` | Boolean mask of values outside `[dolna, gorna]`; either bound can be `None`. Starts from an all-`False` Series and ORs (`\|=`) each condition. |
| 95–99 | `granice_iqr(s, k)` | Outlier limits `Q1 − k·IQR` and `Q3 + k·IQR` (default `k = 1.5`, Tukey's rule). |
| 102–109 | `odstajace_iqr(s, k)` | Summary dict: limits, number and percentage of outliers, min and max outlier (`None` if there are none). |
