# Dokumentacja programistyczna (polski)

**Projekt:** *Analiza czynników związanych z występowaniem chorób serca* – aplikacja w Pythonie
na przedmiot *Analiza zestawów danych* (WSPA Lublin, Informatyka – SI).
**Autor:** Danylo Chubatiuk, nr albumu 24132. **Wersja:** 1.0.0.
**Wyłącznie cel edukacyjny – model nie jest narzędziem diagnostycznym.**

To dokumentacja dla programisty. Wyjaśnia, co robi każdy moduł, a na stronach modułów – co robi
każda linia lub blok kodu. Wersja angielska: [`../en/`](../en/README.md).
(Dokument Word w `docs/` to *sprawozdanie z projektu*; ten katalog to *dokumentacja kodu*.)

## Kolejność czytania
| # | Strona | Dowiesz się |
|---|---|---|
| 1 | [Przegląd](01-przeglad.md) | co robi projekt i po co |
| 2 | [Instalacja i uruchamianie](02-instalacja-i-uruchamianie.md) | jak zainstalować i uruchomić |
| 3 | [Architektura](03-architektura.md) | foldery, moduły, przepływ danych, decyzje projektowe |
| 4 | [Dane](04-dane.md) | pliki wejściowe, kolumny, zmienne pochodne, pliki wynikowe |
| 5 | Opis modułów (poniżej) | co robi każda linia kodu |
| 6 | [Wyniki](05-wyniki.md) | najważniejsze liczby uzyskane przez kod |
| 7 | [Problemy i FAQ](06-problemy-i-faq.md) | typowe kłopoty, jak rozbudować kod |
| 8 | [Słownik](07-slownik.md) | nazwy polskie ↔ angielskie, pojęcia |

## Opis modułów (linia po linii)
| Moduł | Etap / zadanie | Strona |
|---|---|---|
| `main.py`, `__init__.py` | punkt wejścia (wiersz poleceń) | [main](modules/main.md) |
| `config.py` | ścieżki, stałe, paleta | [config](modules/config.md) |
| `utils.py` | zaokrąglanie, JSON, logi, zapis wykresów | [utils](modules/utils.md) |
| `cleaning.py` | uniwersalne czyszczenie (Zadanie 2) | [cleaning](modules/cleaning.md) |
| `sales.py` | czyszczenie sprzedaży sklepu (Zadanie 2) | [sales](modules/sales.md) |
| `heart_data.py` | wczytanie i przygotowanie danych (Etapy 1–2) | [heart_data](modules/heart_data.md) |
| `profil.py` | charakterystyka datasetu (Zadanie 1) | [profil](modules/profil.md) |
| `eda.py` | Pandas + NumPy + testy (Zadanie 3, Etap 3) | [eda](modules/eda.md) |
| `visualization.py` | 7 wykresów (Etap 4) | [visualization](modules/visualization.md) |
| `database.py` | SQLite + 13 zapytań (Etap 5) | [database](modules/database.md) |
| `sklep.py` | baza `sklep_internetowy`, ERD, 13 zapytań SQL (Zadanie 5) | [sklep](modules/sklep.md) |
| `lab6.py` | regresja, klasyfikacja Iris, CV, GridSearchCV, predykcja (Laboratorium 6) | [lab6](modules/lab6.md) |
| `modeling.py` | klasyfikacja Scikit-learn (Etap 6) | [modeling](modules/modeling.md) |
| `bigdata.py` | pamięć i skalowanie (Etap 7) | [bigdata](modules/bigdata.md) |
| `pipeline.py` | orkiestracja etapów | [pipeline](modules/pipeline.md) |
| `zadania/*.py` | samodzielne skrypty zadań 1–5 i Lab 6 | [zadania](modules/zadania.md) |
| `tests/*.py` | 36 testów automatycznych | [tests](modules/tests.md) |

## Jak czytać stronę modułu
Każda strona zaczyna się od celu modułu, potem jest tabela *Linie | Kod | Co robi*. Numery linii
dotyczą pliku w wersji 1.0.0; po edycji numery się przesuną, ale kolejność bloków pozostaje ta sama.
Nazwy w kodzie są polskie (`wiek`, `choroba`, `plec`); zobacz [słownik](07-slownik.md).
