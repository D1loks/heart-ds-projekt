# `visualization.py` – charts (Stage 4)

**Purpose.** Seven Matplotlib/Seaborn charts of the Cleveland data, each saved as a PNG in
`outputs/wykresy_heart/`. Each `wykres_N_*` function takes the DataFrame and an output folder, saves
the file and returns its path (some also return numbers for the report). Colours have fixed meaning:
blue = no disease, orange = disease, violet = women, green = men.
File length: 188 lines. Depends on `matplotlib`, `seaborn`, `numpy`, `pandas`, `config`, `utils`.

## Line-by-line walkthrough

| Lines | Code | What it does |
|---|---|---|
| 1–6 | docstring | Overview and colour meaning. |
| 9–19 | imports | `Path`, `pyplot`, `numpy`, `pandas`, `seaborn`, `LinearSegmentedColormap` (custom colour scales), `Line2D` (hand-made legend entries), `config`, `save_fig`, `setup_style`. |
| 21 | `E = cfg.ETYKIETY_WIEKU` | Shortcut for the four age-group labels (fixes the order on the x axis). |
| 24–25 | `_pl(v, n)` | Formats a number with a decimal comma for labels (`45,9`). |
| 28–49 | **Chart 1 – grouped bars** `wykres_1_slupkowy_plec_wiek` | 30–31: for each age group × sex, count `n` and percentage sick. 32–34: figure, x positions `np.arange(4)`, bar width 0.36. 35–40: loop over two sexes; `xs` shifts bars left/right of the group centre; `ax.bar` draws them; the inner loop writes `"xx,x %\n(n=…)"` above each bar. 41–48: ticks, y limit 0–100, titles, legend without a frame, vertical grid hidden. 49: `save_fig`. |
| 52–65 | **Chart 2 – stacked histogram** `wykres_2_histogram_wiek` | `sns.histplot` with `hue="choroba_opis"`, `multiple="stack"`, 5-year bins in the range 25–80; fixed hue order and colours; the legend title is changed through `ax.get_legend()`. |
| 68–92 | **Chart 3 – line chart** `wykres_3_liniowy_tetno_wiek` | 73: `pd.cut` into 5-year bins (25–29, … ); 74–75: groupby bin × status → `n`, mean heart rate; 76: **bins with fewer than 5 patients are dropped**; 77: bin centre = left edge + 2.5; 79–82: one line per status with markers and a label at the first point; 86–87: axis limits; 90: annotation about omitted bins; 91: points returned for the report. |
| 95–120 | **Chart 4 – scatter + trend** `wykres_4_punktowy_wiek_tetno` | Colour = status, marker shape = sex (circle/triangle). 103–111: for each status draws two scatter groups, fits `np.polyfit(age, heart rate, 1)` on all patients of that status and draws the line between min and max age; the slope and intercept are stored in `trend`. 112–116: manual legend with `Line2D`, placed below the plot. |
| 123–139 | **Chart 5 – box plots** `wykres_5_boxplot_chol_cisnienie` | Two panels (cholesterol, blood pressure) by status and sex; `gap=.1` separates boxes; each panel's own legend is removed (135) and one shared figure legend is placed at the bottom. |
| 142–144 | `ETYKIETY_KORELACJI` | Maps column names to readable labels for the heatmap. |
| 147–160 | **Chart 6 – correlation heatmap** `wykres_6_heatmapa_korelacji` | 150: `np.triu(..., k=1)` masks the upper triangle (the matrix is symmetric); 151: blue–grey–orange diverging colormap; 153–154: `sns.heatmap` with annotations to 2 decimals and fixed range −1…1; 159: tick labels rotated 40°. |
| 163–176 | **Chart 7 – bars by pain type** `wykres_7_slupkowy_typ_bolu` | Percentage sick in each of the four pain types in a fixed order (`.loc[kolej]`), value and n above each bar. |
| 179–188 | `generuj_wykresy` | Calls `setup_style()`, resolves the output folder, builds all seven charts, collects the extra data of charts 3 and 4 and the list of file names (the `p.name` of each Path). |
