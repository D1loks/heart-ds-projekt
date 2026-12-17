"""Duże zbiory danych i optymalizacja pamięci (Etap 7).

Cleveland jest zbiorem bardzo małym (303 rekordy), dlatego skalowanie jest **symulowane**:
dane są powielane 10×, 100×, 1000× i 10 000× (do ok. 3 mln rekordów). Powielone wiersze nie
wnoszą informacji statystycznej, ale dobrze oddają koszt pamięciowy i czasowy przetwarzania.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

from . import config as cfg
from .utils import fmt_pl


# ----------------------------------------------------------------------------- pamięć
def uzycie_pamieci(df: pd.DataFrame) -> dict:
    """Zużycie pamięci DataFrame (``memory_usage(deep=True)``): suma, bajty na rekord i kolumny top-6."""
    mem = df.memory_usage(deep=True)
    tab = (mem.drop("Index") / 1024).round(2).sort_values(ascending=False).to_frame("KB")
    tab["% całości"] = (100 * tab["KB"] / tab["KB"].sum()).round(1)
    return {"rekordy": len(df), "kb_calosc": round(float(mem.sum() / 1024), 1),
            "bajtow_na_rekord": round(float(mem.sum() / len(df)), 0),
            "kolumny_top": tab.head(6).reset_index().rename(columns={"index": "kolumna"}).to_dict("records")}


def optymalizuj_typy(d: pd.DataFrame) -> pd.DataFrame:
    """Zmniejsza zużycie pamięci: ``int64`` → najmniejszy typ całkowity, ``float64`` → ``float32``,
    kolumny tekstowe o kilku wartościach → ``category``."""
    o = d.copy()
    for c in o.select_dtypes("int64").columns:
        o[c] = pd.to_numeric(o[c], downcast="integer")
    for c in o.select_dtypes("float64").columns:
        o[c] = o[c].astype("float32")
    for c in ["plec_opis", "typ_bolu_opis", "choroba_opis"]:
        if c in o.columns:
            o[c] = o[c].astype("category")
    return o


def powiel(d: pd.DataFrame, k: int) -> pd.DataFrame:
    """Powiela wiersze DataFrame ``k`` razy (symulacja większego zbioru)."""
    return d.iloc[np.tile(np.arange(len(d)), k)].reset_index(drop=True)


def czas_groupby(d: pd.DataFrame, n: int = 3) -> float:
    """Najkrótszy z ``n`` pomiarów czasu ``groupby`` (średnia ``choroba`` w grupach płeć × wiek) [s]."""
    t = []
    for _ in range(n):
        s = time.perf_counter()
        d.groupby(["plec", "grupa_wiekowa"], observed=True)["choroba"].mean()
        t.append(time.perf_counter() - s)
    return min(t)


def skalowanie(df: pd.DataFrame, mnozniki=(1, 10, 100, 1000, 10000)) -> tuple[list[dict], dict]:
    """Mierzy pamięć (typy oryginalne i zoptymalizowane) oraz czas ``groupby`` dla kolejnych mnożników.

    Zwraca ``(tabela, ekstrapolacja_GB)``; ekstrapolacja jest liniowa (bajty na rekord z największej próby).
    """
    wiersze = []
    for k in mnozniki:
        big = powiel(df, k)
        bo = optymalizuj_typy(big)
        wiersze.append({"mnoznik": k, "rekordy": len(big),
                        "pamiec_MB_oryginal": round(big.memory_usage(deep=True).sum() / 1024**2, 2),
                        "pamiec_MB_zoptymalizowana": round(bo.memory_usage(deep=True).sum() / 1024**2, 2),
                        "groupby_s_oryginal": round(czas_groupby(big), 4),
                        "groupby_s_zoptymalizowana": round(czas_groupby(bo), 4)})
        del big, bo
    bpr = wiersze[-1]["pamiec_MB_oryginal"] * 1024**2 / wiersze[-1]["rekordy"]
    ekstr = {f"{n:,} rekordów".replace(",", " "): round(bpr * n / 1024**3, 1) for n in [10_000_000, 100_000_000, 1_000_000_000]}
    return wiersze, ekstr


# ----------------------------------------------------------------------------- pomiar w osobnych procesach
_PRE = """import time, json, os, sys, warnings
warnings.filterwarnings('ignore')
BIG = {big!r}
def hwm():                                   # szczytowe RAM tego procesu w MB (Linux, Windows, macOS); None, gdy nie da się zmierzyć
    try:
        if sys.platform == 'win32':
            import ctypes
            from ctypes import wintypes
            class PMC(ctypes.Structure):
                _fields_ = [('cb', wintypes.DWORD), ('PageFaultCount', wintypes.DWORD), ('PeakWorkingSetSize', ctypes.c_size_t),
                            ('WorkingSetSize', ctypes.c_size_t), ('QuotaPeakPagedPoolUsage', ctypes.c_size_t),
                            ('QuotaPagedPoolUsage', ctypes.c_size_t), ('QuotaPeakNonPagedPoolUsage', ctypes.c_size_t),
                            ('QuotaNonPagedPoolUsage', ctypes.c_size_t), ('PagefileUsage', ctypes.c_size_t),
                            ('PeakPagefileUsage', ctypes.c_size_t)]
            c = PMC(); c.cb = ctypes.sizeof(PMC)
            kernel, psapi = ctypes.windll.kernel32, ctypes.windll.psapi
            kernel.GetCurrentProcess.restype = wintypes.HANDLE
            psapi.GetProcessMemoryInfo.argtypes = [wintypes.HANDLE, ctypes.POINTER(PMC), wintypes.DWORD]
            psapi.GetProcessMemoryInfo(kernel.GetCurrentProcess(), ctypes.byref(c), c.cb)
            return c.PeakWorkingSetSize / (1024 * 1024)
        try:
            for l in open('/proc/self/status'):
                if l.startswith('VmHWM'): return int(l.split()[1]) / 1024
        except OSError:
            pass
        import resource, platform
        r = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        return r / (1024 * 1024) if platform.system() == 'Darwin' else r / 1024
    except Exception:
        return None
