"""Punkt wejścia projektu (wiersz poleceń).

Przykłady::

    python main.py wszystko                 # Zadania 2, 3, 5, Laboratorium 6 + Etapy 1–7
    python main.py wszystko --szybko        # bez najcięższego testu Big Data (mnożnik 10 000)
    python main.py przygotowanie            # Etapy 1–2
    python main.py eksploracja              # Etap 3 (wymaga wcześniejszego uruchomienia 'przygotowanie' – robi to sam)
    python main.py wykresy | sql | ml | bigdata
    python main.py zadanie2 | zadanie3 | zadanie5 | lab6
"""
from __future__ import annotations

import argparse
import sys

from analiza_danych import pipeline
from analiza_danych import config as cfg


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Analiza czynników związanych z występowaniem chorób serca (projekt zaliczeniowy).")
    p.add_argument("etap", nargs="?", default="wszystko", choices=["wszystko", "przygotowanie", "eksploracja", "wykresy", "sql", "ml", "bigdata", "zadanie2", "zadanie3", "zadanie5", "lab6"],
                   help="który etap uruchomić (domyślnie: wszystko)")
    p.add_argument("--szybko", action="store_true", help="Big Data: tylko mnożniki do 1000× (bez pliku 3 mln rekordów)")
    p.add_argument("--pokaz", action="store_true", help="wyświetlaj wykresy w oknie (domyślnie tylko zapis do PNG)")
    a = p.parse_args(argv)

    mnozniki = (1, 10, 100, 1000) if a.szybko else (1, 10, 100, 1000, 10000)
    cfg.ensure_dirs()
    if a.etap == "wszystko":
        pipeline.uruchom_wszystko(mnozniki, a.pokaz)
    elif a.etap == "zadanie2":
        pipeline.zadanie2()
    elif a.etap == "zadanie3":
        pipeline.zadanie3()
    elif a.etap == "zadanie5":
        pipeline.zadanie5()
    elif a.etap == "lab6":
        pipeline.laboratorium6()
    else:
        _, df, _ = pipeline.etap_przygotowanie()
        if a.etap == "eksploracja":
            pipeline.etap_eksploracja(df)
        elif a.etap == "wykresy":
            _, corr = pipeline.etap_eksploracja(df)
            pipeline.etap_wizualizacja(df, corr, a.pokaz)
        elif a.etap == "sql":
            pipeline.etap_sql(df)
        elif a.etap == "ml":
            pipeline.etap_ml(df, a.pokaz)
        elif a.etap == "bigdata":
            pipeline.etap_bigdata(df, mnozniki)
    return 0


if __name__ == "__main__":
    sys.exit(main())
