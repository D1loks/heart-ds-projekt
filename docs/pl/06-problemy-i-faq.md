# 6. Problemy i FAQ

## Typowe problemy
| Objaw | Przyczyna | Rozwiązanie |
|---|---|---|
| `error: the following arguments are required: etap` | stara wersja wymagała argumentu etapu | wersja 1.0.0 ma wartość domyślną (`wszystko`); zaktualizuj `main.py` |
| `ModuleNotFoundError: No module named 'analiza_danych'` | skrypt uruchomiony z innego folderu lub jako `python zadania/x.py` | uruchamiaj z katalogu głównego: `python -m zadania.zadanie2_czyszczenie_danych` |
| `ModuleNotFoundError: polars` / `dask` | brak bibliotek opcjonalnych | `pip install polars "dask[dataframe]"`; bez nich te dwie metody zgłoszą błąd, reszta działa |
| Szczytowe RAM pokazuje `n/d` | system nie udostępnia licznika pamięci | nieszkodliwe; czas i wyniki są nadal mierzone |
| Wykresy się nie otwierają | domyślnie wykresy tylko się zapisują | dodaj `--pokaz` lub otwórz pliki PNG w `outputs/wykresy_heart/` |
| Uruchomienie wolne / dużo RAM | test Big Data 10 000× | `python main.py wszystko --szybko` |
| `PermissionError` dla `heart.db` | baza otwarta w innym programie (DB Browser) | zamknij go i uruchom ponownie (plik jest usuwany i budowany od nowa) |
| Polskie litery zepsute w Excelu | CSV otwarty w złym kodowaniu | pliki są w UTF-8 z BOM i z separatorem `;`; użyj *Dane → Z tekstu/CSV* |
| Zadanie 4 zatrzymuje się po pierwszym wykresie | `plt.show()` czeka na Ciebie | zamknij okno wykresu |

## FAQ
**Dlaczego nazwy są po polsku?** Przedmiot i sprawozdanie są po polsku; zobacz [słownik](07-slownik.md).

**Dlaczego `df.duplicated()` nie wystarcza dla pliku sprzedaży?** Powtórzone zakupy mają różne `id` i `data`;
klucz biznesowy `KLUCZ_DUPLIKATU` pomija te dwie kolumny.

**Dlaczego Pandas i SQL dają to samo zaokrąglenie?** Oba przechodzą przez `round_half_up` (strona Pandas) i `ROUND`
w SQLite (połówki w górę). Zwykłe `round` zaokrągla połówki do parzystej i tabele różniłyby się ostatnią cyfrą.

**Dlaczego model wybieramy walidacją krzyżową, a nie dokładnością na teście?** 61 wierszy testowych oznacza zmianę accuracy o 1,6 pkt na jednego pacjenta.

**Czy mogę użyć innego zbioru?** Tak: podaj plik z 14 kolumnami UCI i wskaż go w `CLEVELAND_RAW` w `config.py`.

## Jak rozbudować kod
| Zadanie | Gdzie |
|---|---|
| Nowy wykres | dodaj `wykres_8_…(df, out, show)` w `visualization.py` według tego samego wzoru; wywołaj go w `generuj_wykresy` |
| Nowe zapytanie SQL | dopisz `("tytuł", "SQL")` do `SQL_LIST` w `database.py`; zmień liczbę `13` w teście |
| Nowy model | dodaj wpis w `zbuduj_potoki` (`modeling.py`); tabela porównawcza i wykres ROC go uwzględnią (dodaj kolor w `wykres_krzywe_roc`) |
| Nowa reguła czyszczenia | napisz funkcję w `cleaning.py` i wywołaj ją w `sales.oczysc_sprzedaz` w odpowiednim kroku |
| Nowy etap | napisz `etap_xyz` w `pipeline.py`, dodaj nazwę do `choices` i `elif` w `main.py` |
| Zmiana kolorów | `config.py`, linie 63–65 |

## Konwencje
- Nazwy po polsku bez ogonków (`cisnienie`, `tetno`), funkcje jako czasowniki (`oczysc_sprzedaz`).
- Adnotacje typów przy każdej funkcji publicznej, docstring przy każdej funkcji.
- Żadnej pracy w czasie importu poza definicjami.
- Funkcje zwracają wartości; pliki zapisują i wypisują tylko `pipeline`, `main` i `zadania/*`.
