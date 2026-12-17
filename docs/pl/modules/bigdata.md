# `bigdata.py` – duże zbiory danych i optymalizacja pamięci (Etap 7)

**Cel.** Cleveland ma tylko 303 wiersze, więc skalowanie jest **symulowane**: wiersze są powielane
10×, 100×, 1 000× i 10 000× (≈ 3 mln wierszy, CSV ≈ 75 MB). Powielone wiersze nie wnoszą informacji
statystycznej, ale pokazują prawdziwy koszt pamięci i czasu. Moduł mierzy pamięć DataFrame, zmniejsza ją
przez dobór mniejszych typów i porównuje cztery sposoby policzenia tej samej agregacji, **każdy w osobnym
procesie**, by dało się zmierzyć szczytowe RAM. Długość pliku: 246 linii. Zależy od `numpy`, `pandas`,
`subprocess`, `config`, `utils.fmt_pl`; opcjonalnie `polars`, `dask`.

## Opis linia po linii

| Linie | Kod | Co robi |
|---|---|---|
| 1–6 | docstring | Wyjaśnia symulację. |
| 9–20 | importy | `json`, `os`, `subprocess`, `sys`, `time`, `Path`, `numpy`, `pandas`, `config`, `fmt_pl`. |
| 24–31 | `uzycie_pamieci(df)` | `memory_usage(deep=True)` liczy rzeczywisty rozmiar także kolumn tekstowych; odrzuca wpis indeksu; tabela KB na kolumnę z udziałem w całości; zwraca sumę KB, bajty na wiersz i sześć największych kolumn. |
| 34–45 | `optymalizuj_typy(d)` | Kopia ramki; każdy `int64` zmniejszony do najmniejszego mieszczącego dane typu całkowitego (`pd.to_numeric(downcast="integer")`); `float64` → `float32`; trzy kolumny tekstowych etykiet stają się `category` (zapis raz + małe kody liczbowe). Wynik: 54,2 KB → 7,9 KB (−85,4 %). |
| 48–50 | `powiel(d, k)` | `np.tile(np.arange(n), k)` tworzy ciąg indeksów 0…n−1 powtórzony k razy; `iloc` wybiera te wiersze; `reset_index(drop=True)`. |
| 53–60 | `czas_groupby(d, n=3)` | Trzy razy wykonuje to samo `groupby(["plec","grupa_wiekowa"])["choroba"].mean()` z `time.perf_counter()` i zwraca **minimum** (najmniej zakłócone przez inne procesy). |
| 63–80 | `skalowanie(df, mnozniki)` | Dla każdego mnożnika: powiel, zoptymalizuj, zapisz pamięć (MB) i czas `groupby` dla obu wersji; pamięć zwalniana przez `del`. 78: bajty na wiersz z największej próby; 79: liniowa ekstrapolacja do 10 mln, 100 mln i 1 mld wierszy w GB. |
| 84–116 | `_PRE` | **Tekst kodu Pythona** dołączany na początku każdego skryptu pomiarowego. Ustawia ścieżkę dużego pliku (`BIG`), definiuje `hwm()` – szczytową pamięć bieżącego procesu w MB: w Windows przez `ctypes` → `GetProcessMemoryInfo().PeakWorkingSetSize` (88–103), w Linuksie z pola `VmHWM` w `/proc/self/status` (104–108), w macOS przez `resource.getrusage` (109–111); przy każdym błędzie `None`. `out(d)` dodaje `hwm` i wypisuje jedną linię JSON. |
| 118–153 | `_KODY` | Słownik *nazwa metody → kod skryptu pomiarowego*: (1) Pandas czyta cały CSV; (2) Pandas z `chunksize=250 000` – czyta porcjami i dodaje częściowe wyniki `groupby` (`acc.add(part, fill_value=0)`), zapamiętując tylko największy rozmiar porcji; (3) Polars lazy (`scan_csv` … `collect`); (4) Dask; (5) punkt odniesienia – interpreter z zaimportowanym Pandas, który nic nie robi, do odjęcia pamięci startowej. |
| 156–162 | `_uruchom(kod)` | `subprocess.run([sys.executable, "-c", kod])` uruchamia **nowy proces Pythona** i przechwytuje jego wyjście jako UTF-8 (`errors="replace"` dla Windows). Ostatnia linia stdout jest parsowana jako JSON; przy błędzie zwracane jest ostatnie 400 znaków tekstu błędu. |
| 165–202 | `porownaj_narzedzia` | 171–180: zapisuje duży CSV (7 kolumn × 3,03 mln wierszy), mierzy czas i rozmiar zapisu, zwalnia DataFrame. 181–189: uruchamia każdy skrypt i zachowuje czas, szczytowe RAM (`None`, gdy nie da się zmierzyć), wynik oraz pamięć DataFrame/porcji; brak biblioteki jest raportowany jako błąd tylko tej metody. 190–197: buduje tabelę porównawczą; kolumna „wynik zgodny z pandas” porównuje wynik każdej metody z wzorcem. 198: usuwa tymczasowy CSV. Typowe szczytowe RAM: Pandas ≈ 570 MB, chunksize ≈ 190–198 MB. |
| 205–215 | `uruchom_bigdata` | Cały etap: pamięć → optymalizacja → skalowanie → porównanie narzędzi → wygenerowane odpowiedzi. |
| 218–246 | `odpowiedzi_big_data(R)` | Buduje w Markdown odpowiedź na pytania z polecenia **wyłącznie ze zmierzonych liczb** (tekst nigdy nie może przeczyć danym). 221–231: wyciąga liczby ze słownika wyników i formatuje je przez `fmt_pl`; 232–246: jeden f-string. |
