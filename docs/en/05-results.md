# 5. Results (version 1.0.0, seed 42)

All values come from `outputs/results.json`; tests in `tests/` guard them.

## Cleveland data (303 patients)
| Quantity | Value |
|---|---|
| Patients / sick | 303 / 139 (45.9 %) |
| Men / women | 206 / 97; age 29–77 |
| Imputed values | `ca` → 0, `thal` → 3 (6 rows) |
| Sick men / sick women | 55.3 % / 25.8 % |
| χ² sex × disease | 23.22, p < 0.001, Cramér's V = 0.28 |
| Strongest correlation with disease | number of vessels, r = 0.46 |
| Men 55+ and sick / women 60+ | 72 / 39 |

## Task 2 – shop sales
| Quantity | Value |
|---|---|
| Rows before → after | 20 → 17 (3 repeated purchases: ids 12, 16, 20) |
| Missing values before → after | 3 → 0 |
| Unique categories / cities before → after | 7 → 4 / 12 → 6 |
| Mean price | 1 168.94 → 894.70 PLN |
| Total sales value | 24 459.66 PLN |
| IQR price limits | −1 025.01 … 2 054.99; outliers (kept): Laptop 3 499.99, Rower 4 500, Telefon 2 499.99 |

## Task 3 – four centres (899 patients)
495 sick (55.1 %); sick women 23.9 %, sick men 63.3 %; 216 patients over 60; pain type 4: 485 patients (78.6 % sick);
cholesterol > 240 and pressure > 140: 86 patients (69.8 % sick); 23 cholesterol outliers.

## Task 4 – shop sales charts (150 orders)
Total 317 255.58 PLN; best category Komputery 122 598.26 PLN (38.6 %); best month May (61 165.28 PLN), worst June
(9 759.66 PLN); payments: cash 30.0 %, BLIK 26.0 %, transfer 22.7 %, card 21.3 %; price vs quantity r = 0.07 (no relation).

## Task 5 – `sklep_internetowy` database (SQL)
| Quantity | Value |
|---|---|
| Rows | Klienci 12, Produkty 16, Zamowienia 24, Szczegoly_Zamowienia 47, Platnosci 21; foreign-key violations 0 |
| Products over 100 PLN / categories with > 3 products | 11 of 16 / Akcesoria and Elektronika (5 each) |
| Orders / mean product price / total sales | 24 / 514.63 PLN / 21 124.00 PLN |
| Cheapest / most expensive product | Kabel USB-C 2 m 29.00 PLN / Laptop ProBook 15 3 499.00 PLN |
| Customers with more than 2 orders | Anna Kowalska (4), Tomasz Lewandowski (3), Piotr Nowak (3), Michał Wójcik (3) |
| Three best-selling products | Kabel USB-C 2 m (12 pcs), Słuchawki bezprzewodowe (7), Mysz bezprzewodowa (6) |
| Customer with the highest order value | Tomasz Lewandowski, 5 700.00 PLN (then Anna Kowalska 4 238.00 PLN) |

## Laboratory 6 – regression and classification
| Quantity | Value |
|---|---|
| Data for regression | 899 patients → 841 after removing 4 duplicates and 54 rows without the target `tetno_max`; split 672 / 169 |
| Linear regression (test) | MAE 15.54, RMSE 19.83 beats/min, R² 0.402 |
| RMSE / R²: linear / forest / tree | 19.83 / 0.402 · 20.65 / 0.351 · 29.69 / −0.341 → best: linear regression |
| Tree overfitting | depth 15: R² train 0.96, test −0.32 (best test R² 0.31 at depth 4) |
| Iris accuracy (test, 30 samples) | logistic regression 0.9333, KNN 0.9333, tree 0.9333, forest 0.9000 |
| KNN 5-fold CV before / after GridSearchCV | 0.9583 → 0.9667 (`n_neighbors=3`, `uniform`, `p=2`); test accuracy 0.9333 unchanged |

## Stage 6 – classification (train 242 / test 61)
| Model | Remark |
|---|---|
| Best by CV ROC AUC | logistic regression, 0.916 |
| Test set, logistic regression | accuracy 0.869, recall 0.929, ROC AUC 0.958; TN 27, FP 6, FN 2, TP 26 |
| Tuned random forest | accuracy 0.885, F1 0.881, ROC AUC 0.951 |

The model is trained on a tiny data set and is **not** a medical tool.

## Stage 7 – Big Data
DataFrame memory 54.2 KB → 7.9 KB after type optimisation (−85.4 %). With 3.03 million rows (≈ 75 MB CSV) full-file pandas
peaks near 570 MB of RAM, pandas with `chunksize` near 190–198 MB. Exact figures vary by computer and are stored in the JSON.

## Tests
`python -m pytest -q` → 36 passed in about 1–2 s.
