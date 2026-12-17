# `tests/` – testy automatyczne (pytest)

Uruchomienie: `python -m pytest -q` w folderze projektu. **36 testów, ok. 1–2 sekundy.**
`pytest.ini` ustawia `testpaths = tests` i ukrywa ostrzeżenia o przestarzałych elementach bibliotek zewnętrznych.

## `conftest.py` – wspólne fixtures
*Fixture* to funkcja przygotowująca dane do testów; `scope="session"` oznacza, że wykonuje się **raz**
na cały przebieg testów.

| Linie | Kod | Co robi |
|---|---|---|
| 2–7 | `sys.path.insert(0, …parents[1])` | Dodaje folder projektu do ścieżki importu, więc `import analiza_danych` działa niezależnie od miejsca uruchomienia pytest. |
| 9 | importy | `heart_data`, `sales` (`# noqa: E402` wycisza ostrzeżenie „import nie na górze”). |
| 12–14 | `raw` | Surowa ramka Cleveland. |
| 17–19 | `przygotowane` | `(df, raport)` po czyszczeniu. |
| 22–24 | `df` | Tylko oczyszczona ramka (indeks 0 krotki). |
| 27–29 | `sprzedaz_surowa` | Surowa ramka sprzedaży sklepu. |

## Pliki testów
| Plik | Testów | Co sprawdza |
|---|---|---|
| `test_utils_cleaning.py` | 8 | `round_half_up(2.5) == 3` (`round` Pythona daje 2); `pct1`, `fmt_pl`; raport braków; uzupełnianie medianą globalnie i grupowo; uzupełnianie dominantą; duplikaty z `subset`; ujednolicanie tekstu (`Krakow/Kraków/kraków` → `Kraków`, NaN bez zmian); maska poza zakresem i IQR. |
| `test_sales.py` | 5 | Charakterystyka surowych danych (20 × 8, po jednym braku w cenie/ilości/ocenie, brak pełnych duplikatów); wynik czyszczenia (17 wierszy, 3 duplikaty, 0 braków, poprawne zakresy, kategorie i miasta, typ datetime, suma wartości sprzedaży); rower za 4 500 zł **zostaje**; ramka wejściowa **nie jest modyfikowana**; oryginalny plik nie jest nadpisywany. |
| `test_heart_data.py` | 5 | Cleveland 303 × 14 i 4 + 2 braki; po czyszczeniu 303 × 19, imputacja `{ca: 0, thal: 3}`, 139 chorych, rozkład `num` `{0:164, 1:55, 2:36, 3:35, 4:13}`, 206 mężczyzn / 97 kobiet; `choroba` jest binarna i równa `num > 0`; dane z czterech ośrodków: 899 wierszy, 495 chorych, 4 ośrodki, 202 braki cholesterolu; `czysc_surowy_76` na małej ręcznie zrobionej próbce. |
| `test_eda_sql.py` | 4 | Filtry (72 mężczyzn 55+ chorych, 39 kobiet 60+), χ² p < 1e-5, r(naczynia, choroba) ≈ 0,46, macierz korelacji 10×10 z jedynkami na przekątnej; tabele grupowe sumują się do 303 / 139; liczby z Zadania 3 (485, 86, 55,1 %, 23 odstające); **baza zgodna z Pandas** (liczba wierszy, brak błędów kluczy obcych, 13 zapytań, te same liczności, procenty i średni cholesterol). |
| `test_sklep.py` | 5 | Zadanie 5: istnieje pięć tabel, co najmniej 10 klientów / 15 produktów / 20 zamówień, brak naruszeń kluczy obcych, `PRAGMA foreign_keys` jest włączone, a klucze obce wskazują `Klienci`, `Zamowienia`, `Produkty`; ograniczenia odrzucają zły status, brakującego klienta i ilość 0 (`IntegrityError`); płatności równają się wartościom zamówień, a zamówienia o statusie *Nowe* ich nie mają; 13 zapytań zgodnych z Pandas (średnia cena porównana przez `round_half_up`, trzecie miejsce bez remisu); plik `.sql` wykonany w pustej bazie w pamięci daje 12/16/24/47/21 wierszy. Fixture `con` buduje bazę w folderze tymczasowym. |
| `test_lab6.py` | 5 | Laboratorium 6: czyszczenie (899 → 841 wierszy: 4 duplikaty, 54 wiersze bez celu), wyjście potoku bez braków i 15 kolumn; podział 672 / 169 oraz `RMSE = √MSE`, `0 < R² < 1`; trzy regresory, najlepszy ma najniższe RMSE, drzewo ma ujemne R², a krzywa głębokości pokazuje R² treningowe > 0,95 przy spadającym testowym; Iris – podział stratyfikowany 120 / 30 (po 10 z klasy), cztery dokładności, 5 foldów i siatka 20 kombinacji, wynik CV po ≥ przed, pięć przewidzianych gatunków i pięć wartości tętna (30-latek > 75-latek), co najmniej 6 plików wykresów. Fixture `W` uruchamia `uruchom_lab6` raz w folderze tymczasowym (ok. 3 s). |
| `test_modeling_bigdata.py` | 4 | Podział stratyfikowany 242/61 z podobnym odsetkiem chorych; ROC AUC regresji logistycznej > 0,85; `metryki_grupy` na przykładzie 4 wierszy (wszystkie metryki 0,5); optymalizacja typów zużywa < 30 % pamięci, `powiel(df, 10)` ma 3 030 wierszy. |

## Po co te testy
Zamrażają liczby cytowane w dokumentacji. Jeśli ktoś zmieni kod czyszczenia lub analizy i któraś liczba
się zmieni, test się wywali – więc dokumentacja Word nigdy po cichu nie rozjedzie się z kodem.
Pliki tymczasowe trafiają do `tmp_path` pytest, więc testy nigdy nie dotykają `outputs/`.
