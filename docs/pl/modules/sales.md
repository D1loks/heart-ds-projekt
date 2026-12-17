# `sales.py` – czyszczenie danych o sprzedaży sklepu (Zadanie 2)

**Cel.** Czyści plik `sprzedaz_sklepu.csv`, który celowo zawiera problemy: braki, powtórzone zakupy,
niejednolity zapis, wartości błędne (ilość −2, ocena 6) i drogą wartość odstającą (rower za 4 500 zł).
Moduł wykonuje wszystkie kroki z polecenia, zbiera raport przed/po oraz zapisuje oczyszczony CSV i raport w Markdown.
Długość pliku: 166 linii. Zależy od `cleaning`, `config`, `utils.round_half_up`, `pandas`.

## Publiczne API
| Funkcja | Zwraca | Opis |
|---|---|---|
| `wczytaj_sprzedaz_sklepu(sciezka=None)` | `DataFrame` | Czyta surowy CSV (`utf-8-sig` usuwa BOM). |
| `charakterystyka(df)` | `dict` | Polecenie 1: wymiary, kolumny, typy, liczba i procent braków, pełne duplikaty. |
| `oczysc_sprzedaz(df, strategia_ceny="grupowa")` | `(DataFrame, dict)` | Czyści dane i buduje raport. |
| `zapisz_wyniki(d, raport, katalog=None)` | `Path` | Zapisuje `sprzedaz_sklepu_clean.csv` i `raport_czyszczenie.md`. |
| `raport_markdown(r)` | `str` | Buduje raport (sekcje A–D) w Markdown. |

## Opis linia po linii

| Linie | Kod | Co robi |
|---|---|---|
| 1–7 | docstring | Opisuje problemy pliku i rolę modułu. |
| 8 | `from __future__ import annotations` | Nowoczesna składnia typów. |
| 10–16 | importy | `Path`, `pandas`, `cleaning`, `config`, `round_half_up`. |
| 18 | `KLUCZ_DUPLIKATU` | Kolumny identyfikujące „ten sam zakup”: `kategoria, produkt, cena, ilosc, miasto, ocena`. `id` i `data` są **celowo pominięte** – powtórzone zakupy mają różne id i daty, więc samo `df.duplicated()` nic nie znajduje. |
| 21–23 | `wczytaj_sprzedaz_sklepu` | `pd.read_csv(ścieżka lub domyślna, encoding="utf-8-sig")`. |
| 26–31 | `charakterystyka` | Zbiera profil danych w słowniku; wszystkie liczby rzutowane na zwykłe `int`/`float`, by słownik dało się zapisać jako JSON. |
| 34–47 | sygnatura i docstring `oczysc_sprzedaz` | Docstring wymienia sześć kroków i **wyjaśnia, dlaczego kolejność ma znaczenie**: tekst ujednolicamy *przed* wykrywaniem duplikatów, inaczej `Krakow` i `Kraków` ukryłyby duplikaty. |
| 48 | `r = {"przed": charakterystyka(df)}` | Słownik raportu; pierwszy wpis = stan przed czyszczeniem. |
| 49 | `r["braki_przed"] = …` | Raport braków (`cleaning.raport_brakow`) zamieniony na listę rekordów. |
| 50 | `d = df.copy()` | Praca na kopii; wejściowy DataFrame nigdy nie jest zmieniany (sprawdza to test jednostkowy). |
| 52–55 | **Krok 1 – typy** | `to_datetime` dla `data`; `to_numeric(errors="coerce")` zamienia nieparsowalne liczby na `NaN` zamiast zgłaszać błąd. |
| 57–62 | **Krok 2 – tekst** | Zapamiętuje unikalne zapisy sprzed czyszczenia, ujednolica `kategoria` i `miasto` funkcją `ujednolic_kategorie`, zapisuje listy przed/po (7 → 4 kategorie, 12 → 6 miast). |
| 64–69 | **Krok 3 – duplikaty** | Liczy pełne duplikaty (tu 0); buduje maskę duplikatów biznesowych (`keep="first"`), by zaraportować powtórzone wiersze (id 12, 16, 20); `usun_duplikaty` je usuwa (20 → 17 wierszy). Data zamieniona na tekst, żeby dało się ją zapisać w JSON. |
| 71–77 | **Krok 4 – wartości błędne** | Maski dla ilości `< 1` i oceny poza `1–5`; wadliwe wiersze trafiają do raportu (Lampa −2, Stół 6), a wartości zamieniane są na `NaN` – „właściwej” wartości się nie zgaduje. |
| 79–90 | **Krok 5 – uzupełnienie braków** | Liczy braki; zapamiętuje globalną medianę ceny (224,99); cena ← **mediana w obrębie kategorii** (lub globalna, gdy `strategia_ceny != "grupowa"`); ilość i ocena ← mediana globalna; ocena zaokrąglona half-up do liczby całkowitej; obie kolumny rzutowane na `int`; użyte mediany trafiają do raportu. |
| 92–93 | **Krok 6 – wartość sprzedaży** | `wartosc_sprzedazy = cena × ilosc`, zaokrąglone do 2 miejsc. |
| 95–99 | odstające | Granice IQR dla ceny; rekordy poza nimi są **raportowane, nie usuwane** (rower za 4 500 zł to realna cena). |
| 101–108 | statystyki „po” | Liczba wierszy/NaN/duplikatów, średnia/min/max ceny, łączna wartość sprzedaży, liczby i sprzedaż wg kategorii i miasta, typy. |
| 109–118 | porównanie przed/po | Konwertuje oryginalne kolumny liczbowe i zapisuje pary `[przed, po]`: wiersze, NaN, średnia cena/ilość/ocena, liczba unikalnych miast i kategorii. |
| 119 | `return d, r` | Oczyszczona ramka i raport. |
| 122–128 | `zapisz_wyniki` | Tworzy folder, zapisuje oczyszczony CSV (oryginał nigdy nie jest nadpisywany) i raport Markdown; zwraca ścieżkę CSV. |
| 131–166 | `raport_markdown` | Buduje sekcje A–D (charakterystyka, problemy, operacje, wynik) jednym f-stringiem. Pomocnicza `f()` zamienia `.` na `,` (polskie ułamki). |

## Oczekiwany wynik (sprawdzany testami)
20 wierszy → 17 wierszy, 0 braków, 0 duplikatów; kategorie `Dom, Elektronika, Odzież, Sport`;
sześć miast; łączna sprzedaż 24 459,66 zł; średnia cena 894,70 zł.
