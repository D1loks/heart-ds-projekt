# `heart_data.py` – wczytanie i przygotowanie danych o chorobach serca

**Cel.** Czyta plik Cleveland (303 pacjentów, dane projektu) i plik z czterech ośrodków (899 pacjentów,
Zadanie 3), czyści je i dodaje kolumny pochodne. Długość pliku: 124 linie.
Zależy od `cleaning`, `config`, `numpy`, `pandas`.

## Publiczne API
| Funkcja | Opis |
|---|---|
| `wczytaj_cleveland(sciezka=None)` | Surowy plik Cleveland → DataFrame (`?` → `NaN`, liczby całkowite dopuszczające braki). |
| `dodaj_cechy(df)` | Dodaje `choroba`, `grupa_wiekowa` i opisy tekstowe. |
| `przygotuj_cleveland(raw)` | Pełne czyszczenie → `(DataFrame, raport)`. |
| `zapisz_dane(raw, df)` | Zapisuje `heart_raw.csv` i `heart_clean.csv` (`;`, UTF-8 BOM). |
| `wczytaj_osrodki(sciezka=None)` | Plik z czterech ośrodków → DataFrame z polskimi nazwami i kolumnami pochodnymi. |
| `czysc_surowy_76(raw)` | Logika czyszczenia surowego pliku z 76 atrybutami (z oryginalnego `clean_data.py`). |

## Opis linia po linii

| Linie | Kod | Co robi |
|---|---|---|
| 1–9 | docstring | Opisuje dwa zbiory danych. |
| 12–18 | importy | `Path`, `numpy`, `pandas`, `cleaning`, `config`. |
| 22–32 | `wczytaj_cleveland` | `read_csv(header=None, names=COLS_UCI, na_values="?")` – plik nie ma nagłówka, a braki oznacza `?`. Wszystkie kolumny poza `oldpeak` są rzutowane na `Int64` Pandas (typ całkowity, który może przechowywać `NaN`). |
| 35–43 | `dodaj_cechy` | Kopiuje ramkę; `choroba = (num > 0)` (0 = zdrowy, 1 = dowolny stopień choroby); `grupa_wiekowa` przez `pd.cut`; `plec_opis`, `typ_bolu_opis`, `choroba_opis` przez `.map()` słowników z `config`. |
| 46–52 | docstring `przygotuj_cleveland` | Kroki: inspekcja → uzupełnienie braków → duplikaty → zmiana nazw → odstające → kolumny pochodne. |
| 53 | | Raport zaczyna się od liczby wierszy i kolumn. |
| 54–56 | tabela typów | DataFrame z typem, liczbą unikalnych wartości, brakami, min i max dla każdej kolumny, zapisany jako rekordy. |
| 57–59 | braki | Kolumny z brakami (`ca` 4, `thal` 2) i liczba dotkniętych wierszy (6). |
| 61–65 | imputacja | Dla `ca` i `thal` funkcja `uzupelnij_moda` wstawia dominantę (ca = 0, thal = 3); użyte wartości trafiają do raportu. |
| 66–68 | | Rzutowanie z powrotem na `int64` (braków już nie ma), kontrola braków po (0) i duplikatów (0). |
| 70–72 | zmiana nazw + odstające | Zmienia nazwy kolumn na polskie; liczy odstające IQR dla 5 kolumn liczbowych (są **zachowane**); wywołuje `dodaj_cechy`. |
| 74–79 | rozkłady | Końcowy kształt (303 × 19), rozkład `num`, `choroba`, płci, min i max wieku. |
| 82–86 | `zapisz_dane` | Tworzy folder i zapisuje oba CSV (separator `;`, by Excel w Polsce otwierał je poprawnie). |
| 90–104 | `wczytaj_osrodki` | Czyta już oczyszczony plik z czterech ośrodków, zmienia nazwy kolumn, dodaje te same kolumny pochodne. Braki tu **nie są** uzupełniane (zostają `NaN`). |
| 107 | `KOLUMNY_KLINICZNE_76` | 11 kolumn zachowanych z surowego pliku z 76 atrybutami. |
| 110–124 | `czysc_surowy_76` | Zostawia kolumny kliniczne; zamienia kod `-9` na `NaN`; traktuje `chol == 0` i `trestbps == 0` jako „brak pomiaru” (wartość niemożliwa biologicznie); dodaje `target = (num > 0)`. |
