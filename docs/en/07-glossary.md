# 7. Glossary

## Polish identifiers → English
| Polish | English | Polish | English |
|---|---|---|---|
| `wiek` | age | `choroba` | disease (0/1) |
| `plec` | sex | `chorzy` | sick patients |
| `typ_bolu` | chest-pain type | `odsetek_chorych` | percentage of sick |
| `cisnienie_spocz` | resting blood pressure | `liczba_naczyn` | number of vessels |
| `cholesterol` | cholesterol | `grupa_wiekowa` | age group |
| `cukier_na_czczo` | fasting blood sugar | `osrodek` | (medical) centre |
| `tetno_max` | maximum heart rate | `wczytaj_…` | load … |
| `dlawica_wysilkowa` | exercise angina | `przygotuj_…` | prepare … |
| `nachylenie_st` | ST slope | `oczysc_…` | clean … |
| `ekg_spocz` | resting ECG | `uzupelnij_…` | fill in … |
| `kategoria`, `miasto`, `ilosc`, `cena`, `ocena` | category, city, quantity, price, rating | `wartosc_sprzedazy` | sales value |
| `braki` | missing values | `duplikaty` | duplicates |
| `odstajace` | outliers | `etap` | stage |
| `wykres` | chart | `zadanie` | task / assignment |
| `szybko` / `pokaz` | quickly / show | `wszystko` | everything |

## Terms
| Term | Meaning |
|---|---|
| **DataFrame / Series** | pandas table / one column of it |
| **NaN** | "not a number" – a missing value |
| **Imputation** | filling missing values (median, mode) |
| **Mode / median** | most frequent value / middle value |
| **IQR** | inter-quartile range Q3 − Q1; outliers lie beyond Q1 − 1.5·IQR and Q3 + 1.5·IQR |
| **Business key** | columns that define "the same record" without the technical id |
| **Pearson / Spearman** | linear / rank correlation |
| **χ² test, Cramér's V** | test of independence of two categorical variables / its effect size (0–1) |
| **Mann–Whitney U** | non-parametric test comparing two groups |
| **One-hot encoding** | a category becomes several 0/1 columns |
| **Standardisation** | subtract the mean, divide by the standard deviation |
| **Pipeline** | scikit-learn chain "preprocessing → model" |
| **Data leakage** | information from test data leaking into training – avoided with `Pipeline` |
| **Stratified split** | train/test split keeping the class proportions |
| **Cross-validation (5-fold)** | five rounds of training on 4/5 and testing on 1/5 of data |
| **Accuracy** | share of correct predictions |
| **Recall (sensitivity)** | share of sick patients found: TP / (TP + FN) |
| **Specificity** | share of healthy patients recognised: TN / (TN + FP) |
| **Precision** | share of positive predictions that are correct |
| **F1** | harmonic mean of precision and recall |
| **ROC AUC** | area under the ROC curve; 0.5 = random, 1 = perfect |
| **Confusion matrix** | table TN / FP / FN / TP |
| **Out-of-fold prediction** | prediction for a patient made by a model that did not train on that patient |
| **Primary key (PK)** | column that uniquely identifies a row of a table |
| **ERD** | entity-relationship diagram: tables as boxes, relations as lines (here crow's-foot notation) |
| **Junction table** | table (`Szczegoly_Zamowienia`) that splits a many-to-many relation into two one-to-many relations |
| **Klienci / Produkty / Zamowienia / Szczegoly_Zamowienia / Platnosci** | customers / products / orders / order lines / payments |
| **Regression / classification** | predicting a number (heart rate) / predicting a class (iris species) |
| **MAE, MSE, RMSE, R²** | mean absolute error, mean squared error, its square root (same unit as the target), share of variance explained |
| **Overfitting** | the model fits noise: very good on training data, poor on new data |
| **GridSearchCV** | tries every combination of hyper-parameters with cross-validation and keeps the best |
| **One-hot encoding** | a category becomes 0/1 columns |
| **Foreign key** | a column referring to the primary key of another table |
| **chunksize** | reading a CSV in pieces to keep memory small |
| **Peak RAM** | highest memory use of a process |
| **Fixture** | pytest function that prepares data for tests |