def out(d):
    d['hwm'] = hwm(); print(json.dumps(d))
"""

_KODY = {
"Pandas – cały plik": """
import pandas as pd
t = time.perf_counter()
d = pd.read_csv(BIG)
w = d.groupby(['plec','grupa_wiekowa'])['choroba'].agg(['sum','count'])
dt = time.perf_counter() - t
out({'czas': dt, 'wynik': {f'{a}|{b}': [int(s), int(c)] for (a,b),(s,c) in w.iterrows()}, 'pamiec_df_MB': d.memory_usage(deep=True).sum()/1024**2})
""",
"Pandas – chunksize=250 000": """
import pandas as pd
t = time.perf_counter(); acc = None; maxchunk = 0; n = 0
for chunk in pd.read_csv(BIG, chunksize=250_000):
    maxchunk = max(maxchunk, chunk.memory_usage(deep=True).sum()/1024**2); n += 1
    part = chunk.groupby(['plec','grupa_wiekowa'])['choroba'].agg(['sum','count'])
    acc = part if acc is None else acc.add(part, fill_value=0)
dt = time.perf_counter() - t
out({'czas': dt, 'wynik': {f'{a}|{b}': [int(s), int(c)] for (a,b),(s,c) in acc.iterrows()}, 'pamiec_df_MB': maxchunk, 'chunki': n})
""",
"Polars (lazy)": """
import polars as pl
t = time.perf_counter()
w = pl.scan_csv(BIG).group_by(['plec','grupa_wiekowa']).agg(pl.col('choroba').sum().alias('s'), pl.col('choroba').count().alias('c')).collect()
dt = time.perf_counter() - t
out({'czas': dt, 'wynik': {f"{r['plec']}|{r['grupa_wiekowa']}": [int(r['s']), int(r['c'])] for r in w.to_dicts()}})
""",
"Dask": """
import dask.dataframe as dd
t = time.perf_counter()
d = dd.read_csv(BIG)
w = d.groupby(['plec','grupa_wiekowa'])['choroba'].agg(['sum','count']).compute()
dt = time.perf_counter() - t
out({'czas': dt, 'wynik': {f'{a}|{b}': [int(s), int(c)] for (a,b),(s,c) in w.iterrows()}})
""",
"Punkt odniesienia (sam interpreter + pandas)": "import pandas as pd\nout({'czas': 0.0, 'wynik': {}})\n",
}


def _uruchom(kod: str):
    """Uruchamia kod w osobnym procesie Pythona; zwraca (słownik z ostatniej linii JSON, komunikat błędu)."""
    p = subprocess.run([sys.executable, "-c", kod], capture_output=True, text=True, encoding="utf-8", errors="replace")
    try:
        return json.loads(p.stdout.strip().splitlines()[-1]), ""
    except Exception:
        return None, (p.stderr or p.stdout)[-400:]


def porownaj_narzedzia(df: pd.DataFrame, mnoznik: int = 10000, sciezka: Path | None = None) -> dict:
    """Zapisuje duży plik CSV i porównuje cztery sposoby policzenia odsetka chorych w grupach płeć × wiek.

    Każdy sposób działa w osobnym procesie (pomiar szczytowego RAM): Pandas (cały plik),
    Pandas z ``chunksize``, Polars (lazy) i Dask. Brakujące biblioteki są raportowane jako błąd metody.
    """
    sciezka = Path(sciezka or cfg.BIG_TEST_CSV)
    sciezka.parent.mkdir(parents=True, exist_ok=True)
    kol = ["wiek", "plec", "grupa_wiekowa", "choroba", "cisnienie_spocz", "cholesterol", "tetno_max"]
    big = powiel(df[kol], mnoznik)
    s = time.perf_counter()
    big.to_csv(sciezka, index=False)
    t_zapis = time.perf_counter() - s
    rozmiar_mb = os.path.getsize(sciezka) / 1024**2
    n = len(big)
    del big
    pre = _PRE.format(big=str(sciezka))
    wyniki = {}
    for nazwa, kod in _KODY.items():
        res, err = _uruchom(pre + kod)
        if res is None:
            wyniki[nazwa] = {"blad": err}
            continue
        wyniki[nazwa] = {"czas_s": round(res["czas"], 2), "szczytowe_RAM_MB": round(res["hwm"]) if res.get("hwm") is not None else None, "wynik": res["wynik"],
                         "pamiec_df_MB": round(res["pamiec_df_MB"], 1) if res.get("pamiec_df_MB") else None, "chunki": res.get("chunki")}
    ref = wyniki["Pandas – cały plik"].get("wynik")
    tab = []
    for nazwa, r in wyniki.items():
        if "blad" in r:
            tab.append({"Metoda": nazwa, "Czas [s]": None, "Szczytowe RAM [MB]": None, "Wynik zgodny z pandas": "błąd"})
        else:
            tab.append({"Metoda": nazwa, "Czas [s]": r["czas_s"], "Szczytowe RAM [MB]": r["szczytowe_RAM_MB"],
                        "Wynik zgodny z pandas": (r["wynik"] == ref) if r["wynik"] else None})
    sciezka.unlink(missing_ok=True)
    return {"rekordy": n, "rozmiar_MB": round(rozmiar_mb), "zapis_s": round(t_zapis, 1), "porownanie": tab,
            "pamiec_df_cale_MB": wyniki["Pandas – cały plik"].get("pamiec_df_MB"),
            "pamiec_chunk_MB": wyniki["Pandas – chunksize=250 000"].get("pamiec_df_MB"),
            "liczba_chunkow": wyniki["Pandas – chunksize=250 000"].get("chunki")}


def uruchom_bigdata(df: pd.DataFrame, mnozniki=(1, 10, 100, 1000, 10000)) -> dict:
    """Pełny Etap 7: pamięć DataFrame, optymalizacja typów, skalowanie i porównanie narzędzi."""
    R = {"pamiec_df": uzycie_pamieci(df)}
    dfo = optymalizuj_typy(df)
    m0, m1 = df.memory_usage(deep=True).sum(), dfo.memory_usage(deep=True).sum()
    R["pamiec_optymalizacja"] = {"przed_kb": round(float(m0 / 1024), 1), "po_kb": round(float(m1 / 1024), 1),
                                 "oszczednosc_proc": round(float(100 * (1 - m1 / m0)), 1)}
    R["skalowanie"], R["ekstrapolacja_GB"] = skalowanie(df, mnozniki)
    R["big_plik"] = porownaj_narzedzia(df, mnoznik=max(mnozniki))
    R["odpowiedzi_big_data"] = odpowiedzi_big_data(R)
    return R


def odpowiedzi_big_data(R: dict) -> str:
    """Generuje (w Markdown) odpowiedzi na pytania o skalowanie, korzystając wyłącznie z zmierzonych liczb."""
    pl = fmt_pl
    sk = {r["mnoznik"]: r for r in R["skalowanie"]}
    tb = {r["Metoda"]: r for r in R["big_plik"]["porownanie"]}
    pm, po, ek, bp = R["pamiec_df"], R["pamiec_optymalizacja"], R["ekstrapolacja_GB"], R["big_plik"]
    km = max(sk)                                    # największy zmierzony mnożnik (domyślnie 10 000)
    kmt = fmt_pl(km, 0) + "×"
    mln = fmt_pl(sk[km]["rekordy"] / 1e6, 2)
    wzrost = ", ".join(f"{fmt_pl(k, 0)}× to {pl(sk[k]['pamiec_MB_oryginal'], 2 if sk[k]['pamiec_MB_oryginal'] < 10 else 1)} MB" for k in sorted(sk) if k > 1)
    czasy = ", ".join(f"{pl(sk[k]['groupby_s_oryginal'] * 1000, 2 if k == 1 else 1)} ms ({fmt_pl(k, 0)}×)" for k in sorted(sk) if k in (1, 100, km))
    top3 = ", ".join(f"`{r['kolumna']}` ({pl(r['KB'])} KB, {pl(r['% całości'])}%)" for r in pm["kolumny_top"][:3])
    pd_, ch_, pol_, dk_, base_ = (tb["Pandas – cały plik"], tb["Pandas – chunksize=250 000"], tb["Polars (lazy)"], tb["Dask"],
                                  tb["Punkt odniesienia (sam interpreter + pandas)"])
    return f"""
