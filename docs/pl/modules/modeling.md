# `modeling.py` – klasyfikacja w Scikit-learn (Etap 6)

**Cel.** Klasyfikacja binarna: czy pacjent ma chorobę serca (`choroba = 1`)? Moduł dzieli dane,
porównuje cztery modele, stroi las losowy, rysuje trzy wykresy i sprawdza jakość modelu w podgrupach
płci/wieku. **Wyłącznie cel edukacyjny – to nie jest narzędzie diagnostyczne.**
Długość pliku: 185 linii. Zależy od `scikit-learn`, `pandas`, `numpy`, `matplotlib`, `seaborn`, `config`, `utils.save_fig`.

## Grupy cech (linie 30–32)
| Stała | Kolumny | Przetwarzanie |
|---|---|---|
| `NUM_F` | wiek, ciśnienie spocz., cholesterol, tętno maks., oldpeak, liczba naczyń | `StandardScaler` (średnia 0, odchylenie 1) |
| `CAT_F` | typ bólu, EKG spocz., nachylenie ST, thal | `OneHotEncoder` (kolumna 0/1 dla każdej wartości) |
| `BIN_F` | płeć, cukier na czczo, dławica wysiłkowa | bez zmian |

## Opis linia po linii

| Linie | Kod | Co robi |
|---|---|---|
| 1–4 | docstring | Opis zadania i zastrzeżenie. |
| 8–28 | importy | Modele (`LogisticRegression`, `DecisionTreeClassifier`, `RandomForestClassifier`, `KNeighborsClassifier`), `Pipeline`, `ColumnTransformer`, metryki, `GridSearchCV`, `StratifiedKFold`, `cross_validate`, `cross_val_predict`, `train_test_split`. |
| 35–43 | `przygotuj_dane` | `X` = 13 kolumn cech, `y` = `choroba`. `train_test_split(test_size=0.2, stratify=y, random_state=42)` daje 242 wiersze treningowe i 61 testowych z **takim samym odsetkiem chorych** w obu częściach (`stratify`). |
| 46–50 | `preprocesor` | `ColumnTransformer` stosuje odpowiednią transformację do każdej grupy kolumn. `handle_unknown="ignore"` zapobiega błędowi, gdy kategoria występuje tylko w zbiorze testowym. |
| 53–59 | `zbuduj_potoki` | Cztery modele: regresja logistyczna (`max_iter=1000`, by zbiegła), drzewo decyzyjne (`max_depth=4` przeciw przeuczeniu), las losowy (300 drzew), kNN (k = 11). Każdy opakowany w `Pipeline([("prep", …), ("clf", model)])`, więc skalowanie uczy się **tylko na danych treningowych** (brak wycieku danych, także wewnątrz walidacji krzyżowej). |
| 62–78 | `porownaj_modele` | 67: `StratifiedKFold(5, shuffle=True)` – pięć foldów z zachowaną proporcją klas. Dla każdego modelu: `fit` na zbiorze treningowym (70), predykcje i prawdopodobieństwa na zbiorze testowym (71), `cross_validate` na **wszystkich** danych (72) i wiersz tabeli (73–76): accuracy, precision, recall, F1, ROC AUC na teście + średnia/odchylenie accuracy z CV i średni ROC AUC z CV. 77–78: DataFrame zaokrąglony do 3 miejsc; najlepszy model wybierany wg **ROC AUC z CV** (stabilniejszy niż pojedynczy podział testowy na 61 wierszach). Najlepszy: regresja logistyczna, 0,916. |
| 81–96 | `stroj_las` | `GridSearchCV` po `n_estimators` (100, 300), `max_depth` (3, 5, None) i `min_samples_leaf` (1, 3) = 12 kombinacji × 5 foldów, metryka ROC AUC, dopasowanie **tylko na zbiorze treningowym**. Najlepszy potok oceniany jest raz na zbiorze testowym (accuracy 0,885, F1 0,881, ROC AUC 0,951). Prefiksy `clf__` adresują krok o nazwie `clf` wewnątrz potoku. |
| 99–111 | `wykres_macierz_pomylek` | `confusion_matrix` (wiersze = prawda, kolumny = predykcja); heatmapa w skali biały→niebieski; zwraca TN/FP/FN/TP (27 / 6 / 2 / 26). |
| 114–126 | `wykres_krzywe_roc` | Dla każdego modelu: prawdopodobieństwa → `roc_curve` → linia z podpisem AUC; przekątna to klasyfikator losowy. |
| 129–141 | `wykres_waznosc_cech` | 131: `get_feature_names_out()` zwraca nazwy po kodowaniu one-hot (np. `num__liczba_naczyn`); część przed `__` jest odcinana. 132: `feature_importances_` lasu, top 10, odwrócone dla poziomego wykresu słupkowego. |
| 144–152 | `metryki_grupy` | Dla jednej podgrupy liczy TP, FN, TN, FP z masek logicznych i zwraca n, liczbę chorych, accuracy, czułość = TP/(TP+FN) i swoistość = TN/(TN+FP); dzielenie przez zero daje `NaN`, nie błąd. |
| 155–166 | `analiza_podgrup` | `cross_val_predict` daje predykcję out-of-fold dla każdego pacjenta (każdy jest przewidywany przez model, który go nie widział); następnie metryki wg płci, grupy wiekowej i płeć × grupa wiekowa (`groupby(...).apply(metryki_grupy)`) oraz ogólna accuracy. Małe grupy mają mało pacjentów – interpretuj ostrożnie. |
| 169–185 | `uruchom_klasyfikacje` | Cały etap: podział → porównanie modeli → strojenie lasu → 3 wykresy → podgrupy. Zwraca słownik z kluczami `ml_*` zapisywany w `results.json`. |

## Wyniki (ziarno 42)
Najlepszy wg CV: regresja logistyczna (ROC AUC z CV 0,916). Test: accuracy 0,869, recall 0,929, ROC AUC 0,958;
macierz pomyłek TN 27, FP 6, FN 2, TP 26.
