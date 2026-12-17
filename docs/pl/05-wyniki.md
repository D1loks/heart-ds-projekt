# 5. Wyniki (wersja 1.0.0, ziarno 42)

Wszystkie wartości pochodzą z `outputs/results.json`; testy w `tests/` je pilnują.

## Dane Cleveland (303 pacjentów)
| Wielkość | Wartość |
|---|---|
| Pacjenci / chorzy | 303 / 139 (45,9 %) |
| Mężczyźni / kobiety | 206 / 97; wiek 29–77 |
| Uzupełnione wartości | `ca` → 0, `thal` → 3 (6 wierszy) |
| Chorzy mężczyźni / chore kobiety | 55,3 % / 25,8 % |
| χ² płeć × choroba | 23,22, p < 0,001, V Craméra = 0,28 |
| Najsilniejsza korelacja z chorobą | liczba naczyń, r = 0,46 |
| Mężczyźni 55+ chorzy / kobiety 60+ | 72 / 39 |

## Zadanie 2 – sprzedaż sklepu
| Wielkość | Wartość |
|---|---|
| Wiersze przed → po | 20 → 17 (3 powtórzone zakupy: id 12, 16, 20) |
| Braki przed → po | 3 → 0 |
| Unikalne kategorie / miasta przed → po | 7 → 4 / 12 → 6 |
| Średnia cena | 1 168,94 → 894,70 zł |
| Łączna wartość sprzedaży | 24 459,66 zł |
| Granice IQR dla ceny | −1 025,01 … 2 054,99; odstające (zostawione): Laptop 3 499,99, Rower 4 500, Telefon 2 499,99 |

## Zadanie 3 – cztery ośrodki (899 pacjentów)
495 chorych (55,1 %); chore kobiety 23,9 %, chorzy mężczyźni 63,3 %; 216 pacjentów powyżej 60 lat; typ bólu 4: 485 pacjentów (78,6 % chorych);
cholesterol > 240 i ciśnienie > 140: 86 pacjentów (69,8 % chorych); 23 wartości odstające cholesterolu.

## Zadanie 4 – wykresy sprzedaży (150 zamówień)
Razem 317 255,58 zł; najlepsza kategoria Komputery 122 598,26 zł (38,6 %); najlepszy miesiąc maj (61 165,28 zł), najgorszy czerwiec
(9 759,66 zł); płatności: gotówka 30,0 %, BLIK 26,0 %, przelew 22,7 %, karta 21,3 %; cena a ilość r = 0,07 (brak związku).

## Zadanie 5 – baza `sklep_internetowy` (SQL)
| Wielkość | Wartość |
|---|---|
| Wiersze | Klienci 12, Produkty 16, Zamowienia 24, Szczegoly_Zamowienia 47, Platnosci 21; naruszenia kluczy obcych 0 |
| Produkty powyżej 100 zł / kategorie z > 3 produktami | 11 z 16 / Akcesoria i Elektronika (po 5) |
| Zamówienia / średnia cena produktu / wartość sprzedaży | 24 / 514,63 zł / 21 124,00 zł |
| Najtańszy / najdroższy produkt | Kabel USB-C 2 m 29,00 zł / Laptop ProBook 15 3 499,00 zł |
| Klienci z więcej niż 2 zamówieniami | Anna Kowalska (4), Tomasz Lewandowski (3), Piotr Nowak (3), Michał Wójcik (3) |
| Trzy najczęściej kupowane produkty | Kabel USB-C 2 m (12 szt.), Słuchawki bezprzewodowe (7), Mysz bezprzewodowa (6) |
| Klient z największą wartością zamówień | Tomasz Lewandowski, 5 700,00 zł (dalej Anna Kowalska 4 238,00 zł) |

## Laboratorium 6 – regresja i klasyfikacja
| Wielkość | Wartość |
|---|---|
| Dane do regresji | 899 pacjentów → 841 po usunięciu 4 duplikatów i 54 wierszy bez celu `tetno_max`; podział 672 / 169 |
| Regresja liniowa (test) | MAE 15,54, RMSE 19,83 uderzeń/min, R² 0,402 |
| RMSE / R²: liniowa / las / drzewo | 19,83 / 0,402 · 20,65 / 0,351 · 29,69 / −0,341 → najlepsza: regresja liniowa |
| Przeuczenie drzewa | głębokość 15: R² trening 0,96, test −0,32 (najlepsze R² testowe 0,31 przy głębokości 4) |
| Dokładność Iris (test, 30 próbek) | regresja logistyczna 0,9333, KNN 0,9333, drzewo 0,9333, las 0,9000 |
| KNN, 5-krotna CV przed / po GridSearchCV | 0,9583 → 0,9667 (`n_neighbors=3`, `uniform`, `p=2`); dokładność testowa 0,9333 bez zmian |

## Etap 6 – klasyfikacja (trening 242 / test 61)
| Model | Uwaga |
|---|---|
| Najlepszy wg ROC AUC z CV | regresja logistyczna, 0,916 |
| Zbiór testowy, regresja logistyczna | accuracy 0,869, recall 0,929, ROC AUC 0,958; TN 27, FP 6, FN 2, TP 26 |
| Strojony las losowy | accuracy 0,885, F1 0,881, ROC AUC 0,951 |

Model uczono na bardzo małym zbiorze i **nie jest** narzędziem medycznym.

## Etap 7 – Big Data
Pamięć DataFrame 54,2 KB → 7,9 KB po optymalizacji typów (−85,4 %). Przy 3,03 mln wierszy (CSV ok. 75 MB) Pandas z całym plikiem
osiąga szczyt ok. 570 MB RAM, a Pandas z `chunksize` ok. 190–198 MB. Dokładne wartości zależą od komputera i są w pliku JSON.

## Testy
`python -m pytest -q` → 36 passed w ok. 1–2 s.
