"""Funkcje pomocnicze: zaokrąglanie, zapis wyników JSON, styl i zapis wykresów, logowanie."""
from __future__ import annotations

import json
import logging
import os
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path
from typing import Any

import matplotlib

if not os.environ.get("MPLBACKEND") and not os.environ.get("DISPLAY") and os.name != "nt":
    matplotlib.use("Agg")          # tryb bez okna (serwer, CI); na Windowsie/macOS zostaje domyślny
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

from . import config as cfg


# ----------------------------------------------------------------------------- logowanie
def get_logger(nazwa: str = "analiza_danych") -> logging.Logger:
    """Zwraca logger zapisujący komunikaty na konsolę (konfigurowany tylko raz)."""
    logger = logging.getLogger(nazwa)
    if not logger.handlers:
        h = logging.StreamHandler()
        h.setFormatter(logging.Formatter("%(asctime)s | %(levelname)s | %(message)s", "%H:%M:%S"))
        logger.addHandler(h)
        logger.setLevel(logging.INFO)
    return logger


# ----------------------------------------------------------------------------- zaokrąglanie
def round_half_up(v: float, n: int = 1) -> float:
    """Zaokrągla połówki w górę na dokładnej wartości binarnej (tak jak ROUND w SQLite).

    Pandas i NumPy zaokrąglają połówki do liczby parzystej, a SQLite w górę; ta funkcja
    ujednolica oba sposoby, aby wyniki z Pandas i z zapytań SQL były identyczne.
    """
    return float(Decimal(float(v)).quantize(Decimal(1).scaleb(-n), rounding=ROUND_HALF_UP))


def pct1(s: pd.Series) -> float:
    """Odsetek [%] (średnia z kolumny 0/1 razy 100) z jednym miejscem po przecinku."""
    return round_half_up(100 * s.mean(), 1)


def r_up(obj, n: int = 1):
    """Zaokrągla Series/DataFrame metodą ``round_half_up`` (element po elemencie)."""
    if isinstance(obj, pd.DataFrame):
        return obj.apply(lambda col: col.map(lambda v: round_half_up(v, n)))
    return obj.map(lambda v: round_half_up(v, n))


def fmt_pl(x: float | None, n: int = 1) -> str:
    """Formatuje liczbę z przecinkiem dziesiętnym i twardą spacją jako separatorem tysięcy (brak wartości -> „n/d”)."""
    if x is None:
        return "n/d"
    return f"{x:,.{n}f}".replace(",", "\u00a0").replace(".", ",")


# ----------------------------------------------------------------------------- JSON
def _json_default(o: Any):
    return o.item() if hasattr(o, "item") else str(o)


def save_json(results: dict, path: Path | None = None) -> Path:
    """Zapisuje słownik wyników do pliku JSON (UTF-8)."""
    path = Path(path or cfg.RESULTS_JSON)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2, default=_json_default)
    return path


def load_json(path: Path | None = None) -> dict:
    """Wczytuje wyniki zapisane przez ``save_json``."""
    with open(path or cfg.RESULTS_JSON, encoding="utf-8") as f:
        return json.load(f)


# ----------------------------------------------------------------------------- wykresy
def setup_style() -> None:
    """Ustawia jednolity styl wykresów (Seaborn whitegrid + własne parametry Matplotlib)."""
    sns.set_theme(style="whitegrid")
    plt.rcParams.update({"figure.dpi": 110, "savefig.dpi": 170, "font.family": "DejaVu Sans",
                         "axes.edgecolor": "#8a8a8a", "grid.color": cfg.GRID, "axes.titleweight": "bold",
                         "axes.titlesize": 13, "axes.labelsize": 11, "text.color": cfg.TXT,
                         "axes.labelcolor": cfg.TXT, "xtick.color": cfg.TXT, "ytick.color": cfg.TXT})


def save_fig(fig, path: Path, show: bool = False) -> Path:
    """Zapisuje wykres do pliku PNG (opcjonalnie go wyświetla) i zamyka figurę."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(path, bbox_inches="tight", facecolor="white")
    if show:
        plt.show()
    plt.close(fig)
    return path
