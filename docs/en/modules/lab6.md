# `lab6.py` – Laboratory 6: regression, classification, cross-validation, tuning

**Purpose.** Implements the assignment *Laboratorium 6 – advanced analysis, predictive models, regression
and classification* (six tasks). File length: 315 lines. Depends on `scikit-learn`, `pandas`, `numpy`,
`matplotlib`, `config`, `heart_data`, `utils`.

**Which data.** The assignment says *"work on your own data set from earlier classes"*, so tasks 1–3
(preparation and regression) use the project's own **four-centre heart data set (899 patients)**; the
continuous target is the **maximum heart rate** `tetno_max`. Tasks 4–6 use the **Iris** data set of
scikit-learn, as the assignment requires. The diagnosis columns `choroba` and `num` are *not* used as
features. Educational use only – not a diagnostic tool.

**Key rule – no leakage.** Imputation, one-hot encoding and scaling live **inside a `Pipeline`**, which is
fitted on the training part only. The correlation matrix (task 1) is the only place where the transformer is
fitted on all rows, because it is an analysis, not a model.

## Task → function map
| Task | Functions | Output in `outputs/lab6/` |
|---|---|---|
| 1 Data preparation | `wczytaj_dane`, `czyszczenie`, `preprocessing`, `macierz_korelacji`, `rysuj_mape_korelacji` | `wykres_1_mapa_korelacji.png`, `macierz_korelacji.csv` |
| 2 Linear regression | `podziel`, `metryki_reg`, `rysuj_rzeczywiste_vs_przewidywane` | `wykres_2_…png` |
| 3 Three regressors | `regresory`, `modele_regresji`, `rysuj_porownanie_regresorow`, `krzywa_przeuczenia`, `rysuj_przeuczenie` | `wykres_3_…png`, `wykres_6_przeuczenie_drzewa.png`, `porownanie_regresorow.csv` |
| 4 Iris classification | `podziel_iris`, `klasyfikatory`, `metryki_kl`, `rysuj_rozklady_iris`, `rysuj_macierze_pomylek` | `wykres_4_…png`, `wykres_5_…png`, `porownanie_klasyfikatorow.csv` |
| 5 Cross-validation, GridSearchCV | `optymalizacja` | numbers in `results.json` (key `lab6`) |
| 6 Prediction of new cases | `przewidz_gatunek`, `przewidz_tetno` | numbers in `results.json` |
| All | `uruchom_lab6` | everything above |

## Line-by-line walkthrough

