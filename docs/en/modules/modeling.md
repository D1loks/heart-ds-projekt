# `modeling.py` – classification with Scikit-learn (Stage 6)

**Purpose.** Binary classification: does the patient have heart disease (`choroba = 1`)? The module
splits the data, compares four models, tunes a random forest, draws three charts and checks model
quality in sex/age subgroups. **Educational use only – not a diagnostic tool.**
File length: 185 lines. Depends on `scikit-learn`, `pandas`, `numpy`, `matplotlib`, `seaborn`, `config`, `utils.save_fig`.

## Feature groups (lines 30–32)
| Constant | Columns | Preprocessing |
|---|---|---|
| `NUM_F` | age, resting pressure, cholesterol, max heart rate, oldpeak, number of vessels | `StandardScaler` (mean 0, std 1) |
| `CAT_F` | chest-pain type, resting ECG, ST slope, thal | `OneHotEncoder` (one 0/1 column per value) |
| `BIN_F` | sex, fasting sugar, exercise angina | passed through unchanged |

## Line-by-line walkthrough

| Lines | Code | What it does |
|---|---|---|
| 1–4 | docstring | Task description and disclaimer. |
| 8–28 | imports | Models (`LogisticRegression`, `DecisionTreeClassifier`, `RandomForestClassifier`, `KNeighborsClassifier`), `Pipeline`, `ColumnTransformer`, metrics, `GridSearchCV`, `StratifiedKFold`, `cross_validate`, `cross_val_predict`, `train_test_split`. |
| 35–43 | `przygotuj_dane` | `X` = the 13 feature columns, `y` = `choroba`. `train_test_split(test_size=0.2, stratify=y, random_state=42)` gives 242 training and 61 test rows with the **same share of sick patients** in both parts (`stratify`). |
| 46–50 | `preprocesor` | `ColumnTransformer` applies the right transformation to each column group. `handle_unknown="ignore"` prevents a crash if a category appears only in the test set. |
| 53–59 | `zbuduj_potoki` | Four models: logistic regression (`max_iter=1000` to ensure convergence), decision tree (`max_depth=4` against overfitting), random forest (300 trees), kNN (k = 11). Each is wrapped in `Pipeline([("prep", …), ("clf", model)])`, so scaling is learned **only from training data** (no data leakage, also inside cross-validation). |
| 62–78 | `porownaj_modele` | 67: `StratifiedKFold(5, shuffle=True)` – five folds with preserved class balance. For each model: `fit` on the training set (70), predictions and probabilities on the test set (71), `cross_validate` on **all** data (72), and a table row (73–76): accuracy, precision, recall, F1, ROC AUC on the test set + mean/std CV accuracy and mean CV ROC AUC. 77–78: DataFrame rounded to 3 places; the best model is chosen by **CV ROC AUC** (more stable than a single test split of 61 rows). Best: logistic regression, 0.916. |
| 81–96 | `stroj_las` | `GridSearchCV` over `n_estimators` (100, 300), `max_depth` (3, 5, None) and `min_samples_leaf` (1, 3) = 12 combinations × 5 folds, scoring ROC AUC, fitted **on the training set only**. The best pipeline is evaluated once on the test set (accuracy 0.885, F1 0.881, ROC AUC 0.951). `clf__` prefixes address the step named `clf` inside the pipeline. |
| 99–111 | `wykres_macierz_pomylek` | `confusion_matrix` (rows = truth, columns = prediction); heatmap with white→blue colour scale; returns TN/FP/FN/TP (27 / 6 / 2 / 26). |
| 114–126 | `wykres_krzywe_roc` | For every model: probabilities → `roc_curve` → line labelled with AUC; the diagonal is a random classifier. |
| 129–141 | `wykres_waznosc_cech` | 131: `get_feature_names_out()` returns names after one-hot encoding (e.g. `num__liczba_naczyn`); the part before `__` is cut off. 132: `feature_importances_` of the forest, top 10, reversed for the horizontal bar chart. |
| 144–152 | `metryki_grupy` | For one subgroup counts TP, FN, TN, FP from boolean masks and returns n, number sick, accuracy, sensitivity = TP/(TP+FN) and specificity = TN/(TN+FP); a division by zero gives `NaN` instead of an error. |
| 155–166 | `analiza_podgrup` | `cross_val_predict` gives an out-of-fold prediction for every patient (each is predicted by a model that did not see them); metrics are then computed by sex, by age group and by sex × age group (`groupby(...).apply(metryki_grupy)`), plus overall accuracy. Small groups have few patients – interpret with caution. |
| 169–185 | `uruchom_klasyfikacje` | Whole stage: split → compare models → tune forest → 3 charts → subgroups. Returns a dict with `ml_*` keys written to `results.json`. |

## Results (seed 42)
Best by CV: logistic regression (CV ROC AUC 0.916). Test: accuracy 0.869, recall 0.929, ROC AUC 0.958;
confusion matrix TN 27, FP 6, FN 2, TP 26.