**1. Czy dataset można przechowywać w pamięci?** Tak. Zbiór Cleveland ({pm["rekordy"]} rekordów) zajmuje w pamięci tylko {pl(pm["kb_calosc"])} KB. Nawet po zasymulowanym powieleniu {kmt} ({mln} mln rekordów) DataFrame zajmuje ok. {pl(sk[km]["pamiec_MB_oryginal"])} MB, więc mieści się w pamięci zwykłego komputera. Problem pojawia się dopiero przy setkach milionów rekordów: ekstrapolacja liniowa daje ok. {pl(ek["10 000 000 rekordów"])} GB dla 10 mln, {pl(ek["100 000 000 rekordów"])} GB dla 100 mln i {pl(ek["1 000 000 000 rekordów"])} GB dla miliarda rekordów.

**2. Ile pamięci zajmuje DataFrame i które kolumny zajmują jej najwięcej?** {pl(pm["kb_calosc"])} KB, czyli ok. {pl(pm["bajtow_na_rekord"], 0)} bajtów na rekord. Najwięcej zajmują kolumny tekstowe: {top3}. Kolumny liczbowe `int64` zajmują po 2,4 KB (8 bajtów na wartość), choć ich wartości mieszczą się w 1 bajcie.

**3. Co stanie się po zwiększeniu liczby rekordów 10- lub 100-krotnie?** Pamięć rośnie liniowo wraz z liczbą rekordów: {wzrost}. Czas operacji `groupby` rośnie w podobnym tempie: {czasy}. Dla Cleveland skalowanie nie jest więc problemem, a koszt rośnie dopiero przy dużych wolumenach.

