"""Czyszczenie danych na przykładzie pliku ze sprzedażą sklepu (Zadanie 2).

Plik ``sprzedaz_sklepu.csv`` celowo zawiera problemy: braki, duplikaty, niejednolity zapis
tekstu, wartości błędne (ilość −2, ocena 6) i wartości odstające (rower za 4500 zł). Moduł
wykonuje wszystkie kroki z polecenia, zbiera raport przed/po i generuje odpowiedzi na
Polecenia 1–7 oraz wnioski. Funkcje ogólne pochodzą z ``cleaning.py``.
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

from . import cleaning
from . import config as cfg
from .utils import round_half_up

KLUCZ_DUPLIKATU = ["kategoria", "produkt", "cena", "ilosc", "miasto", "ocena"]


def wczytaj_sprzedaz_sklepu(sciezka: Path | str | None = None) -> pd.DataFrame:
    """Wczytuje surowy plik ``sprzedaz_sklepu.csv`` (UTF-8, ewentualnie z BOM)."""
    return pd.read_csv(sciezka or cfg.SPRZEDAZ_SKLEPU_CSV, encoding="utf-8-sig")


def charakterystyka(df: pd.DataFrame) -> dict:
    """Charakterystyka danych (Polecenie 1): wymiary, kolumny, typy, braki i duplikaty."""
    return {"rekordy": int(df.shape[0]), "kolumny_liczba": int(df.shape[1]), "kolumny": list(df.columns),
            "typy": df.dtypes.astype(str).to_dict(), "braki": df.isnull().sum().astype(int).to_dict(),
            "braki_proc": (df.isnull().mean() * 100).round(1).to_dict(),
            "duplikaty_pelne": int(df.duplicated().sum())}


def oczysc_sprzedaz(df: pd.DataFrame, strategia_ceny: str = "grupowa") -> tuple[pd.DataFrame, dict]:
    """Czyści dane sprzedaży i zwraca ``(oczyszczony_df, raport)``.

    Kolejność kroków ma znaczenie:

    1. konwersja typów (``data`` → datetime, ``cena``/``ilosc``/``ocena`` → liczby),
    2. ujednolicenie tekstu (``kategoria``, ``miasto``) – przed wykrywaniem duplikatów,
    3. duplikaty: pełne oraz "biznesowe" (te same kategoria, produkt, cena, ilość, miasto i ocena
       w innym dniu; ``id`` i ``data`` ignorujemy) – usuwamy, zostawiając pierwszy wpis,
    4. błędne wartości (ilość ≤ 0, ocena poza 1–5) zamieniamy na ``NaN`` (nie zgadujemy poprawnej),
    5. uzupełnienie braków: cena – mediana w kategorii (``strategia_ceny="grupowa"``) lub globalna,
       ilość i ocena – mediana globalna (ocena zaokrąglona do skali całkowitej),
    6. kolumna ``wartosc_sprzedazy`` = cena × ilość.
    """
    r: dict = {"przed": charakterystyka(df)}
    r["braki_przed"] = cleaning.raport_brakow(df).reset_index().rename(columns={"index": "kolumna"}).to_dict("records")
    d = df.copy()

    # 1. typy
    d["data"] = pd.to_datetime(d["data"])
    for c in ["cena", "ilosc", "ocena"]:
        d[c] = pd.to_numeric(d[c], errors="coerce")

    # 2. tekst
    kat_przed, miasta_przed = sorted(d["kategoria"].dropna().unique()), sorted(d["miasto"].dropna().unique())
    d["kategoria"] = cleaning.ujednolic_kategorie(d["kategoria"])
    d["miasto"] = cleaning.ujednolic_kategorie(d["miasto"])
    r["tekst"] = {"kategorie_przed": kat_przed, "kategorie_po": sorted(d["kategoria"].unique()),
                  "miasta_przed": miasta_przed, "miasta_po": sorted(d["miasto"].unique())}

    # 3. duplikaty
    r["duplikaty_pelne"] = int(d.duplicated().sum())
    maska = d.duplicated(subset=KLUCZ_DUPLIKATU, keep="first")
    r["duplikaty_biznesowe"] = d.loc[maska, ["id", "data", "produkt", "cena", "ilosc", "miasto"]].assign(data=lambda x: x["data"].dt.strftime("%Y-%m-%d")).to_dict("records")
    d, dup = cleaning.usun_duplikaty(d, subset=KLUCZ_DUPLIKATU)
    r["duplikaty"] = dup

    # 4. błędne wartości
    zla_ilosc = cleaning.maska_poza_zakresem(d["ilosc"], dolna=1)
    zla_ocena = cleaning.maska_poza_zakresem(d["ocena"], dolna=1, gorna=5)
    r["bledne"] = {"ilosc": d.loc[zla_ilosc, ["id", "produkt", "ilosc"]].to_dict("records"),
                   "ocena": d.loc[zla_ocena, ["id", "produkt", "ocena"]].to_dict("records")}
    d.loc[zla_ilosc, "ilosc"] = float("nan")
    d.loc[zla_ocena, "ocena"] = float("nan")

    # 5. braki
    r["braki_do_uzupelnienia"] = d[["cena", "ilosc", "ocena"]].isnull().sum().astype(int).to_dict()
    med_glob = float(d["cena"].median())
    grupy = d["kategoria"] if strategia_ceny == "grupowa" else None
    d["cena"] = cleaning.uzupelnij_mediana(d["cena"], grupy)
    d["ilosc"] = cleaning.uzupelnij_mediana(d["ilosc"])
    d["ocena"] = cleaning.uzupelnij_mediana(d["ocena"])
    d["ocena"] = d["ocena"].map(lambda v: round_half_up(v, 0))
    d["ilosc"] = d["ilosc"].astype(int)
    d["ocena"] = d["ocena"].astype(int)
    r["uzupelnienia"] = {"mediana_ceny_globalna": round(med_glob, 2), "strategia_ceny": strategia_ceny,
                         "mediana_ilosci": float(d["ilosc"].median()), "mediana_oceny": float(d["ocena"].median())}

    # 6. wartość sprzedaży
    d["wartosc_sprzedazy"] = (d["cena"] * d["ilosc"]).round(2)

    # odstające (ceny) – tylko raport, bez usuwania
    lo, hi = cleaning.granice_iqr(d["cena"])
    odst = d[(d["cena"] < lo) | (d["cena"] > hi)]
    r["odstajace_cena"] = {"dolna_granica": round(lo, 2), "gorna_granica": round(hi, 2),
                           "rekordy": odst[["id", "produkt", "cena"]].to_dict("records")}

    # analiza po czyszczeniu
    r["po"] = {"rekordy": int(len(d)), "braki": int(d.isnull().sum().sum()), "duplikaty": int(d.duplicated(subset=KLUCZ_DUPLIKATU).sum()),
               "srednia_cena": round(float(d["cena"].mean()), 2), "max_cena": float(d["cena"].max()), "min_cena": float(d["cena"].min()),
               "wartosc_sprzedazy": round(float(d["wartosc_sprzedazy"].sum()), 2),
               "kategorie": d["kategoria"].value_counts().to_dict(),
               "sprzedaz_wg_kategorii": d.groupby("kategoria")["wartosc_sprzedazy"].sum().round(2).to_dict(),
               "sprzedaz_wg_miasta": d.groupby("miasto")["wartosc_sprzedazy"].sum().round(2).to_dict(),
               "typy": d.dtypes.astype(str).to_dict()}
    # porównanie przed/po (na liczbowych kolumnach oryginału po konwersji typów)
    orig = df.copy()
    for c in ["cena", "ilosc", "ocena"]:
        orig[c] = pd.to_numeric(orig[c], errors="coerce")
    r["porownanie"] = {"rekordy": [len(orig), len(d)], "braki": [int(orig.isnull().sum().sum()), int(d.isnull().sum().sum())],
                       "srednia_cena": [round(float(orig["cena"].mean()), 2), round(float(d["cena"].mean()), 2)],
                       "srednia_ilosc": [round(float(orig["ilosc"].mean()), 2), round(float(d["ilosc"].mean()), 2)],
                       "srednia_ocena": [round(float(orig["ocena"].mean()), 2), round(float(d["ocena"].mean()), 2)],
                       "unikalne_miasta": [int(orig["miasto"].nunique()), int(d["miasto"].nunique())],
                       "unikalne_kategorie": [int(orig["kategoria"].nunique()), int(d["kategoria"].nunique())]}
    return d, r


def zapisz_wyniki(d: pd.DataFrame, raport: dict, katalog: Path | None = None) -> Path:
    """Zapisuje ``sprzedaz_sklepu_clean.csv`` (bez nadpisywania oryginału) i raport w Markdown."""
    katalog = Path(katalog or cfg.ZADANIE2_DIR)
    katalog.mkdir(parents=True, exist_ok=True)
    d.to_csv(katalog / "sprzedaz_sklepu_clean.csv", index=False, encoding="utf-8-sig")
    (katalog / "raport_czyszczenie.md").write_text(raport_markdown(raport), encoding="utf-8")
    return katalog / "sprzedaz_sklepu_clean.csv"


def raport_markdown(r: dict) -> str:
    """Buduje krótki raport z wykonania zadania (sekcje A–D z polecenia) w formacie Markdown."""
    p, po = r["przed"], r["po"]
    f = lambda x: str(x).replace(".", ",")
    bl = r["bledne"]
    odst = ", ".join(f"{o['produkt']} ({f(o['cena'])} zł)" for o in r["odstajace_cena"]["rekordy"])
    dup = ", ".join(f"id {x['id']} ({x['produkt']})" for x in r["duplikaty_biznesowe"])
    return f"""# Raport z czyszczenia danych (Zadanie 2)

