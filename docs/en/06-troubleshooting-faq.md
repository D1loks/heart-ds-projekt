# 6. Troubleshooting and FAQ

## Common problems
| Symptom | Cause | Fix |
|---|---|---|
| `error: the following arguments are required: etap` | old version required the stage argument | version 1.0.0 has a default (`wszystko`); update `main.py` |
| `ModuleNotFoundError: No module named 'analiza_danych'` | script started from another folder or file is run as `python zadania/x.py` | run from the project root: `python -m zadania.zadanie2_czyszczenie_danych` |
| `ModuleNotFoundError: polars` / `dask` | optional libraries missing | `pip install polars "dask[dataframe]"`; otherwise those two methods are reported as errors, the rest works |
| Peak RAM shows `n/d` | the system gives no memory counter | harmless; time and results are still measured |
| Charts do not open | by default charts are only saved | add `--pokaz`, or open the PNG files in `outputs/wykresy_heart/` |
| Run is slow / uses much RAM | the 10 000× Big Data test | `python main.py wszystko --szybko` |
| `PermissionError` on `heart.db` | the database is open in another program (DB Browser) | close it, run again (the file is deleted and rebuilt) |
| Polish letters broken in Excel | CSV opened with the wrong encoding | files are UTF-8 with BOM and `;` separator; use *Data → From text/CSV* |
| Zadanie 4 stops after the first chart | `plt.show()` waits for you | close the chart window |

## FAQ
**Why are names in Polish?** The course and report are in Polish; see the [glossary](07-glossary.md).

**Why is `df.duplicated()` not enough for the sales file?** Repeated purchases have different `id` and `data`;
the business key `KLUCZ_DUPLIKATU` ignores those two columns.

**Why do pandas and SQL give the same rounding?** Both go through `round_half_up` (pandas side) and SQLite's
`ROUND` (half up). Plain `round` would round half to even and the tables would differ in the last digit.

**Why is the model chosen by cross-validation, not by test accuracy?** 61 test rows make accuracy change by 1.6 points per patient.

**Can I use another data set?** Yes: provide a file with the 14 UCI columns, point `CLEVELAND_RAW` in `config.py` to it.

## How to extend the code
| Task | Where |
|---|---|
| New chart | add `wykres_8_…(df, out, show)` in `visualization.py` using the same pattern; call it in `generuj_wykresy` |
| New SQL query | append `("title", "SQL")` to `SQL_LIST` in `database.py`; update the count `13` in the test |
| New model | add an entry in `zbuduj_potoki` (`modeling.py`); the comparison table and ROC chart pick it up (add a colour in `wykres_krzywe_roc`) |
| New cleaning rule | write a function in `cleaning.py`, call it in `sales.oczysc_sprzedaz` in the right step |
| New stage | write `etap_xyz` in `pipeline.py`, add the name to `choices` and an `elif` in `main.py` |
| Change colours | `config.py`, lines 63–65 |

## Conventions
- Names in Polish without diacritics (`cisnienie`, `tetno`), functions as verbs (`oczysc_sprzedaz`).
- Type hints on every public function, docstring on every function.
- No work at import time except defining things.
- Functions return values; only `pipeline`, `main` and `zadania/*` write files or print.
