# `lab6.py` – Laboratorium 6: regresja, klasyfikacja, walidacja krzyżowa, strojenie

**Cel.** Realizuje zadanie *Laboratorium 6 – analiza zaawansowana, modele predykcyjne, regresja
i klasyfikacja* (sześć zadań). Długość pliku: 315 linii. Zależy od `scikit-learn`, `pandas`, `numpy`,
`matplotlib`, `config`, `heart_data`, `utils`.

**Jakie dane.** Polecenie mówi *„pracujemy na swoim Data SET z zajęć wcześniejszych”*, więc zadania 1–3
(przygotowanie i regresja) używają własnego zbioru projektu – **danych o sercu z czterech ośrodków
(899 pacjentów)**; zmienną ciągłą do przewidzenia jest **maksymalne tętno** `tetno_max`. Zadania 4–6
używają zbioru **Iris** z scikit-learn, jak wymaga polecenie. Kolumny rozpoznania `choroba` i `num`
**nie** są cechami. Wyłącznie cel edukacyjny – to nie narzędzie diagnostyczne.

**Zasada nadrzędna – brak wycieku.** Uzupełnianie braków, kodowanie one-hot i skalowanie są **wewnątrz
`Pipeline`**, który dopasowuje się tylko do części treningowej. Macierz korelacji (zadanie 1) to jedyne
miejsce, gdzie transformer dopasowano do wszystkich wierszy – bo to analiza, a nie model.

## Zadanie → funkcje
| Zadanie | Funkcje | Wynik w `outputs/lab6/` |
|---|---|---|
| 1 Przygotowanie danych | `wczytaj_dane`, `czyszczenie`, `preprocessing`, `macierz_korelacji`, `rysuj_mape_korelacji` | `wykres_1_mapa_korelacji.png`, `macierz_korelacji.csv` |
| 2 Regresja liniowa | `podziel`, `metryki_reg`, `rysuj_rzeczywiste_vs_przewidywane` | `wykres_2_…png` |
| 3 Trzy regresory | `regresory`, `modele_regresji`, `rysuj_porownanie_regresorow`, `krzywa_przeuczenia`, `rysuj_przeuczenie` | `wykres_3_…png`, `wykres_6_przeuczenie_drzewa.png`, `porownanie_regresorow.csv` |
| 4 Klasyfikacja Iris | `podziel_iris`, `klasyfikatory`, `metryki_kl`, `rysuj_rozklady_iris`, `rysuj_macierze_pomylek` | `wykres_4_…png`, `wykres_5_…png`, `porownanie_klasyfikatorow.csv` |
| 5 Walidacja krzyżowa, GridSearchCV | `optymalizacja` | liczby w `results.json` (klucz `lab6`) |
| 6 Predykcja nowych przypadków | `przewidz_gatunek`, `przewidz_tetno` | liczby w `results.json` |
| Całość | `uruchom_lab6` | wszystko powyżej |

## Opis linia po linii

