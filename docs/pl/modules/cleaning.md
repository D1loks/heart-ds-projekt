# `cleaning.py` – uniwersalne funkcje czyszczenia danych (Zadanie 2)

**Cel.** Funkcje niezależne od zbioru: braki danych, duplikaty, ujednolicanie tekstu, wartości błędne
i odstające. Używają ich `sales.py` (sprzedaż sklepu) i `heart_data.py` (choroby serca).
Długość pliku: 109 linii. Zależy od `numpy`, `pandas`, `unicodedata`.

## Opis linia po linii

| Linie | Kod | Co robi |
|---|---|---|
| 8–11 | importy | `unicodedata` (obsługa akcentów), `numpy`, `pandas`. |
| 13 | `_PL_ASCII = str.maketrans("ąćęłńóśźż", "acelnoszz")` | Tablica tłumaczeń zamieniająca polskie litery na ASCII (potrzebna, bo `ł` nie ma rozkładu w Unicode). |
| 14 | `_OGONKI` | Zbiór polskich liter diakrytycznych (małe i duże); służy do preferowania „poprawnej” pisowni. |
| 18–23 | `raport_brakow(df)` | `isnull().sum()` liczy NaN w kolumnach; procent = liczba / wiersze × 100; zwraca tylko kolumny z co najmniej jednym brakiem, malejąco. |
| 26–31 | `zamien_wartosc_na_nan(df, wartosc, kolumny)` | Kopiuje ramkę i zamienia „kod braku” (domyślnie `-9`, używany w surowych plikach UCI) na `NaN` w wybranych kolumnach. |
| 34–39 | `uzupelnij_mediana(s, grupy)` | Uzupełnia braki medianą. Bez `grupy`: mediana globalna. Z `grupy`: mediana **w obrębie każdej grupy** (`groupby(...).transform("median")`); gdy grupa nie ma żadnej wartości, zapasem jest mediana globalna (drugi `fillna`). |
| 42–45 | `uzupelnij_moda(s)` | Uzupełnia braki dominantą (wartością najczęstszą) i zwraca zarówno uzupełnioną serię, jak i użytą wartość (potrzebną w raporcie: `ca = 0`, `thal = 3`). |
| 49–54 | `usun_duplikaty(df, subset)` | Liczy duplikaty (`duplicated(subset=…)`), usuwa je zostawiając pierwsze wystąpienie, resetuje indeks i zwraca `{przed, duplikaty, po}`. `subset` pozwala porównywać tylko wybrane kolumny – kluczowe dla sprzedaży, gdzie powtórzone zakupy różnią się `id` i datą. |
| 58–61 | `_klucz(tekst)` | Klucz porównawczy: usuń spacje → `casefold()` (małe litery) → polskie→ASCII → rozkład Unicode NFKD z usunięciem znaków łączących. `Kraków`, `Krakow`, `kraków` dają `krakow`. |
| 64–81 | `ujednolic_kategorie(serie, mapowanie)` | Ujednolica warianty zapisu. 71: obcina spacje; 72–73: najpierw jawne mapowanie (ma pierwszeństwo przed regułami automatycznymi); 74–80: grupuje wartości po `_klucz` i w każdej grupie wybiera formę kanoniczną – wariant **z polskimi literami**, a gdy go brak, najczęstszy – zapisany wielką literą; 81: mapuje każdą wartość na formę kanoniczną (nie-teksty, np. NaN, zostają bez zmian). |
| 85–92 | `maska_poza_zakresem(s, dolna, gorna)` | Maska logiczna wartości spoza `[dolna, gorna]`; każda granica może być `None`. Zaczyna od serii samych `False` i łączy warunki operatorem OR (`\|=`). |
| 95–99 | `granice_iqr(s, k)` | Granice wartości odstających `Q1 − k·IQR` i `Q3 + k·IQR` (domyślnie `k = 1,5`, reguła Tukeya). |
| 102–109 | `odstajace_iqr(s, k)` | Słownik podsumowania: granice, liczba i odsetek odstających, min i max odstającej (`None`, gdy brak). |
