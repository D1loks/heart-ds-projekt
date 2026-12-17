# `utils.py` – funkcje pomocnicze

**Cel.** Małe, wielokrotnie używane narzędzia: logowanie, zaokrąglanie, formatowanie liczb, zapis JSON
oraz styl i zapis wykresów. Długość pliku: 102 linie. Zależy od `config`, `pandas`, `matplotlib`, `seaborn`.

## Opis linia po linii

| Linie | Kod | Co robi |
|---|---|---|
| 1 | docstring | Jednozdaniowy opis modułu. |
| 4–9 | importy | `json`, `logging`, `os`, `Decimal`/`ROUND_HALF_UP`, `Path`, `Any`. |
| 11 | `import matplotlib` | Importowany jako pierwszy, by wybrać backend **przed** `pyplot`. |
| 13–14 | `if not os.environ.get("MPLBACKEND") and not os.environ.get("DISPLAY") and os.name != "nt": matplotlib.use("Agg")` | Wybiera bezokienkowy backend **Agg** tylko wtedy, gdy użytkownik nie ustawił backendu, nie ma ekranu i system to nie Windows. Na serwerze wykresy trafiają od razu do plików; w Windows/macOS zostaje backend domyślny, więc `--pokaz` może otwierać okna. |
| 15–17 | `pyplot`, `pandas`, `seaborn` | Importowane po wyborze backendu (kolejność ma znaczenie). |
| 19 | `from . import config as cfg` | Względny import konfiguracji projektu. |
| 23–31 | `get_logger(nazwa)` | Zwraca logger wypisujący `GG:MM:SS \| POZIOM \| komunikat` na konsolę. Warunek `if not logger.handlers` konfiguruje go tylko raz – inaczej każde wywołanie dodawałoby kolejny handler i komunikaty by się dublowały. |
| 35–41 | `round_half_up(v, n)` | Zaokrągla połówki **w górę** na dokładnej wartości binarnej: `Decimal(float(v)).quantize(Decimal(1).scaleb(-n), ROUND_HALF_UP)`. `scaleb(-n)` daje krok `0.1`, `0.01` … Potrzebne, bo Pandas/NumPy zaokrąglają połówki do parzystej, a `ROUND` w SQLite w górę – ta funkcja sprawia, że tabele z obu źródeł są identyczne. |
| 44–46 | `pct1(s)` | Odsetek jedynek w serii 0/1 z jednym miejscem po przecinku. Używana jako funkcja agregująca w `groupby(...).agg(...)`. |
| 49–53 | `r_up(obj, n)` | Stosuje `round_half_up` element po elemencie: do każdej kolumny DataFrame (51–52) lub do Series (53). |
| 56–60 | `fmt_pl(x, n)` | Polski format liczb. `None` → `"n/d"` (brak danych; gdy nie da się zmierzyć RAM). W innym razie `f"{x:,.{n}f}"` daje `1,234.5`; potem `,` → twarda spacja, a `.` → `,`. |
| 64–65 | `_json_default(o)` | Rezerwa dla `json.dump` dla typów nieznanych JSON: skalary NumPy mają `.item()` (→ liczba Pythona), reszta zamieniana na tekst. |
| 68–74 | `save_json(results, path)` | Ustala ścieżkę (domyślnie `RESULTS_JSON`), tworzy folder, zapisuje JSON w UTF-8 z `ensure_ascii=False` (zachowuje polskie litery) i `indent=2`. |
| 77–80 | `load_json(path)` | Czyta plik zapisany przez `save_json`. |
| 84–90 | `setup_style()` | Motyw Seaborn `whitegrid` oraz `rcParams`: DPI (110 na ekranie, 170 przy zapisie), czcionka, kolory osi/siatki/tekstu, pogrubione tytuły. Daje wszystkim wykresom spójny wygląd. |
| 93–102 | `save_fig(fig, path, show)` | Tworzy folder; `tight_layout()` zapobiega ucinaniu etykiet; `savefig(..., bbox_inches="tight", facecolor="white")`; opcjonalnie `plt.show()`; `plt.close(fig)` zwalnia pamięć (inaczej zebrałoby się ok. 30 otwartych figur). Zwraca ścieżkę. |
