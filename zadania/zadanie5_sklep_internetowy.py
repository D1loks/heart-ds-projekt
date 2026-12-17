"""Zadanie 5 – projekt relacyjnej bazy danych sklep_internetowy i zapytania SQL (SQLite).

Uruchomienie z katalogu projektu:  python -m zadania.zadanie5_sklep_internetowy
Wynik (outputs/sklep_internetowy/): sklep_internetowy.sql, sklep_internetowy.db, erd_sklep_internetowy.png, wyniki/zapytanie_NN.csv
"""
import pandas as pd

from analiza_danych import sklep

pd.set_option("display.width", 170)
pd.set_option("display.max_columns", 20)
pd.set_option("display.max_colwidth", 40)

# CZĘŚĆ I – struktura i dane
con = sklep.utworz_baze()
print("TABELE I LICZBA WIERSZY:", sklep.liczba_wierszy(con))
print("Naruszenia kluczy obcych:", con.execute("PRAGMA foreign_key_check").fetchall())
print("\n--- SKRYPT TWORZĄCY TABELE ---")
print(sklep.skrypt_struktura())

# CZĘŚĆ II i III – zapytania
for w in sklep.wykonaj_zapytania(con, sklep.KATALOG / "wyniki"):
    print(f"\n=== Zapytanie {w['nr']} (część {w['czesc']}): {w['polecenie']} – {w['zadanie']}")
    print(w["sql"])
    print(pd.DataFrame(w["wiersze"], columns=w["kolumny"]).to_string(index=False))
con.close()

# pliki wynikowe: sklep_internetowy.sql i diagram ERD
(sklep.KATALOG / "sklep_internetowy.sql").write_text(sklep.skrypt_sql(), encoding="utf-8")
print("\nZapisano:", sklep.KATALOG / "sklep_internetowy.sql")
print("Diagram ERD:", sklep.rysuj_erd())
