# `eda.py` – eksploracja danych (Zadanie 3 / Etap 3)

**Cel.** Analiza pacjentów w Pandas + NumPy + SciPy. Dwa punkty wejścia:
`przeprowadz_eda(df)` dla danych Cleveland (303 wiersze, główna analiza projektu) i
`eda_osrodki(df)` dla danych z czterech ośrodków (899 wierszy, Zadanie 3). Każda funkcja zwraca zwykły słownik,
który trafia do `outputs/results.json`. Długość pliku: 204 linie. Zależy od `numpy`, `pandas`,
`scipy.stats`, `config`, `utils.pct1`, `utils.r_up`.

## Opis linia po linii

| Linie | Kod | Co robi |
|---|---|---|
| 1–6 | docstring | Wyjaśnia dwa punkty wejścia. |
| 9–14 | importy | `numpy`, `pandas`, `scipy.stats`, `config`, funkcje zaokrąglające. |
| 18–30 | `agreguj(g)` | Przyjmuje obiekt **pogrupowany** (`df.groupby(...)`). Nazwana agregacja (24–26) daje `liczba` (liczba wierszy), `chorzy` (suma kolumny 0/1), `odsetek_chorych` (własna funkcja `pct1`) oraz średnie: wiek, ciśnienie, cholesterol, tętno maks. Linie 27–29 zaokrąglają każdą kolumnę `sr_*` half-up, by liczby były równe `ROUND(AVG())` w SQLite. |
| 33–37 | `tabele_grupowe(df)` | Trzy tabele agregacji tą samą funkcją: wg płci, wg grupy wiekowej (`observed=False` zachowuje puste kategorie) i wg płeć × grupa wiekowa. |
| 41–46 | `test_chi2(a, b)` | Test niezależności χ² Pearsona. `pd.crosstab` buduje tabelę kontyngencji; `chi2_contingency(..., correction=False)` wykonuje test bez poprawki Yatesa; V Craméra = √(χ² / (N·(min(wiersze, kolumny) − 1))) mierzy siłę związku. Zwraca `chi2`, `dof`, `p`, `V_Cramera`. |
| 49–57 | `testy_mann_whitney(df, kolumny)` | Dla każdej kolumny liczbowej porównuje chorych (`x1`) i zdrowych (`x0`) nieparametrycznym testem U Manna–Whitneya (dwustronnym); wcześniej odrzuca NaN. Wynik: mediany, U, p i flaga `p < 0,05`. |
| 61–77 | `operacje_numpy(df)` | Pokaz NumPy. 63–66: kolumny do tablic; 67: r Pearsona (wiek vs tętno maks.) z macierzy korelacji; 68: z-score cholesterolu (odchylenie z próby, `ddof=1`); 69: `np.where` – flaga dwuwartościowa „wysokie ciśnienie i cholesterol”; 70: `np.select` – trzy kategorie ciśnienia (<120, <140, reszta); 71: `np.polyfit(w, hr, 1)` – nachylenie i wyraz wolny prostej; 72–77: słownik wyników (średnia, mediana, odchylenie, percentyle 25/50/75/95, liczba |z| > 3, liczności kategorii, współczynniki prostej). |
| 81–86 | docstring `przeprowadz_eda` | Wymienia zakres pełnej analizy. |
| 87–88 | | `num` = pięć kolumn liczbowych; `R` = słownik wyników. |
| 90–96 | **filtrowanie** | Cztery filtry: mężczyźni ≥ 55 lat i chorzy (72), cholesterol > 240 i ciśnienie ≥ 140, kobiety ≥ 60 lat przez `df.query` (39), bezobjawowi i chorzy. Zapisywane są tylko liczności. |
| 98–102 | **sortowanie** | 5 najwyższych cholesterolów (`sort_values` malejąco) i 5 najmłodszych chorych (wiek rosnąco, cholesterol malejąco). |
| 104–108 | **agregacje** | Trzy tabele z `tabele_grupowe`, zamienione na rekordy (kategoria grupy wieku rzutowana na `str` dla JSON). |
| 110–119 | **statystyki opisowe** | 111–112: średnia/mediana/odchylenie/min/max/suma kolumn liczbowych (transponowane, zaokrąglone half-up); 113–114: średnia/mediana/odchylenie wg statusu choroby; 115–119: dla sześciu kolumn kategorycznych liczba i odsetek chorych w każdej kategorii. |
| 121–126 | **korelacje** | 122: macierz Pearsona (zwracana do heatmapy); 123: korelacje z `choroba` posortowane wg wartości bezwzględnej; 124: to samo metodą Spearmana; 126: wiek vs tętno. Najsilniejsza: liczba naczyń, r = 0,46. |
| 128–138 | **NumPy i testy** | Blok NumPy; χ² dla płeć × choroba (χ² = 23,22, p < 0,001, V = 0,28) i grupa wiekowa × choroba; Mann–Whitney dla 6 zmiennych; ρ Spearmana wiek–choroba osobno dla kobiet i mężczyzn (pętla 133–137). |
| 139 | `return R, corr` | Wyniki i macierz korelacji. |
| 143–145 | `eda_osrodki` | Analiza czterech ośrodków; ten zbiór **zawiera NaN** (np. 202 braki cholesterolu), więc metody Pandas je pomijają, a NumPy używa funkcji `nan*`. |
| 147 | | Początek `R`: liczba wierszy, kolumn i NaN w kolumnach. |
| 149–154 | filtrowanie | Pacjenci powyżej 60 lat; typ bólu 4 (485 pacjentów, 78,6 % chorych); cholesterol > 240 i ciśnienie > 140 (86, 69,8 % chorych); chore kobiety. |
| 156–157 | sortowanie | Ośmiu najstarszych pacjentów (NaN trafiają na koniec). |
| 159–163 | agregacja | `agg(["mean","median","min","max"])` dla czterech kolumn; liczba i odsetek chorych (495, 55,1 %). |
| 165–172 | `groupby` | Odsetek chorych wg płci, wg typu bólu (liczba, udział, średni wiek, tętno, cholesterol), wg poziomu `num` i wg ośrodka. |
| 174–180 | describe + IQR | `describe()` dla 11 kolumn; 177–180: odstające cholesterolu regułą IQR (23 wartości). |
| 182–188 | korelacje | Korelacje z `choroba`; 186–188 – pięć najsilniejszych par: górny trójkąt wybierany `np.triu`, spłaszczany `stack()` i sortowany wg wartości bezwzględnej. |
| 190–204 | NumPy z NaN | 191–193: kolumny jako tablice `float`; 194: zagnieżdżone `np.where` klasyfikuje cholesterol jako *Brak / Wysoki / Norma*; 195: tętno jako % maksimum przewidywanego dla wieku (220 − wiek); 198–203: `nanmean`, `nanstd`, `nanmedian`, `nanpercentile`, średnie tętno chorych/zdrowych przez maskę logiczną (`~` ją negowuje) oraz odsetek chorych przy wysokim vs prawidłowym cholesterolu. |
