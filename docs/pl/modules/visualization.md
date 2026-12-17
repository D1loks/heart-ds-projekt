# `visualization.py` – wykresy (Etap 4)

**Cel.** Siedem wykresów Matplotlib/Seaborn dla danych Cleveland, każdy zapisany jako PNG w
`outputs/wykresy_heart/`. Każda funkcja `wykres_N_*` przyjmuje DataFrame i folder wyjściowy, zapisuje
plik i zwraca jego ścieżkę (niektóre zwracają też liczby do raportu). Kolory mają stałe znaczenie:
niebieski = brak choroby, pomarańczowy = choroba, fiolet = kobiety, zieleń = mężczyźni.
Długość pliku: 188 linii. Zależy od `matplotlib`, `seaborn`, `numpy`, `pandas`, `config`, `utils`.

## Opis linia po linii

| Linie | Kod | Co robi |
|---|---|---|
| 1–6 | docstring | Przegląd i znaczenie kolorów. |
| 9–19 | importy | `Path`, `pyplot`, `numpy`, `pandas`, `seaborn`, `LinearSegmentedColormap` (własne skale kolorów), `Line2D` (ręcznie robione wpisy legendy), `config`, `save_fig`, `setup_style`. |
| 21 | `E = cfg.ETYKIETY_WIEKU` | Skrót czterech etykiet grup wiekowych (ustala kolejność na osi x). |
| 24–25 | `_pl(v, n)` | Formatuje liczbę z przecinkiem dziesiętnym do etykiet (`45,9`). |
| 28–49 | **Wykres 1 – słupki grupowane** `wykres_1_slupkowy_plec_wiek` | 30–31: dla każdej grupy wieku × płci liczba `n` i odsetek chorych. 32–34: figura, pozycje x `np.arange(4)`, szerokość słupka 0,36. 35–40: pętla po dwóch płciach; `xs` przesuwa słupki w lewo/prawo od środka grupy; `ax.bar` je rysuje; pętla wewnętrzna wypisuje `"xx,x %\n(n=…)"` nad słupkiem. 41–48: znaczniki osi, limit y 0–100, tytuły, legenda bez ramki, ukryta pionowa siatka. 49: `save_fig`. |
| 52–65 | **Wykres 2 – histogram skumulowany** `wykres_2_histogram_wiek` | `sns.histplot` z `hue="choroba_opis"`, `multiple="stack"`, przedziały 5-letnie w zakresie 25–80; stała kolejność i kolory; tytuł legendy zmieniany przez `ax.get_legend()`. |
| 68–92 | **Wykres 3 – liniowy** `wykres_3_liniowy_tetno_wiek` | 73: `pd.cut` na przedziały 5-letnie (25–29, …); 74–75: groupby przedział × status → `n`, średnie tętno; 76: **przedziały z mniej niż 5 pacjentami są pomijane**; 77: środek przedziału = lewy brzeg + 2,5; 79–82: jedna linia na status z markerami i etykietą przy pierwszym punkcie; 86–87: limity osi; 90: adnotacja o pominiętych przedziałach; 91: punkty zwracane do raportu. |
| 95–120 | **Wykres 4 – punktowy + trend** `wykres_4_punktowy_wiek_tetno` | Kolor = status, kształt znacznika = płeć (koło/trójkąt). 103–111: dla każdego statusu rysuje dwie grupy punktów, dopasowuje `np.polyfit(wiek, tętno, 1)` dla wszystkich pacjentów danego statusu i rysuje prostą między min a max wieku; nachylenie i wyraz wolny trafiają do `trend`. 112–116: ręczna legenda z `Line2D` pod wykresem. |
| 123–139 | **Wykres 5 – boxploty** `wykres_5_boxplot_chol_cisnienie` | Dwa panele (cholesterol, ciśnienie) wg statusu i płci; `gap=.1` oddziela pudełka; legendy paneli są usuwane (135), a jedna wspólna legenda stoi na dole. |
| 142–144 | `ETYKIETY_KORELACJI` | Mapuje nazwy kolumn na czytelne etykiety heatmapy. |
| 147–160 | **Wykres 6 – heatmapa korelacji** `wykres_6_heatmapa_korelacji` | 150: `np.triu(..., k=1)` maskuje górny trójkąt (macierz jest symetryczna); 151: rozbieżna paleta niebieski–szary–pomarańczowy; 153–154: `sns.heatmap` z adnotacjami do 2 miejsc i stałym zakresem −1…1; 159: etykiety osi obrócone o 40°. |
| 163–176 | **Wykres 7 – słupki wg typu bólu** `wykres_7_slupkowy_typ_bolu` | Odsetek chorych w czterech typach bólu w stałej kolejności (`.loc[kolej]`), wartość i n nad każdym słupkiem. |
| 179–188 | `generuj_wykresy` | Wywołuje `setup_style()`, ustala folder, buduje wszystkie siedem wykresów, zbiera dane pomocnicze wykresów 3 i 4 oraz listę nazw plików (`p.name` każdej ścieżki). |