## A. Charakterystyka danych
- rekordów przed czyszczeniem: **{p['rekordy']}**, kolumn: **{p['kolumny_liczba']}**
- kolumny: {', '.join(p['kolumny'])}
- typy danych (po wczytaniu): {', '.join(f'{k}: {v}' for k, v in p['typy'].items())}

## B. Problemy wykryte w danych
- **braki danych:** {', '.join(f"{b['kolumna']} – {b['braki']} ({f(b['procent'])}%)" for b in r['braki_przed'])}
- **duplikaty:** pełnych wierszy {r['duplikaty_pelne']}; powtórzone zakupy (ten sam produkt, cena, ilość, miasto i ocena w kolejnych dniach): {r['duplikaty']['duplikaty']} – {dup}
- **błędne wartości:** ilość ujemna {', '.join(f"{x['produkt']} ({int(x['ilosc'])})" for x in bl['ilosc']) or 'brak'}; ocena poza skalą 1–5: {', '.join(f"{x['produkt']} ({int(x['ocena'])})" for x in bl['ocena']) or 'brak'}
- **niejednolity zapis tekstu:** kategorie {r['tekst']['kategorie_przed']} oraz miasta {r['tekst']['miasta_przed']}
- **nieprawidłowe typy:** `data` wczytana jako tekst (str/object), `ilosc` i `ocena` jako liczby rzeczywiste (float)
- **potencjalne wartości odstające (IQR, cena):** {odst or 'brak'}

## C. Wykonane operacje
- braki: `cena` – mediana w kategorii ({r['uzupelnienia']['strategia_ceny']}), `ilosc` – mediana {f(r['uzupelnienia']['mediana_ilosci'])}, `ocena` – mediana {f(r['uzupelnienia']['mediana_oceny'])}
- duplikaty: `drop_duplicates(subset=[kategoria, produkt, cena, ilosc, miasto, ocena])`, zostawiony pierwszy wpis
- tekst: ujednolicenie wielkości liter i polskich znaków ({', '.join(r['tekst']['kategorie_po'])}; {', '.join(r['tekst']['miasta_po'])})
- błędne wartości: zamiana na NaN, a następnie uzupełnienie medianą (nie zgadujemy "poprawnej" wartości)
- wartości odstające: **pozostawione** (rower 4500 zł jest realną ceną, a nie błędem)

## D. Wynik
- rekordów po czyszczeniu: **{po['rekordy']}**
- braków po czyszczeniu: **{po['braki']}**
- duplikatów po czyszczeniu: **{po['duplikaty']}**
- średnia cena: **{f(po['srednia_cena'])} zł**
- całkowita wartość sprzedaży: **{f(po['wartosc_sprzedazy'])} zł**
"""
