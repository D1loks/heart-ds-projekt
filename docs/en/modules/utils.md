# `utils.py` – helper functions

**Purpose.** Small reusable helpers: logging, rounding, number formatting, JSON persistence and
chart styling/saving. File length: 102 lines. Depends on `config`, `pandas`, `matplotlib`, `seaborn`.

## Line-by-line walkthrough

| Lines | Code | What it does |
|---|---|---|
| 1 | docstring | One-line module description. |
| 4–9 | imports | `json`, `logging`, `os`, `Decimal`/`ROUND_HALF_UP`, `Path`, `Any`. |
| 11 | `import matplotlib` | Imported first so the backend can be chosen **before** `pyplot`. |
| 13–14 | `if not os.environ.get("MPLBACKEND") and not os.environ.get("DISPLAY") and os.name != "nt": matplotlib.use("Agg")` | Picks the windowless **Agg** backend only when the user has not set a backend, no display is available and the OS is not Windows. On a server charts go straight to files; on Windows/macOS the default backend stays, so `--pokaz` can open windows. |
| 15–17 | `pyplot`, `pandas`, `seaborn` | Imported after the backend decision (order matters). |
| 19 | `from . import config as cfg` | Relative import of the project configuration. |
| 23–31 | `get_logger(nazwa)` | Returns a logger that prints `HH:MM:SS \| LEVEL \| message` to the console. `if not logger.handlers` configures it only once, otherwise every call would add another handler and duplicate each message. |
| 35–41 | `round_half_up(v, n)` | Rounds half **up** on the exact binary value: `Decimal(float(v)).quantize(Decimal(1).scaleb(-n), ROUND_HALF_UP)`. `scaleb(-n)` makes the step `0.1`, `0.01` … Needed because pandas/NumPy round half to even while SQLite `ROUND` rounds half up – this function makes tables from both sources identical. |
| 44–46 | `pct1(s)` | Percentage of ones in a 0/1 Series with one decimal. Used as an aggregation function in `groupby(...).agg(...)`. |
| 49–53 | `r_up(obj, n)` | Applies `round_half_up` element by element: to every column of a DataFrame (51–52) or to a Series (53). |
| 56–60 | `fmt_pl(x, n)` | Polish number format. `None` → `"n/d"` (not available; used when RAM could not be measured). Otherwise `f"{x:,.{n}f}"` gives `1,234.5`; then `,` → non-breaking space and `.` → `,`. |
| 64–65 | `_json_default(o)` | Fallback for `json.dump` for types JSON does not know: NumPy scalars have `.item()` (→ Python number), everything else becomes a string. |
| 68–74 | `save_json(results, path)` | Resolves the path (default `RESULTS_JSON`), creates the folder, writes UTF-8 JSON with `ensure_ascii=False` (keeps Polish letters) and `indent=2`. |
| 77–80 | `load_json(path)` | Reads the file written by `save_json`. |
| 84–90 | `setup_style()` | Seaborn `whitegrid` theme plus `rcParams`: DPI (110 on screen, 170 when saving), font, axis/grid/text colours, bold titles. Gives every chart the same look. |
| 93–102 | `save_fig(fig, path, show)` | Creates the folder; `tight_layout()` avoids clipped labels; `savefig(..., bbox_inches="tight", facecolor="white")`; optional `plt.show()`; `plt.close(fig)` frees memory (otherwise ~30 open figures would accumulate). Returns the path. |