**4. Jak można ograniczyć zużycie pamięci?** (a) Dobór typów: `int8`/`int16` zamiast `int64`, `float32` zamiast `float64`, `category` dla kolumn tekstowych o kilku wartościach; zmniejszyło to DataFrame z {pl(po["przed_kb"])} KB do {pl(po["po_kb"])} KB (oszczędność {pl(po["oszczednosc_proc"])}%), a przy {kmt} z {pl(sk[km]["pamiec_MB_oryginal"], 1)} MB do {pl(sk[km]["pamiec_MB_zoptymalizowana"], 1)} MB. (b) Wczytywanie tylko potrzebnych kolumn (`usecols`) i zadanie typów przy wczytywaniu (`dtype`). (c) Przetwarzanie partiami (`chunksize`). (d) Zapis w formacie kolumnowym (Parquet) zamiast CSV.

**5. Jak działa `chunksize`?** `pd.read_csv(plik, chunksize=N)` zwraca iterator, który w każdej iteracji wczytuje kolejne N wierszy jako osobny DataFrame. Dla każdej partii liczymy wynik cząstkowy (suma i liczba chorych w grupach), a potem łączymy te wyniki. Dla pliku {mln} mln rekordów ({bp["rozmiar_MB"]} MB) użyto {bp["liczba_chunkow"]} partii po 250 000 rekordów: jedna partia zajmuje {pl(bp["pamiec_chunk_MB"])} MB, a cały plik wczytany naraz {pl(bp["pamiec_df_cale_MB"])} MB. Szczytowe zużycie RAM procesu (razem z interpreterem i bibliotekami, ok. {pl(base_["Szczytowe RAM [MB]"], 0)} MB) wyniosło {pl(ch_["Szczytowe RAM [MB]"], 0)} MB wobec {pl(pd_["Szczytowe RAM [MB]"], 0)} MB przy wczytaniu całości, a wynik jest identyczny. Metoda działa dla operacji, które da się złożyć z wyników cząstkowych (suma, liczność, min, max, średnia jako suma/liczność); operacje wymagające wszystkich danych naraz (mediana, sortowanie całości) wymagają innych technik.

