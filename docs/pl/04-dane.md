# 4. Dane

## Pliki wejściowe (`data/raw/`)
| Plik | Wiersze × kolumny | Używany w | Uwagi |
|---|---|---|---|
| `processed.cleveland.data` | 303 × 14 | etapy 1–7 | część Cleveland z UCI; **bez nagłówka**, braki zapisane jako `?` (4 w `ca`, 2 w `thal`). |
| `heart_disease_4_osrodki_clean.csv` | 899 × 12 | Zadanie 3 | Kolumny `source, age, sex, cp, trestbps, chol, fbs, thalach, exang, oldpeak, num, target`; cztery ośrodki (Cleveland, Hungarian, VA Long Beach, Switzerland); już oczyszczony; **zachowuje NaN** (np. 202 braki cholesterolu). |
| `sprzedaz_sklepu.csv` | 20 × 8 | Zadanie 2 | Mały plik sprzedaży z wstawionymi problemami. Kolumny: `id, data, kategoria, produkt, cena, ilosc, miasto, ocena`. |
| `sprzedaz.csv` | 150 × 8 | Zadanie 4 | Zamówienia: `id_zamowienia, data, produkt, kategoria, cena, ilosc, miasto, platnosc`. |

Źródło danych o sercu: UCI Machine Learning Repository, *Heart Disease*, ID 45, licencja CC BY 4.0.
Zadanie 5 **nie potrzebuje pliku wejściowego**: dane przykładowe sklepu generuje `sklep.py`.
Laboratorium 6 używa pliku z czterech ośrodków `heart_disease_4_osrodki_clean.csv` (zadania 1–3) i zbioru `load_iris()` wbudowanego w scikit-learn (zadania 4–6).
Kod nigdy nie modyfikuje plików wejściowych.

## Zmienne Cleveland (14 kolumn oryginalnych)
| Nazwa UCI | Nazwa w projekcie | Znaczenie | Wartości |
|---|---|---|---|
| `age` | `wiek` | wiek (lata) | 29–77 |
| `sex` | `plec` | płeć | 1 = mężczyzna, 0 = kobieta |
| `cp` | `typ_bolu` | typ bólu w klatce piersiowej | 1 typowa dławica, 2 nietypowa, 3 ból niedławicowy, 4 bezobjawowy |
| `trestbps` | `cisnienie_spocz` | ciśnienie spoczynkowe (mm Hg) | 94–200 |
| `chol` | `cholesterol` | cholesterol całkowity (mg/dl) | 126–564 |
| `fbs` | `cukier_na_czczo` | cukier na czczo > 120 mg/dl | 1 tak, 0 nie |
| `restecg` | `ekg_spocz` | spoczynkowe EKG | 0 prawidłowe, 1 zmiany ST-T, 2 przerost lewej komory |
| `thalach` | `tetno_max` | maksymalne tętno | 71–202 |
| `exang` | `dlawica_wysilkowa` | dławica wywołana wysiłkiem | 1 tak, 0 nie |
| `oldpeak` | `oldpeak` | obniżenie odcinka ST wywołane wysiłkiem | 0,0–6,2 |
| `slope` | `nachylenie_st` | nachylenie odcinka ST w szczycie wysiłku | 1 wznoszące, 2 płaskie, 3 opadające |
| `ca` | `liczba_naczyn` | liczba naczyń zabarwionych w fluoroskopii | 0–3 |
| `thal` | `thal` | test talowy | 3 norma, 6 ubytek stały, 7 ubytek odwracalny |
| `num` | `num` | rozpoznanie (zmienna docelowa) | 0 brak choroby, 1–4 choroba o rosnącym nasileniu |

