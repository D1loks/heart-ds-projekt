# `main.py` and `analiza_danych/__init__.py` – entry point

## `main.py` (command-line interface)
**Purpose.** The only file you normally run. It parses the command line and calls the right
function of `analiza_danych.pipeline`. File length: 58 lines.

| Lines | Code | What it does |
|---|---|---|
| 1–11 | docstring | Usage examples (shown by `help`). |
| 12 | `from __future__ import annotations` | Modern type-hint syntax. |
| 14–18 | imports | `argparse` (command-line parser), `sys`, `pipeline`, `config as cfg`. |
| 21 | `def main(argv=None) -> int` | `argv=None` means "use the real command line"; passing a list makes the function testable. Returns an exit code. |
| 22 | `argparse.ArgumentParser(...)` | Creates the parser; the description appears in `--help`. |
| 23–24 | `etap` argument | Positional, `nargs="?"` and `default="wszystko"` make it **optional**, so a bare `python main.py` (or PyCharm's Run button) works. `choices=[...]` rejects unknown names. |
| 25 | `--szybko` | `store_true` flag: Big Data only up to 1 000× (skips the 3-million-row file). |
| 26 | `--pokaz` | `store_true` flag: open chart windows instead of only saving PNG. |
| 27 | `a = p.parse_args(argv)` | Reads the arguments into the object `a`. |
| 29 | `mnozniki = … if a.szybko else …` | Chooses the Big Data multipliers: `(1, 10, 100, 1000)` or `(1, 10, 100, 1000, 10000)`. |
| 30 | `cfg.ensure_dirs()` | Creates the output folders. |
| 31–40 | `wszystko`, `zadanie2`, `zadanie3`, `zadanie5`, `lab6` | Run the full pipeline or a single task. |
| 41–53 | other stages | All remaining stages need the prepared DataFrame, so `etap_przygotowanie()` runs first (42; `_, df, _` ignores the unused values). Then `if/elif` dispatches: `eksploracja` (43–44), `wykresy` (45–47; needs the correlation matrix from the exploration stage), `sql` (48–49), `ml` (50–51), `bigdata` (52–53). |
| 54 | `return 0` | Exit code 0 = success. |
| 57–58 | `if __name__ == "__main__": sys.exit(main())` | Runs only when the file is executed directly, not when imported; hands the return value to the operating system. |

### Commands
| Command | Effect |
|---|---|
| `python main.py` | everything (about 20–45 s, depending on the computer) |
| `python main.py wszystko --szybko` | everything without the 10 000× scaling |
| `python main.py przygotowanie` | stages 1–2 |
| `python main.py eksploracja` | stage 3 |
| `python main.py wykresy [--pokaz]` | stage 4 |
| `python main.py sql` | stage 5 |
| `python main.py ml` | stage 6 |
| `python main.py bigdata` | stage 7 |
| `python main.py zadanie2` / `zadanie3` / `zadanie5` / `lab6` | tasks 2 / 3 / 5 / laboratory 6 (task 5 = `sklep_internetowy` database and 13 SQL queries; `lab6` = regression, Iris, CV, GridSearchCV) |

## `analiza_danych/__init__.py`
Lines 1–23 are a docstring (author, list of all modules, educational-use disclaimer). Line 24 sets
`__version__ = "1.0.0"`. The file also marks the folder as a Python **package**, so
`from analiza_danych import eda` works.
