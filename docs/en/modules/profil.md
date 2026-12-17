# `profil.py` – dataset characterisation (Task 1 / Stage 1)

**Purpose.** Holds the textual description of the dataset (source, variables, research questions)
and builds the profile used in the documentation. File length: 65 lines. Depends on `pandas`, `config`.

| Lines | Code | What it does |
|---|---|---|
| 8–15 | `ZRODLO` | Dict with the source: name, UCI repository ID 45, URL, authors, licence (CC BY 4.0), file name. |
| 17–33 | `OPIS_ZMIENNYCH` | List of tuples: UCI column, project name, description, type, value range – the 14 variables. |
| 35–41 | `PYTANIA_BADAWCZE` | The five research questions (sex/age, differences between age groups, blood pressure/cholesterol, strongest variables, model accuracy). |
| 43–44 | `CEL_ANALIZY` | One-sentence goal of the analysis. |
| 47–49 | `tabela_opisu_zmiennych()` | Turns `OPIS_ZMIENNYCH` into a DataFrame with named columns. |
| 52–56 | `tabela_plec_wiek(df)` | `groupby(["plec_opis", "grupa_wiekowa"])` → `liczba` (size) and `chorzy` (sum of `choroba`); `odsetek_chorych` = share × 100, rounded. `observed=False` keeps empty groups. |
| 59–65 | `profil_datasetu(raw, df)` | Dict with source, goal, row/column counts, column names, distribution of `num` and of sex, age min/max/mean and the research questions. Used by Task 1 script and saved to `results.json`. |