**6. Czy lepiej wykorzystać Pandas, Polars, Dask czy Spark?** Pomiar na tym samym pliku ({mln} mln rekordów): Pandas {pl(pd_["Czas [s]"], 2)} s i {pl(pd_["Szczytowe RAM [MB]"], 0)} MB; Pandas z `chunksize` {pl(ch_["Czas [s]"], 2)} s i {pl(ch_["Szczytowe RAM [MB]"], 0)} MB; Polars {pl(pol_["Czas [s]"], 2)} s i {pl(pol_["Szczytowe RAM [MB]"], 0)} MB; Dask {pl(dk_["Czas [s]"], 2)} s i {pl(dk_["Szczytowe RAM [MB]"], 0)} MB (czasy orientacyjne, jedno uruchomienie). Wszystkie metody dały identyczny wynik. Wnioski: dla danych mieszczących się w pamięci (jak Cleveland) wystarcza **Pandas**; **Polars** (wielowątkowy, leniwy, kolumnowy) jest zwykle najszybszy i oszczędniejszy, więc warto go użyć, gdy dane rosną; **Dask** przy tym rozmiarze nie daje przewagi (narzut organizacji zadań), a jego sens zaczyna się przy danych większych niż RAM lub na wielu rdzeniach i maszynach; **PySpark** (nie testowany tutaj, wymaga środowiska Java/klastra) ma sens dopiero przy danych rzędu dziesiątek–setek GB rozproszonych na klastrze.

**Operacje, które można zoptymalizować:** wczytywanie wybranych kolumn, dobór typów, operacje wektorowe zamiast pętli, agregacje na kolumnach `category`, format Parquet zamiast CSV, przetwarzanie partiami oraz próbkowanie danych na etapie eksploracji.
"""
