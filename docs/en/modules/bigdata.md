# `bigdata.py` – large data sets and memory optimisation (Stage 7)

**Purpose.** Cleveland has only 303 rows, so scaling is **simulated** by repeating the rows
10×, 100×, 1 000× and 10 000× (≈ 3 million rows, ≈ 75 MB CSV). The repeated rows add no statistical
information but show the real memory and time cost. The module measures DataFrame memory, shrinks it
by choosing smaller dtypes and compares four ways of computing the same aggregation, **each in a
separate process** so that peak RAM can be measured. File length: 246 lines. Depends on `numpy`, `pandas`,
`subprocess`, `config`, `utils.fmt_pl`; optional `polars`, `dask`.

## Line-by-line walkthrough

| Lines | Code | What it does |
|---|---|---|
| 1–6 | docstring | Explains the simulation. |
| 9–20 | imports | `json`, `os`, `subprocess`, `sys`, `time`, `Path`, `numpy`, `pandas`, `config`, `fmt_pl`. |
| 24–31 | `uzycie_pamieci(df)` | `memory_usage(deep=True)` counts the real size of text columns as well; drops the index entry; per-column table in KB with share of the total; returns total KB, bytes per row and the six biggest columns. |
| 34–45 | `optymalizuj_typy(d)` | Copy of the frame; every `int64` is downcast to the smallest integer type that fits (`pd.to_numeric(downcast="integer")`); `float64` → `float32`; the three text-label columns become `category` (stored once + small integer codes). Result: 54.2 KB → 7.9 KB (−85.4 %). |
| 48–50 | `powiel(d, k)` | `np.tile(np.arange(n), k)` makes the index sequence 0…n−1 repeated k times; `iloc` selects those rows; `reset_index(drop=True)`. |
| 53–60 | `czas_groupby(d, n=3)` | Runs the same `groupby(["plec","grupa_wiekowa"])["choroba"].mean()` three times with `time.perf_counter()` and returns the **minimum** (least disturbed by other processes). |
| 63–80 | `skalowanie(df, mnozniki)` | For each multiplier: replicate, optimise, record memory (MB) and `groupby` time for both versions; free memory with `del`. 78: bytes per row from the largest sample; 79: linear extrapolation to 10 M, 100 M and 1 B rows in GB. |
| 84–116 | `_PRE` | **Text of Python code** that is prepended to every measurement script. It sets the big file path (`BIG`), defines `hwm()` – the peak memory of the current process in MB: on Windows via `ctypes` → `GetProcessMemoryInfo().PeakWorkingSetSize` (88–103), on Linux from `/proc/self/status` field `VmHWM` (104–108), on macOS via `resource.getrusage` (109–111); on any failure `None`. `out(d)` adds `hwm` and prints one line of JSON. |
| 118–153 | `_KODY` | Dict *method name → code of the measurement script*: (1) pandas reads the whole CSV; (2) pandas with `chunksize=250 000` – reads piece by piece and adds partial `groupby` results (`acc.add(part, fill_value=0)`), keeping only the largest chunk size; (3) Polars lazy (`scan_csv` … `collect`); (4) Dask; (5) a baseline – an interpreter with pandas imported but doing nothing, to subtract start-up memory. |
| 156–162 | `_uruchom(kod)` | `subprocess.run([sys.executable, "-c", code])` starts a **new Python process** and captures its output as UTF-8 (`errors="replace"` for Windows). The last stdout line is parsed as JSON; on failure the last 400 characters of the error text are returned. |
| 165–202 | `porownaj_narzedzia` | 171–180: writes the big CSV (7 columns × 3.03 M rows), measures write time and size, frees the DataFrame. 181–189: runs each script and keeps time, peak RAM (`None` if unmeasurable), the result and the DataFrame/chunk memory; a missing library is reported as an error of that method only. 190–197: builds the comparison table; the column "result agrees with pandas" compares each method's output with the reference. 198: deletes the temporary CSV. Typical peak RAM: pandas ≈ 570 MB, chunksize ≈ 190–198 MB. |
| 205–215 | `uruchom_bigdata` | Whole stage: memory → optimisation → scaling → tool comparison → generated answers. |
| 218–246 | `odpowiedzi_big_data(R)` | Builds a Markdown answer to the assignment questions from **measured numbers only** (so the text can never contradict the data). 221–231: pulls numbers out of the result dict and formats them with `fmt_pl`; 232–246: one f-string. |
