# `main.py` i `analiza_danych/__init__.py` – punkt wejścia

## `main.py` (wiersz poleceń)
**Cel.** Jedyny plik, który zwykle uruchamiasz. Parsuje wiersz poleceń i wywołuje właściwą funkcję
`analiza_danych.pipeline`. Długość pliku: 58 linii.

| Linie | Kod | Co robi |
|---|---|---|
| 1–11 | docstring | Przykłady użycia (widoczne w `help`). |
| 12 | `from __future__ import annotations` | Nowoczesna składnia typów. |
| 14–18 | importy | `argparse` (parser wiersza poleceń), `sys`, `pipeline`, `config as cfg`. |
| 21 | `def main(argv=None) -> int` | `argv=None` oznacza „użyj prawdziwego wiersza poleceń”; podanie listy ułatwia testowanie. Zwraca kod wyjścia. |
| 22 | `argparse.ArgumentParser(...)` | Tworzy parser; opis widać w `--help`. |
| 23–24 | argument `etap` | Pozycyjny; `nargs="?"` i `default="wszystko"` czynią go **opcjonalnym**, więc samo `python main.py` (lub przycisk Run w PyCharmie) działa. `choices=[...]` odrzuca nieznane nazwy. |
| 25 | `--szybko` | Flaga `store_true`: Big Data tylko do 1 000× (pomija plik z 3 mln wierszy). |
| 26 | `--pokaz` | Flaga `store_true`: otwiera okna wykresów zamiast tylko zapisu PNG. |
| 27 | `a = p.parse_args(argv)` | Wczytuje argumenty do obiektu `a`. |
| 29 | `mnozniki = … if a.szybko else …` | Wybiera mnożniki Big Data: `(1, 10, 100, 1000)` lub `(1, 10, 100, 1000, 10000)`. |
| 30 | `cfg.ensure_dirs()` | Tworzy foldery wyjściowe. |
| 31–40 | `wszystko`, `zadanie2`, `zadanie3`, `zadanie5`, `lab6` | Uruchamiają cały potok lub pojedyncze zadanie. |
| 41–53 | pozostałe etapy | Wszystkie pozostałe etapy potrzebują przygotowanego DataFrame, więc najpierw działa `etap_przygotowanie()` (42; `_, df, _` pomija nieużywane wartości). Potem `if/elif` rozdziela: `eksploracja` (43–44), `wykresy` (45–47; potrzebuje macierzy korelacji z etapu eksploracji), `sql` (48–49), `ml` (50–51), `bigdata` (52–53). |
| 50 | `return 0` | Kod wyjścia 0 = sukces. |
| 57–58 | `if __name__ == "__main__": sys.exit(main())` | Uruchamia się tylko przy bezpośrednim wykonaniu pliku, nie przy imporcie; przekazuje wartość zwrotną systemowi operacyjnemu. |

### Polecenia
| Polecenie | Efekt |
|---|---|
| `python main.py` | wszystko (ok. 20–45 s, zależnie od komputera) |
| `python main.py wszystko --szybko` | wszystko bez skalowania 10 000× |
| `python main.py przygotowanie` | etapy 1–2 |
| `python main.py eksploracja` | etap 3 |
| `python main.py wykresy [--pokaz]` | etap 4 |
| `python main.py sql` | etap 5 |
| `python main.py ml` | etap 6 |
| `python main.py bigdata` | etap 7 |
| `python main.py zadanie2` / `zadanie3` / `zadanie5` / `lab6` | zadania 2 / 3 / 5 / laboratorium 6 (zadanie 5 = baza `sklep_internetowy` i 13 zapytań SQL; `lab6` = regresja, Iris, CV, GridSearchCV) |

## `analiza_danych/__init__.py`
Linie 1–23 to docstring (autor, lista wszystkich modułów, zastrzeżenie o celu edukacyjnym). Linia 24 ustawia
`__version__ = "1.0.0"`. Plik oznacza też folder jako **pakiet** Pythona, dzięki czemu działa
`from analiza_danych import eda`.
