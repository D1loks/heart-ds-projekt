# 7. Słownik

## Identyfikatory polskie → angielskie
| Polski | Angielski | Polski | Angielski |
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

## Pojęcia
| Pojęcie | Znaczenie |
|---|---|
| **DataFrame / Series** | tabela Pandas / jedna jej kolumna |
| **NaN** | „not a number” – brak wartości |
| **Imputacja** | uzupełnianie braków (mediana, dominanta) |
| **Dominanta / mediana** | wartość najczęstsza / wartość środkowa |
| **IQR** | rozstęp ćwiartkowy Q3 − Q1; wartości odstające leżą poza Q1 − 1,5·IQR i Q3 + 1,5·IQR |
| **Klucz biznesowy** | kolumny określające „ten sam rekord” bez identyfikatora technicznego |
| **Pearson / Spearman** | korelacja liniowa / rangowa |
| **Test χ², V Craméra** | test niezależności dwóch zmiennych kategorycznych / jego siła (0–1) |
| **U Manna–Whitneya** | nieparametryczny test porównujący dwie grupy |
| **Kodowanie one-hot** | kategoria zamieniana na kilka kolumn 0/1 |
| **Standaryzacja** | odjęcie średniej i podzielenie przez odchylenie standardowe |
| **Pipeline** | łańcuch w scikit-learn „przetwarzanie → model” |
| **Wyciek danych** | przedostanie się informacji ze zbioru testowego do treningu – unikany dzięki `Pipeline` |
| **Podział stratyfikowany** | podział train/test z zachowaniem proporcji klas |
| **Walidacja krzyżowa (5-fold)** | pięć rund: trening na 4/5, test na 1/5 danych |
| **Accuracy** | odsetek poprawnych predykcji |
| **Recall (czułość)** | odsetek wykrytych chorych: TP / (TP + FN) |
| **Swoistość** | odsetek poprawnie rozpoznanych zdrowych: TN / (TN + FP) |
| **Precision** | odsetek trafnych wśród predykcji pozytywnych |
| **F1** | średnia harmoniczna precision i recall |
| **ROC AUC** | pole pod krzywą ROC; 0,5 = losowo, 1 = idealnie |
| **Macierz pomyłek** | tabela TN / FP / FN / TP |
| **Predykcja out-of-fold** | predykcja dla pacjenta przez model, który nie uczył się na tym pacjencie |
| **Klucz główny (PK)** | kolumna jednoznacznie identyfikująca wiersz tabeli |
| **ERD** | diagram związków encji: tabele jako ramki, relacje jako linie (tu notacja „kurzej łapki”) |
| **Tabela łącząca** | tabela (`Szczegoly_Zamowienia`) zamieniająca relację wiele-do-wielu na dwie relacje jeden-do-wielu |
| **Klienci / Produkty / Zamowienia / Szczegoly_Zamowienia / Platnosci** | klienci / produkty / zamówienia / pozycje zamówień / płatności |
| **Regresja / klasyfikacja** | przewidywanie liczby (tętno) / przewidywanie klasy (gatunek irysa) |
| **MAE, MSE, RMSE, R²** | średni błąd bezwzględny, średni błąd kwadratowy, jego pierwiastek (w jednostce celu), udział wyjaśnionej wariancji |
| **Przeuczenie (overfitting)** | model dopasowuje się do szumu: bardzo dobry na treningu, słaby na nowych danych |
| **GridSearchCV** | sprawdza każdą kombinację hiperparametrów walidacją krzyżową i wybiera najlepszą |
| **Kodowanie one-hot** | kategoria zamieniona na kolumny 0/1 |
| **Klucz obcy** | kolumna odwołująca się do klucza głównego innej tabeli |
| **chunksize** | czytanie CSV porcjami, by oszczędzać pamięć |
| **Szczytowe RAM** | największe zużycie pamięci przez proces |
| **Fixture** | funkcja pytest przygotowująca dane do testów |