| Lines | Code | What it does |
|---|---|---|
| 1–12 | docstring | Which data are used for which task, the no-leakage rule. |
| 13–35 | imports | `Path`, `matplotlib`, `numpy`, `pandas`, and from scikit-learn: `ColumnTransformer`, `load_iris`, the models, `SimpleImputer`, the metrics (including `confusion_matrix`), splitting/validation tools, `Pipeline`, `OneHotEncoder`, `StandardScaler`; project modules `config`, `heart_data`, `utils.save_fig`. |
| 37–38 | `KATALOG`, `SEED` | Output folder `outputs/lab6`; the random seed 42 from `config`. |
| 39–43 | `CEL`, `CECHY_*` | The target `tetno_max` and the nine features split by type: 4 numeric, 3 binary, 2 categorical (`osrodek`, `typ_bolu` – the pain type is a code 1–4, not a quantity, so it is one-hot encoded). |
| 44 | `KOLORY` | Four validated chart colours from `config`. |
| 48–50 | `wczytaj_dane` | Loads the 899-patient file and keeps the 9 features + target. |
| 53–65 | `czyszczenie` | **Task 1, steps 3–4.** 58–59: report of the shape, dtypes, missing values and the number of duplicates *before* cleaning. 60: `drop_duplicates()` (4 duplicates). 61–62: counts and **drops rows without the target** (54 rows – the target must not be guessed). 63–64: rows left (841) and the number of missing feature values that remain (291) – they are filled later, inside the pipeline. |
| 68–75 | `preprocessing` | **Task 1, steps 4–5.** `ColumnTransformer` with three branches: numeric → `SimpleImputer(median)`; binary → `SimpleImputer(most_frequent)`; categorical → imputation + `OneHotEncoder(handle_unknown="ignore", sparse_output=False)`. Result: 15 numeric columns. |
| 78–83 | `macierz_korelacji` | **Task 1, step 6.** Fits the transformer on all rows, builds a DataFrame of the 15 columns, adds the target and returns `corr()` (Pearson). |
| 86–98 | `rysuj_mape_korelacji` | Heat map: `imshow` with the diverging `coolwarm` map fixed to −1…1 (so colours are comparable), numbers written into the cells (white text on dark cells), colour bar, `grid(False)`. |
| 102–104 | `podziel` | **Task 2, steps 1–2.** `X` = features, `y` = target, `train_test_split(test_size=0.2, random_state=42)` → 672 / 169 rows. |
| 107–110 | `metryki_reg` | **Task 2, step 6.** MAE, MSE, RMSE = `sqrt(MSE)` and R². |
| 113–121 | `rysuj_rzeczywiste_vs_przewidywane` | **Task 2, step 7.** Scatter of actual vs predicted values and the dashed line of the ideal forecast (116: its ends are the common min and max). |
| 124–127 | `regresory` | The three models of task 3. |
| 130–138 | `modele_regresji` | **Task 2 steps 3–5 and task 3.** For each model: `Pipeline(prep + model).fit(train)`, then test metrics. Returns the fitted pipelines and a metrics table. |
| 141–151 | `rysuj_porownanie_regresorow` | Two bar charts: RMSE (lower is better) and R² (higher is better). |
| 154–161 | `krzywa_przeuczenia` | For tree depths 1–15 fits a regression tree and stores R² on the training and on the test set – the illustration for the overfitting question. |
| 164–171 | `rysuj_przeuczenie` | Line chart of the two R² curves against the depth. |
| 175–180 | `metryki_kl` | **Task 4, step 5.** Accuracy and *macro-averaged* precision, recall and F1 (every class has the same weight). `zero_division=0` avoids warnings. |
| 183–188 | `klasyfikatory` | **Task 4, step 4.** Logistic regression and KNN inside a `Pipeline` with `StandardScaler` (they are distance/gradient based); decision tree and random forest without scaling. |
| 191–194 | `podziel_iris` | **Task 4, steps 1 and 3.** `load_iris(as_frame=True)` and a **stratified** 80/20 split (`stratify=yi`) → 120 / 30 rows, 10 per class in the test set. |
| 197–206 | `rysuj_rozklady_iris` | **Task 4, step 2.** Four histograms (one per feature), one colour per species. |
| 209–220 | `rysuj_macierze_pomylek` | **Task 4, step 6.** `ConfusionMatrixDisplay.from_predictions` for every model in a 2 × 2 grid (rows = true class, columns = predicted class). |
| 223–232 | `optymalizacja` | **Task 5.** 225: `StratifiedKFold(5, shuffle=True)`. 226: `cross_val_score` of the default KNN → five accuracies. 227: the grid of 20 combinations (`n_neighbors`, `weights`, `p`; the prefix `model__` addresses the step inside the pipeline). 228: `GridSearchCV(..., refit=True)` fitted on **training data only**. 229–232: returns the fold scores, the mean and SD before, the best parameters and the mean CV score after. The test set is not touched here. |
| 236–240 | `PRZYPADKI_*` | Five test cases for each prediction function. |
| 243–246 | `przewidz_gatunek` | **Task 6.** Wraps the four numbers in a one-row `DataFrame` (with the original column names – the pipeline expects them) and returns the species name. |
| 249–254 | `przewidz_tetno` | **Task 6, own data.** Builds a one-row frame in the order of the features and returns the predicted maximum heart rate from a fitted regression pipeline. |
| 258–262 | `uruchom_lab6` | Creates the folder; `W` is the result dictionary. |
| 264–272 | Task 1 | Load → clean → first 10 rows, correlation matrix, correlations with the target sorted by absolute value, names of the encoded columns, heat map and CSV. |
| 274–289 | Tasks 2–3 | Split, fit the three pipelines, metrics, the five first predictions, regression coefficients, the best model by lowest RMSE (284), the overfitting curve, three charts and a CSV table. |
| 291–304 | Task 4 | Iris description, histograms, fit the four models, metrics, confusion-matrix chart and the matrices as lists, CSV table. |
| 306–309 | Task 5 | `optymalizacja()`; the **test set is used once**, to compare KNN before and after tuning. |
| 311–315 | Task 6 | Species for 5 flowers (tuned KNN `grid`), heart rate for 5 patients (best regression pipeline); returns `W`. |

## Results (all checked by `tests/test_lab6.py`)
| Item | Value |
|---|---|
| Cleaning | 899 rows → 4 duplicates and 54 rows without target removed → **841 rows**; split 672 / 169 |
| Strongest correlations with `tetno_max` | age −0.37, pain type 4 −0.36, exercise angina −0.35, Cleveland +0.34 |
| Linear regression (test) | MAE 15.54, MSE 393.2, RMSE 19.83 beats/min, **R² 0.402** |
| Model comparison, RMSE / R² | linear regression 19.83 / 0.402 · random forest 20.65 / 0.351 · decision tree 29.69 / −0.341 |
| Best regressor | linear regression (lowest RMSE) |
| Overfitting of the tree | depth 15: R² train 0.96, test −0.32; best test R² 0.31 at depth 4 |
| Iris accuracy | logistic regression, KNN, decision tree 0.9333; random forest 0.9000 |
| 5-fold CV of KNN | folds 0.958 / 1.000 / 0.958 / 0.917 / 0.958; mean 0.9583 (SD 0.0264) |
| GridSearchCV | 20 combinations; best `n_neighbors=3`, `weights=uniform`, `p=2`; mean CV 0.9667 |
| KNN before / after (test) | accuracy 0.9333 both – tuning did not change the test result |
| Predictions | Iris: setosa, versicolor, virginica, setosa, virginica; heart rate: 168.8, 168.7, 120.2, 151.1, 107.0 beats/min |

## Things worth knowing
* **R² of 0.40 is honest, not a bug.** Maximum heart rate depends on fitness, medication and effort, none of which are in the data. A test R² near 1 on such data would be suspicious.
* **The unpruned decision tree has a negative R²** – it is worse than predicting the mean, a classic overfitting case; `max_depth` or averaging (random forest) cures it.
* **One split is a weak basis.** With 169 test patients the gap between linear regression and the random forest (0.402 vs 0.351) is small; cross-validation would be needed for a firm ranking.
* **Only 30 Iris test samples:** one error changes accuracy by 3.33 percentage points, so the four classifiers are statistically indistinguishable.
* **Why `Pipeline` + `GridSearchCV`:** scaling is re-fitted inside every fold, so validation folds never leak into the scaler.
* **How to run:** `python main.py lab6` or `python -m zadania.lab6_analiza_zaawansowana` (prints all six tasks to the console).