| Linie | Kod | Co robi |
|---|---|---|
| 1–12 | docstring | Które dane do którego zadania, zasada braku wycieku. |
| 13–35 | importy | `Path`, `matplotlib`, `numpy`, `pandas` i ze scikit-learn: `ColumnTransformer`, `load_iris`, modele, `SimpleImputer`, metryki (w tym `confusion_matrix`), narzędzia podziału/walidacji, `Pipeline`, `OneHotEncoder`, `StandardScaler`; moduły projektu `config`, `heart_data`, `utils.save_fig`. |
| 37–38 | `KATALOG`, `SEED` | Folder wynikowy `outputs/lab6`; ziarno losowości 42 z `config`. |
| 39–43 | `CEL`, `CECHY_*` | Cel `tetno_max` i dziewięć cech według typu: 4 liczbowe, 3 binarne, 2 kategoryczne (`osrodek`, `typ_bolu` – typ bólu to kod 1–4, a nie wielkość, więc jest kodowany one-hot). |
| 44 | `KOLORY` | Cztery sprawdzone kolory wykresów z `config`. |
| 48–50 | `wczytaj_dane` | Wczytuje plik 899 pacjentów i zostawia 9 cech + cel. |
| 53–65 | `czyszczenie` | **Zadanie 1, kroki 3–4.** 58–59: raport o wymiarze, typach, brakach i liczbie duplikatów *przed* czyszczeniem. 60: `drop_duplicates()` (4 duplikaty). 61–62: liczy i **usuwa wiersze bez celu** (54 wiersze – celu nie wolno zgadywać). 63–64: liczba pozostałych wierszy (841) i liczba braków w cechach (291) – uzupełni je dopiero potok. |
| 68–75 | `preprocessing` | **Zadanie 1, kroki 4–5.** `ColumnTransformer` z trzema gałęziami: liczbowe → `SimpleImputer(median)`; binarne → `SimpleImputer(most_frequent)`; kategoryczne → imputacja + `OneHotEncoder(handle_unknown="ignore", sparse_output=False)`. Wynik: 15 kolumn liczbowych. |
| 78–83 | `macierz_korelacji` | **Zadanie 1, krok 6.** Dopasowuje transformer do wszystkich wierszy, buduje DataFrame z 15 kolumn, dodaje cel i zwraca `corr()` (Pearson). |
| 86–98 | `rysuj_mape_korelacji` | Mapa cieplna: `imshow` ze zmienną paletą `coolwarm` ustalonym na −1…1 (kolory porównywalne), liczby wpisane w komórki (biały tekst na ciemnych), pasek kolorów, `grid(False)`. |
| 102–104 | `podziel` | **Zadanie 2, kroki 1–2.** `X` = cechy, `y` = cel, `train_test_split(test_size=0.2, random_state=42)` → 672 / 169 wierszy. |
| 107–110 | `metryki_reg` | **Zadanie 2, krok 6.** MAE, MSE, RMSE = `sqrt(MSE)` i R². |
| 113–121 | `rysuj_rzeczywiste_vs_przewidywane` | **Zadanie 2, krok 7.** Wykres punktowy wartości rzeczywistych i przewidywanych oraz przerywana linia idealnej prognozy (116: jej końce to wspólne min i max). |
| 124–127 | `regresory` | Trzy modele zadania 3. |
| 130–138 | `modele_regresji` | **Zadanie 2 kroki 3–5 i zadanie 3.** Dla każdego modelu: `Pipeline(prep + model).fit(trening)`, potem metryki testowe. Zwraca dopasowane potoki i tabelę metryk. |
| 141–151 | `rysuj_porownanie_regresorow` | Dwa wykresy słupkowe: RMSE (mniej = lepiej) i R² (więcej = lepiej). |
| 154–161 | `krzywa_przeuczenia` | Dla głębokości drzewa 1–15 dopasowuje drzewo regresyjne i zapisuje R² na zbiorze treningowym i testowym – ilustracja do pytania o przeuczenie. |
| 164–171 | `rysuj_przeuczenie` | Wykres liniowy dwóch krzywych R² względem głębokości. |
| 175–180 | `metryki_kl` | **Zadanie 4, krok 5.** Dokładność oraz *średnie makro* precision, recall i F1 (każda klasa ma tę samą wagę). `zero_division=0` unika ostrzeżeń. |
| 183–188 | `klasyfikatory` | **Zadanie 4, krok 4.** Regresja logistyczna i KNN w `Pipeline` ze `StandardScaler` (opierają się na odległościach / gradiencie); drzewo decyzyjne i las losowy bez skalowania. |
| 191–194 | `podziel_iris` | **Zadanie 4, kroki 1 i 3.** `load_iris(as_frame=True)` i **stratyfikowany** podział 80/20 (`stratify=yi`) → 120 / 30 wierszy, po 10 z każdej klasy w teście. |
| 197–206 | `rysuj_rozklady_iris` | **Zadanie 4, krok 2.** Cztery histogramy (po jednym na cechę), kolor na gatunek. |
| 209–220 | `rysuj_macierze_pomylek` | **Zadanie 4, krok 6.** `ConfusionMatrixDisplay.from_predictions` dla każdego modelu w siatce 2 × 2 (wiersze = klasa rzeczywista, kolumny = przewidywana). |
| 223–232 | `optymalizacja` | **Zadanie 5.** 225: `StratifiedKFold(5, shuffle=True)`. 226: `cross_val_score` domyślnego KNN → pięć dokładności. 227: siatka 20 kombinacji (`n_neighbors`, `weights`, `p`; prefiks `model__` wskazuje krok w potoku). 228: `GridSearchCV(..., refit=True)` dopasowany **wyłącznie do danych treningowych**. 229–232: zwraca wyniki foldów, średnią i SD przed, najlepsze parametry i średnią CV po. Zbioru testowego tu nie dotykamy. |
| 236–240 | `PRZYPADKI_*` | Po pięć przypadków testowych dla każdej funkcji predykcji. |
| 243–246 | `przewidz_gatunek` | **Zadanie 6.** Pakuje cztery liczby w jednowierszowy `DataFrame` (z oryginalnymi nazwami kolumn – potok ich oczekuje) i zwraca nazwę gatunku. |
| 249–254 | `przewidz_tetno` | **Zadanie 6, własne dane.** Buduje jednowierszową ramkę w kolejności cech i zwraca przewidywane maksymalne tętno z dopasowanego potoku regresji. |
| 258–262 | `uruchom_lab6` | Tworzy folder; `W` to słownik wyników. |
| 264–272 | Zadanie 1 | Wczytanie → czyszczenie → pierwsze 10 wierszy, macierz korelacji, korelacje z celem posortowane wg wartości bezwzględnej, nazwy kolumn po kodowaniu, mapa cieplna i CSV. |
| 274–289 | Zadania 2–3 | Podział, dopasowanie trzech potoków, metryki, pięć pierwszych prognoz, współczynniki regresji, najlepszy model wg najniższego RMSE (284), krzywa przeuczenia, trzy wykresy i tabela CSV. |
| 291–304 | Zadanie 4 | Opis Iris, histogramy, dopasowanie czterech modeli, metryki, wykres macierzy pomyłek i same macierze jako listy, tabela CSV. |
| 306–309 | Zadanie 5 | `optymalizacja()`; **zbiór testowy użyty raz**, do porównania KNN przed i po strojeniu. |
| 311–315 | Zadanie 6 | Gatunek dla 5 kwiatów (dostrojony KNN `grid`), tętno dla 5 pacjentów (najlepszy potok regresji); zwraca `W`. |