## Zmienne pochodne (dodaje `dodaj_cechy`) → końcowa ramka 303 × 19
| Kolumna | Definicja |
|---|---|
| `choroba` | `1`, gdy `num > 0`, w przeciwnym razie `0` – **binarna zmienna docelowa** modelu (139 chorych, 164 zdrowych) |
| `grupa_wiekowa` | kategoria `do 44`, `45–54`, `55–64`, `65+` (`pd.cut`) |
| `plec_opis` | `Kobieta` / `Mężczyzna` |
| `typ_bolu_opis` | opis tekstowy typu bólu |
| `choroba_opis` | `Brak choroby` / `Choroba serca` |

## Decyzje czyszczące
| Problem | Decyzja | Powód |
|---|---|---|
| `ca` i `thal` mają 4 + 2 braki (6 wierszy) | uzupełnienie dominantą (0 i 3) | kolumny o charakterze kategorii; dominanta to najbardziej uzasadniona wartość; 2 % wierszy |
| Wartości odstające (cholesterol do 564, oldpeak 6,2) | zostawić, raportować | wartości możliwe klinicznie |
| Duplikaty | sprawdzone: brak | |
| Sprzedaż: warianty zapisu | ujednolicenie do jednej formy z polskimi znakami | `Krakow`, `kraków` → `Kraków` |
| Sprzedaż: ilość −2, ocena 6 | zamiana na NaN, potem uzupełnienie medianą | poprawna wartość jest nieznana |
| Sprzedaż: powtórzone zakupy | usunięcie po kluczu biznesowym | `id` i data się różnią |

## Pliki wynikowe
| Ścieżka | Tworzy | Zawartość |
|---|---|---|
| `data/processed/heart_raw.csv`, `heart_clean.csv` | etapy 1–2 | dane Cleveland surowe i oczyszczone (separator `;`, UTF-8 z BOM – poprawnie otwiera się w Excelu) |
| `outputs/results.json` | `pipeline` | **wszystkie liczby** wszystkich etapów |
| `outputs/wykresy_heart/wykres_1…7_*.png` | etap 4 | 7 wykresów |
| `outputs/wykresy_heart/wykres_8…10_*.png` | etap 6 | macierz pomyłek, krzywe ROC, ważność cech |
| `outputs/tabele/sql_q01…q13.csv`, `tab_plec_wiek.csv` | etapy 3, 5 | tabele wyników |
| `outputs/baza/heart.db` | etap 5 | baza SQLite (7 tabel) |
| `outputs/sql/zapytania.sql` | etap 5 | struktura + 13 zapytań jako skrypt |
| `outputs/sklep_internetowy/sklep_internetowy.sql` | zadanie 5 | **wymagany plik SQL**: 5 tabel, dane przykładowe, 13 zapytań |
| `outputs/sklep_internetowy/sklep_internetowy.db` | zadanie 5 | baza SQLite sklepu (5 tabel, 12/16/24/47/21 wierszy) |
| `outputs/sklep_internetowy/erd_sklep_internetowy.png` | zadanie 5 | diagram ERD (notacja „kurzej łapki”) |
| `outputs/sklep_internetowy/wyniki/zapytanie_01…13.csv` | zadanie 5 | wyniki 13 zapytań |
| `outputs/lab6/wykres_1…6_*.png` | laboratorium 6 | mapa korelacji, rzeczywiste vs przewidywane, porównanie modeli, histogramy Iris, macierze pomyłek, krzywa przeuczenia |
| `outputs/lab6/*.csv` | laboratorium 6 | macierz korelacji, porównanie regresorów, porównanie klasyfikatorów |
| `outputs/zadanie2/sprzedaz_sklepu_clean.csv`, `raport_czyszczenie.md` | Zadanie 2 | dane oczyszczone i raport |
| `outputs/zadanie3/*.csv` | Zadanie 3 | sześć tabel (separator `;`) |
| `outputs/wykresy_sprzedaz/wykres1…6.png` | Zadanie 4 | wykresy sprzedaży |
| `outputs/_big_test.csv` | etap 7 | plik tymczasowy ok. 75 MB, **usuwany po użyciu** |

Foldery `outputs/` i `data/processed/` można w każdej chwili usunąć; pełne uruchomienie odtworzy je.