## Wyniki (wszystkie sprawdza `tests/test_lab6.py`)
| Pozycja | Wartość |
|---|---|
| Czyszczenie | 899 wierszy → usunięto 4 duplikaty i 54 wiersze bez celu → **841 wierszy**; podział 672 / 169 |
| Najsilniejsze korelacje z `tetno_max` | wiek −0,37, ból typu 4 −0,36, dławica wysiłkowa −0,35, Cleveland +0,34 |
| Regresja liniowa (test) | MAE 15,54, MSE 393,2, RMSE 19,83 uderzeń/min, **R² 0,402** |
| Porównanie modeli, RMSE / R² | regresja liniowa 19,83 / 0,402 · las losowy 20,65 / 0,351 · drzewo decyzyjne 29,69 / −0,341 |
| Najlepszy regresor | regresja liniowa (najniższe RMSE) |
| Przeuczenie drzewa | głębokość 15: R² trening 0,96, test −0,32; najlepsze R² testowe 0,31 przy głębokości 4 |
| Dokładność na Iris | regresja logistyczna, KNN, drzewo 0,9333; las losowy 0,9000 |
| 5-krotna CV KNN | foldy 0,958 / 1,000 / 0,958 / 0,917 / 0,958; średnia 0,9583 (SD 0,0264) |
| GridSearchCV | 20 kombinacji; najlepsze `n_neighbors=3`, `weights=uniform`, `p=2`; średnia CV 0,9667 |
| KNN przed / po (test) | dokładność 0,9333 w obu przypadkach – strojenie nie zmieniło wyniku testowego |
| Predykcje | Iris: setosa, versicolor, virginica, setosa, virginica; tętno: 168,8, 168,7, 120,2, 151,1, 107,0 uderzeń/min |

## Warto wiedzieć
* **R² równe 0,40 jest uczciwe, to nie błąd.** Maksymalne tętno zależy od kondycji, leków i wysiłku, których nie ma w danych. R² bliskie 1 na takich danych byłoby podejrzane.
* **Niestrojone drzewo ma ujemne R²** – jest gorsze niż przewidywanie średniej, klasyczny przykład przeuczenia; leczy je `max_depth` albo uśrednianie (las losowy).
* **Jeden podział to słaba podstawa.** Przy 169 pacjentach testowych różnica między regresją liniową a lasem losowym (0,402 wobec 0,351) jest mała; stały ranking wymagałby walidacji krzyżowej.
* **Tylko 30 próbek testowych Iris:** jeden błąd zmienia dokładność o 3,33 punktu procentowego, więc cztery klasyfikatory są statystycznie nieodróżnialne.
* **Dlaczego `Pipeline` + `GridSearchCV`:** skalowanie jest dopasowywane na nowo w każdym foldzie, więc foldy walidacyjne nie przeciekają do skalera.
* **Uruchomienie:** `python main.py lab6` lub `python -m zadania.lab6_analiza_zaawansowana` (wypisuje wszystkie sześć zadań w konsoli).
