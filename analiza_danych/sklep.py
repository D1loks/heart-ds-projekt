"""Baza danych ``sklep_internetowy`` i zapytania SQL (Zadanie 5 – „Projekt bazy danych”).

Moduł projektuje relacyjną bazę sklepu internetowego (klienci, produkty, zamówienia, szczegóły
zamówień i płatności), wypełnia ją przykładowymi danymi, wykonuje 13 zapytań (10 podstawowych
i 3 dodatkowe), rysuje diagram ERD i zapisuje skrypt ``sklep_internetowy.sql``.

Cała baza powstaje z jednego źródła: z tekstowych skryptów SQL generowanych przez
``skrypt_struktura`` i ``skrypt_dane``. Ten sam tekst trafia do pliku ``.sql`` i jest wykonywany
w SQLite, dzięki czemu plik oddany prowadzącemu zawsze odpowiada bazie, na której policzono wyniki.
"""
from __future__ import annotations

import sqlite3
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.patches import FancyBboxPatch

from . import config as cfg

KATALOG = cfg.OUT / "sklep_internetowy"

# ----------------------------------------------------------------------------- struktura (DDL)
TABELE = ["Klienci", "Produkty", "Zamowienia", "Szczegoly_Zamowienia", "Platnosci"]
STATUSY = ["Nowe", "Opłacone", "Wysłane", "Zrealizowane"]
METODY = ["BLIK", "Karta", "Przelew", "Pobranie"]

DDL = """DROP TABLE IF EXISTS Platnosci;
DROP TABLE IF EXISTS Szczegoly_Zamowienia;
DROP TABLE IF EXISTS Zamowienia;
DROP TABLE IF EXISTS Produkty;
DROP TABLE IF EXISTS Klienci;

CREATE TABLE Klienci (
    id_klienta  INTEGER      PRIMARY KEY,
    imie        VARCHAR(40)  NOT NULL,
    nazwisko    VARCHAR(60)  NOT NULL,
    miasto      VARCHAR(60)  NOT NULL,
    email       VARCHAR(100) NOT NULL UNIQUE
);

CREATE TABLE Produkty (
    id_produktu INTEGER       PRIMARY KEY,
    nazwa       VARCHAR(100)  NOT NULL,
    kategoria   VARCHAR(40)   NOT NULL,
    cena        DECIMAL(10,2) NOT NULL CHECK (cena >= 0)
);

CREATE TABLE Zamowienia (
    id_zamowienia   INTEGER     PRIMARY KEY,
    id_klienta      INTEGER     NOT NULL,
    data_zamowienia DATE        NOT NULL,
    status          VARCHAR(20) NOT NULL
        CHECK (status IN ('Nowe', 'Opłacone', 'Wysłane', 'Zrealizowane')),
    FOREIGN KEY (id_klienta) REFERENCES Klienci (id_klienta)
);

CREATE TABLE Szczegoly_Zamowienia (
    id_szczegolu    INTEGER       PRIMARY KEY,
    id_zamowienia   INTEGER       NOT NULL,
    id_produktu     INTEGER       NOT NULL,
    ilosc           INTEGER       NOT NULL CHECK (ilosc > 0),
    cena_sprzedazy  DECIMAL(10,2) NOT NULL CHECK (cena_sprzedazy >= 0),
    FOREIGN KEY (id_zamowienia) REFERENCES Zamowienia (id_zamowienia),
    FOREIGN KEY (id_produktu)   REFERENCES Produkty (id_produktu)
);

CREATE TABLE Platnosci (
    id_platnosci   INTEGER       PRIMARY KEY,
    id_zamowienia  INTEGER       NOT NULL,
    metoda         VARCHAR(20)   NOT NULL
        CHECK (metoda IN ('BLIK', 'Karta', 'Przelew', 'Pobranie')),
    kwota          DECIMAL(10,2) NOT NULL CHECK (kwota > 0),
    data_platnosci DATE          NOT NULL,
    FOREIGN KEY (id_zamowienia) REFERENCES Zamowienia (id_zamowienia)
);
"""

# opis struktury do dokumentacji: tabela -> [(pole, typ, klucz / ograniczenia)]
STRUKTURA = {
    "Klienci": [("id_klienta", "INTEGER", "PK"), ("imie", "VARCHAR(40)", "NOT NULL"), ("nazwisko", "VARCHAR(60)", "NOT NULL"),
                ("miasto", "VARCHAR(60)", "NOT NULL"), ("email", "VARCHAR(100)", "NOT NULL, UNIQUE")],
    "Produkty": [("id_produktu", "INTEGER", "PK"), ("nazwa", "VARCHAR(100)", "NOT NULL"), ("kategoria", "VARCHAR(40)", "NOT NULL"),
                 ("cena", "DECIMAL(10,2)", "NOT NULL, CHECK (cena >= 0)")],
    "Zamowienia": [("id_zamowienia", "INTEGER", "PK"), ("id_klienta", "INTEGER", "FK → Klienci, NOT NULL"),
                   ("data_zamowienia", "DATE", "NOT NULL"), ("status", "VARCHAR(20)", "NOT NULL, CHECK (4 statusy)")],
    "Szczegoly_Zamowienia": [("id_szczegolu", "INTEGER", "PK"), ("id_zamowienia", "INTEGER", "FK → Zamowienia, NOT NULL"),
                             ("id_produktu", "INTEGER", "FK → Produkty, NOT NULL"), ("ilosc", "INTEGER", "NOT NULL, CHECK (ilosc > 0)"),
                             ("cena_sprzedazy", "DECIMAL(10,2)", "NOT NULL, CHECK (>= 0)")],
    "Platnosci": [("id_platnosci", "INTEGER", "PK"), ("id_zamowienia", "INTEGER", "FK → Zamowienia, NOT NULL"),
                  ("metoda", "VARCHAR(20)", "NOT NULL, CHECK (4 metody)"), ("kwota", "DECIMAL(10,2)", "NOT NULL, CHECK (kwota > 0)"),
                  ("data_platnosci", "DATE", "NOT NULL")],
}
RELACJE = [("Klienci", "Zamowienia", "id_klienta", "1 : N", "jeden klient składa wiele zamówień"),
           ("Zamowienia", "Szczegoly_Zamowienia", "id_zamowienia", "1 : N", "jedno zamówienie zawiera wiele pozycji"),
           ("Produkty", "Szczegoly_Zamowienia", "id_produktu", "1 : N", "jeden produkt występuje w wielu pozycjach"),
           ("Zamowienia", "Platnosci", "id_zamowienia", "1 : N", "jedno zamówienie może mieć wiele płatności")]

# ----------------------------------------------------------------------------- dane przykładowe
KLIENCI = [  # id, imię, nazwisko, miasto, e-mail
    (1, "Anna", "Kowalska", "Lublin", "anna.kowalska@example.com"),
    (2, "Piotr", "Nowak", "Warszawa", "piotr.nowak@example.com"),
    (3, "Katarzyna", "Wiśniewska", "Kraków", "katarzyna.wisniewska@example.com"),
    (4, "Michał", "Wójcik", "Lublin", "michal.wojcik@example.com"),
    (5, "Agnieszka", "Kamińska", "Gdańsk", "agnieszka.kaminska@example.com"),
    (6, "Tomasz", "Lewandowski", "Wrocław", "tomasz.lewandowski@example.com"),
    (7, "Magdalena", "Zielińska", "Poznań", "magdalena.zielinska@example.com"),
    (8, "Paweł", "Szymański", "Lublin", "pawel.szymanski@example.com"),
    (9, "Joanna", "Woźniak", "Łódź", "joanna.wozniak@example.com"),
    (10, "Krzysztof", "Dąbrowski", "Warszawa", "krzysztof.dabrowski@example.com"),
    (11, "Ewa", "Kozłowska", "Kraków", "ewa.kozlowska@example.com"),
    (12, "Marcin", "Jankowski", "Gdańsk", "marcin.jankowski@example.com"),
]
PRODUKTY = [  # id, nazwa, kategoria, cena
    (1, "Smartfon Nova 200", "Elektronika", 1899.00),
    (2, "Laptop ProBook 15", "Elektronika", 3499.00),
    (3, "Słuchawki bezprzewodowe", "Elektronika", 249.00),
    (4, "Smartwatch Fit", "Elektronika", 499.00),
    (5, "Powerbank 20000 mAh", "Elektronika", 129.00),
    (6, "Klawiatura mechaniczna", "Akcesoria", 229.00),
    (7, "Mysz bezprzewodowa", "Akcesoria", 79.00),
    (8, "Podkładka pod mysz XL", "Akcesoria", 39.00),
    (9, "Kabel USB-C 2 m", "Akcesoria", 29.00),
    (10, "Plecak na laptopa", "Akcesoria", 149.00),
    (11, "Ekspres do kawy", "AGD", 899.00),
    (12, "Czajnik elektryczny", "AGD", 119.00),
    (13, "Blender ręczny", "AGD", 159.00),
    (14, "Python dla analityków danych", "Książki", 59.00),
    (15, "Bazy danych i język SQL", "Książki", 69.00),
    (16, "Gra planszowa Podróże", "Gry", 129.00),
]
ZAMOWIENIA = [  # id, id_klienta, data, status
    (1, 1, "2026-09-03", "Zrealizowane"), (2, 2, "2026-09-05", "Zrealizowane"), (3, 3, "2026-09-09", "Zrealizowane"),
    (4, 4, "2026-09-14", "Zrealizowane"), (5, 1, "2026-09-18", "Zrealizowane"), (6, 5, "2026-09-22", "Zrealizowane"),
    (7, 6, "2026-09-27", "Zrealizowane"), (8, 2, "2026-10-02", "Zrealizowane"), (9, 7, "2026-10-06", "Zrealizowane"),
    (10, 1, "2026-10-11", "Zrealizowane"), (11, 8, "2026-10-15", "Zrealizowane"), (12, 4, "2026-10-19", "Zrealizowane"),
    (13, 9, "2026-10-24", "Zrealizowane"), (14, 6, "2026-10-28", "Zrealizowane"), (15, 10, "2026-11-03", "Zrealizowane"),
    (16, 2, "2026-11-08", "Wysłane"), (17, 3, "2026-11-12", "Wysłane"), (18, 1, "2026-11-17", "Opłacone"),
    (19, 11, "2026-11-21", "Opłacone"), (20, 4, "2026-11-25", "Opłacone"), (21, 6, "2026-12-01", "Opłacone"),
    (22, 5, "2026-12-05", "Nowe"), (23, 7, "2026-12-09", "Nowe"), (24, 9, "2026-12-12", "Nowe"),
]
# pozycje zamówień: id_zamowienia -> [(id_produktu, ilość)] albo [(id_produktu, ilość, cena_sprzedaży)] przy rabacie
POZYCJE_ZAMOWIEN = {
    1: [(1, 1), (9, 2)], 2: [(3, 1), (7, 1)], 3: [(14, 1), (15, 1)], 4: [(11, 1), (12, 1)], 5: [(6, 1), (8, 1), (7, 1)],
    6: [(16, 2)], 7: [(2, 1), (5, 1)], 8: [(10, 1), (9, 3)], 9: [(4, 1), (5, 2)], 10: [(3, 3), (13, 1)],
    11: [(13, 2), (12, 1)], 12: [(14, 2), (15, 1)], 13: [(1, 1, 1799.00), (3, 1)], 14: [(9, 4), (8, 2)],
    15: [(2, 1, 3299.00)], 16: [(7, 3), (6, 1)], 17: [(4, 1), (9, 2)], 18: [(11, 1), (5, 1)], 19: [(16, 1), (14, 1)],
    20: [(3, 2), (5, 1), (9, 1)], 21: [(1, 1, 1799.00), (7, 1)], 22: [(12, 2)], 23: [(15, 2), (14, 1)], 24: [(10, 1), (8, 1)],
}


def szczegoly() -> list[tuple]:
    """Pozycje zamówień jako krotki ``(id_szczegolu, id_zamowienia, id_produktu, ilosc, cena_sprzedazy)``.

    Brak trzeciej wartości w pozycji oznacza sprzedaż po cenie katalogowej z tabeli ``Produkty``.
    """
    ceny = {p[0]: p[3] for p in PRODUKTY}
    wiersze, nr = [], 1
    for zam, poz in POZYCJE_ZAMOWIEN.items():
        for p in poz:
            wiersze.append((nr, zam, p[0], p[1], p[2] if len(p) == 3 else ceny[p[0]]))
            nr += 1
    return wiersze


def platnosci() -> list[tuple]:
    """Płatności ``(id_platnosci, id_zamowienia, metoda, kwota, data_platnosci)`` dla zamówień o statusie innym niż „Nowe”.

    Kwota płatności równa się wartości zamówienia; data to dzień zamówienia plus 0–2 dni.
    """
    wartosc: dict[int, float] = {}
    for _, zam, _, ilosc, cena in szczegoly():
        wartosc[zam] = round(wartosc.get(zam, 0) + ilosc * cena, 2)
    wiersze, nr = [], 1
    for zam, _, data, status in ZAMOWIENIA:
        if status == "Nowe":
            continue
        dzien = (pd.Timestamp(data) + pd.Timedelta(days=zam % 3)).strftime("%Y-%m-%d")
        wiersze.append((nr, zam, METODY[(zam * 3) % 4], wartosc[zam], dzien))
        nr += 1
    return wiersze


def _lit(v) -> str:
    """Zapis wartości jako literał SQL (tekst w apostrofach, liczba z 2 miejscami dla ułamków)."""
    if isinstance(v, str):
        return "'" + v.replace("'", "''") + "'"
    return f"{v:.2f}" if isinstance(v, float) else str(v)


def _insert(tabela: str, kolumny: list[str], wiersze: list[tuple]) -> str:
    linie = ",\n".join("    (" + ", ".join(_lit(v) for v in w) + ")" for w in wiersze)
    return f"INSERT INTO {tabela} ({', '.join(kolumny)}) VALUES\n{linie};\n"


def skrypt_struktura() -> str:
    """Skrypt SQL tworzący tabele (z usunięciem poprzednich wersji)."""
    return DDL


def skrypt_dane() -> str:
    """Skrypt SQL wprowadzający przykładowe dane do wszystkich pięciu tabel."""
    kol = {t: [p[0] for p in STRUKTURA[t]] for t in TABELE}
    return "\n".join([_insert("Klienci", kol["Klienci"], KLIENCI), _insert("Produkty", kol["Produkty"], PRODUKTY),
                      _insert("Zamowienia", kol["Zamowienia"], ZAMOWIENIA),
                      _insert("Szczegoly_Zamowienia", kol["Szczegoly_Zamowienia"], szczegoly()),
                      _insert("Platnosci", kol["Platnosci"], platnosci())])


# ----------------------------------------------------------------------------- zapytania
ZAPYTANIA = [  # nr, część, polecenie, zadanie, SQL
    (1, "II", "SELECT", "Wyświetl wszystkich klientów.", "SELECT *\nFROM Klienci;"),
    (2, "II", "WHERE", "Wyświetl produkty, których cena przekracza 100 zł.",
     "SELECT id_produktu, nazwa, kategoria, cena\nFROM Produkty\nWHERE cena > 100;"),
    (3, "II", "ORDER BY", "Wyświetl produkty od najdroższego do najtańszego.",
     "SELECT nazwa, kategoria, cena\nFROM Produkty\nORDER BY cena DESC;"),
    (4, "II", "GROUP BY", "Oblicz liczbę produktów w każdej kategorii.",
     "SELECT kategoria, COUNT(*) AS liczba_produktow\nFROM Produkty\nGROUP BY kategoria\nORDER BY liczba_produktow DESC, kategoria;"),
    (5, "II", "HAVING", "Wyświetl kategorie, w których znajduje się więcej niż 3 produkty.",
     "SELECT kategoria, COUNT(*) AS liczba_produktow\nFROM Produkty\nGROUP BY kategoria\nHAVING COUNT(*) > 3;"),
    (6, "II", "COUNT", "Oblicz liczbę wszystkich zamówień.", "SELECT COUNT(*) AS liczba_zamowien\nFROM Zamowienia;"),
    (7, "II", "AVG", "Oblicz średnią wartość cen produktów.", "SELECT ROUND(AVG(cena), 2) AS srednia_cena\nFROM Produkty;"),
    (8, "II", "SUM", "Oblicz całkowitą wartość sprzedaży.",
     "SELECT ROUND(SUM(ilosc * cena_sprzedazy), 2) AS wartosc_sprzedazy\nFROM Szczegoly_Zamowienia;"),
    (9, "II", "MIN / MAX", "Znajdź najtańszy i najdroższy produkt.",
     "SELECT 'najtańszy' AS rodzaj, nazwa, cena\nFROM Produkty\nWHERE cena = (SELECT MIN(cena) FROM Produkty)\nUNION ALL\n"
     "SELECT 'najdroższy', nazwa, cena\nFROM Produkty\nWHERE cena = (SELECT MAX(cena) FROM Produkty);"),
    (10, "II", "JOIN", "Wyświetl imię i nazwisko klienta oraz numer i datę jego zamówienia.",
     "SELECT k.imie, k.nazwisko, z.id_zamowienia, z.data_zamowienia\nFROM Klienci AS k\n"
     "JOIN Zamowienia AS z ON z.id_klienta = k.id_klienta\nORDER BY z.data_zamowienia, z.id_zamowienia;"),
    (11, "III", "GROUP BY + HAVING + JOIN", "Wyświetl klientów, którzy złożyli więcej niż 2 zamówienia.",
     "SELECT k.id_klienta, k.imie, k.nazwisko, COUNT(*) AS liczba_zamowien\nFROM Klienci AS k\n"
     "JOIN Zamowienia AS z ON z.id_klienta = k.id_klienta\nGROUP BY k.id_klienta, k.imie, k.nazwisko\n"
     "HAVING COUNT(*) > 2\nORDER BY liczba_zamowien DESC, k.nazwisko;"),
    (12, "III", "SUM + GROUP BY + LIMIT", "Wyświetl trzy najczęściej kupowane produkty.",
     "SELECT p.id_produktu, p.nazwa, SUM(s.ilosc) AS sprzedane_sztuki\nFROM Produkty AS p\n"
     "JOIN Szczegoly_Zamowienia AS s ON s.id_produktu = p.id_produktu\nGROUP BY p.id_produktu, p.nazwa\n"
     "ORDER BY sprzedane_sztuki DESC, p.nazwa\nLIMIT 3;"),
    (13, "III", "JOIN 3 tabel + SUM", "Wyświetl całkowitą wartość zamówień dla każdego klienta, posortowaną malejąco.",
     "SELECT k.imie, k.nazwisko, ROUND(SUM(s.ilosc * s.cena_sprzedazy), 2) AS wartosc_zamowien\nFROM Klienci AS k\n"
     "JOIN Zamowienia AS z ON z.id_klienta = k.id_klienta\nJOIN Szczegoly_Zamowienia AS s ON s.id_zamowienia = z.id_zamowienia\n"
     "GROUP BY k.id_klienta, k.imie, k.nazwisko\nORDER BY wartosc_zamowien DESC;"),
]


def skrypt_zapytania() -> str:
    """Zapytania SQL (część II i III) jako tekst z komentarzami."""
    czesc = {"II": "część II", "III": "część III – dodatkowe"}
    return "\n".join(f"-- Zapytanie {nr} ({czesc[cz]}): {pol} – {zad}\n{sql}\n" for nr, cz, pol, zad, sql in ZAPYTANIA)


def skrypt_sql() -> str:
    """Pełny plik ``sklep_internetowy.sql``: struktura, dane i zapytania."""
    naglowek = ("-- Projekt bazy danych: sklep_internetowy (SQLite)\n"
                "-- Autor: Danylo Chubatiuk, nr albumu 24132, WSPA Lublin, Informatyka (SI)\n"
                "-- Uruchomienie: sqlite3 sklep_internetowy.db < sklep_internetowy.sql  albo Execute SQL w DB Browser for SQLite\n"
                "PRAGMA foreign_keys = ON;\n\n")
    return (naglowek + "-- ===== CZĘŚĆ I: STRUKTURA BAZY =====\n" + skrypt_struktura() +
            "\n-- ===== CZĘŚĆ I: DANE PRZYKŁADOWE =====\n" + skrypt_dane() +
            "\n-- ===== CZĘŚĆ II i III: ZAPYTANIA =====\n" + skrypt_zapytania())


# ----------------------------------------------------------------------------- baza i wykonanie
def utworz_baze(sciezka: Path | str | None = None) -> sqlite3.Connection:
    """Tworzy bazę ``sklep_internetowy.db`` od zera (struktura + dane) i zwraca otwarte połączenie."""
    sciezka = Path(sciezka or KATALOG / "sklep_internetowy.db")
    sciezka.parent.mkdir(parents=True, exist_ok=True)
    sciezka.unlink(missing_ok=True)
    con = sqlite3.connect(sciezka)
    con.execute("PRAGMA foreign_keys = ON")
    con.executescript(skrypt_struktura() + skrypt_dane())
    con.commit()
    return con


def liczba_wierszy(con: sqlite3.Connection) -> dict[str, int]:
    """Liczba wierszy w każdej z pięciu tabel."""
    return {t: con.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0] for t in TABELE}


def wykonaj_zapytania(con: sqlite3.Connection, katalog_csv: Path | None = None) -> list[dict]:
    """Wykonuje 13 zapytań; zwraca listę słowników i (opcjonalnie) zapisuje każdy wynik jako CSV.

    Klucze słownika: ``nr``, ``czesc``, ``polecenie``, ``zadanie``, ``sql``, ``kolumny``, ``wiersze``
    (wszystkie wiersze wyniku jako listy) i ``liczba_wierszy``.
    """
    wyniki = []
    for nr, czesc, pol, zad, sql in ZAPYTANIA:
        df = pd.read_sql_query(sql, con)
        if katalog_csv is not None:
            Path(katalog_csv).mkdir(parents=True, exist_ok=True)
            df.to_csv(Path(katalog_csv) / f"zapytanie_{nr:02d}.csv", index=False, encoding="utf-8-sig")
        wyniki.append({"nr": nr, "czesc": czesc, "polecenie": pol, "zadanie": zad, "sql": sql,
                       "kolumny": list(df.columns), "wiersze": df.astype(object).values.tolist(), "liczba_wierszy": len(df)})
    return wyniki


# ----------------------------------------------------------------------------- diagram ERD
def _zakonczenie(ax, x, y, dx, dy, wiele: bool, kolor="#444444") -> None:
    """Rysuje zakończenie relacji przy krawędzi tabeli: „widełki” (wiele) albo kreskę (jeden)."""
    px, py = -dy, dx                                    # wektor prostopadły do linii
    if wiele:
        for s in (-1, 1):
            ax.plot([x + dx * .38, x], [y + dy * .38, y], color=kolor, lw=1.4)
            ax.plot([x + dx * .38, x + px * .17 * s], [y + dy * .38, y + py * .17 * s], color=kolor, lw=1.4)
            ax.plot([x + px * .17 * s, x], [y + py * .17 * s, y], color=kolor, lw=1.4)
    else:
        ax.plot([x + dx * .30 + px * .17, x + dx * .30 - px * .17], [y + dy * .30 + py * .17, y + dy * .30 - py * .17], color=kolor, lw=1.8)


def rysuj_erd(sciezka: Path | str | None = None) -> Path:
    """Rysuje diagram ERD (notacja „kurzej łapki”) pięciu tabel i zapisuje go jako PNG."""
    sciezka = Path(sciezka or KATALOG / "erd_sklep_internetowy.png")
    sciezka.parent.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(figsize=(12, 8.2))
    ax.set_xlim(0, 12.5)
    ax.set_ylim(0, 8.2)
    ax.axis("off")
    szer, wys_wiersza, wys_naglowka = 3.4, 0.40, 0.55
    polozenie = {"Klienci": (0.2, 7.7), "Zamowienia": (4.55, 7.7), "Szczegoly_Zamowienia": (8.9, 7.7),
                 "Produkty": (8.9, 3.55), "Platnosci": (4.55, 3.55)}
    kol_naglowka = {"Klienci": "#6a4ce2", "Zamowienia": "#257de0", "Szczegoly_Zamowienia": "#257de0",
                    "Produkty": "#00b894", "Platnosci": "#f47230"}
    ramki = {}
    for t, (x, top) in polozenie.items():
        pola = STRUKTURA[t]
        h = wys_naglowka + wys_wiersza * len(pola)
        ax.add_patch(FancyBboxPatch((x, top - h), szer, h, boxstyle="round,pad=0,rounding_size=0.08", fc="white", ec="#666666", lw=1.3, zorder=2))
        ax.add_patch(FancyBboxPatch((x, top - wys_naglowka), szer, wys_naglowka, boxstyle="round,pad=0,rounding_size=0.08",
                                    fc=kol_naglowka[t], ec="#666666", lw=1.3, zorder=3))
        ax.text(x + szer / 2, top - wys_naglowka / 2, t, color="white", ha="center", va="center", fontsize=11.5, fontweight="bold", zorder=4)
        for i, (pole, typ, klucz) in enumerate(pola):
            y = top - wys_naglowka - wys_wiersza * (i + 0.5)
            znacznik = "PK" if klucz.startswith("PK") else ("FK" if "FK" in klucz else "")
            ax.text(x + 0.12, y, znacznik, fontsize=8.5, color="#b00020" if znacznik == "PK" else "#555555", fontweight="bold", va="center", zorder=4)
            ax.text(x + 0.62, y, pole, fontsize=9.5, va="center", zorder=4, fontweight="bold" if znacznik == "PK" else "normal")
            ax.text(x + szer - 0.1, y, typ, fontsize=8.2, color="#666666", va="center", ha="right", zorder=4)
            if i < len(pola) - 1:
                ax.plot([x + 0.05, x + szer - 0.05], [y - wys_wiersza / 2] * 2, color="#e3e3e3", lw=0.8, zorder=3)
        ramki[t] = (x, top - h, x + szer, top)

    def laczenie(a, b, orient, opis, y=None, x=None):
        xa0, ya0, xa1, ya1 = ramki[a]
        xb0, yb0, xb1, yb1 = ramki[b]
        if orient == "h":                               # a po lewej, b po prawej
            ax.plot([xa1, xb0], [y, y], color="#444444", lw=1.4, zorder=1)
            _zakonczenie(ax, xa1, y, 1, 0, False)
            _zakonczenie(ax, xb0, y, -1, 0, True)
            ax.text((xa1 + xb0) / 2, y - 0.30, opis, ha="center", va="top", fontsize=9, style="italic", color="#333333")
            ax.text(xa1 + 0.12, y + 0.10, "1", fontsize=9.5, fontweight="bold", va="bottom", ha="center")
            ax.text(xb0 - 0.17, y + 0.20, "N", fontsize=9.5, fontweight="bold", va="bottom", ha="center")
        else:                                           # a nad b (a – strona „1”, b – strona „N”) lub odwrotnie
            gora, dol = (ramki[a], ramki[b]) if ramki[a][1] > ramki[b][1] else (ramki[b], ramki[a])
            ax.plot([x, x], [dol[3], gora[1]], color="#444444", lw=1.4, zorder=1)
            jeden_na_gorze = ramki[a][1] > ramki[b][1]
            _zakonczenie(ax, x, gora[1], 0, -1, not jeden_na_gorze)
            _zakonczenie(ax, x, dol[3], 0, 1, jeden_na_gorze)
            ax.text(x + 0.14, (gora[1] + dol[3]) / 2, opis, ha="left", va="center", fontsize=9, style="italic", color="#333333")
            y1, y2 = (gora[1] - 0.50, dol[3] + 0.50)
            ax.text(x + 0.14, y1 if jeden_na_gorze else y2, "1", fontsize=9.5, fontweight="bold", ha="left", va="center")
            ax.text(x + 0.14, y2 if jeden_na_gorze else y1, "N", fontsize=9.5, fontweight="bold", ha="left", va="center")

    laczenie("Klienci", "Zamowienia", "h", "składa", y=6.3)
    laczenie("Zamowienia", "Szczegoly_Zamowienia", "h", "zawiera", y=6.3)
    laczenie("Zamowienia", "Platnosci", "v", "jest opłacane", x=6.25)
    laczenie("Produkty", "Szczegoly_Zamowienia", "v", "występuje w", x=10.6)
    ax.text(6.25, 0.35, "ERD bazy sklep_internetowy – klucze: PK (główny), FK (obcy); relacje 1:N w notacji „kurzej łapki”",
            ha="center", fontsize=9.5, color="#444444")
    fig.savefig(sciezka, dpi=170, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return sciezka


# ----------------------------------------------------------------------------- całość
def uruchom_sklep(katalog: Path | str | None = None) -> dict:
    """Pełne Zadanie 5: baza, 13 zapytań, plik ``.sql``, diagram ERD i wyniki w CSV.

    Zwraca słownik gotowy do zapisu w ``results.json`` (przy każdym zapytaniu do 12 pierwszych wierszy wyniku).
    """
    katalog = Path(katalog or KATALOG)
    katalog.mkdir(parents=True, exist_ok=True)
    con = utworz_baze(katalog / "sklep_internetowy.db")
    try:
        wiersze = liczba_wierszy(con)
        bledy_fk = len(con.execute("PRAGMA foreign_key_check").fetchall())
        wyniki = wykonaj_zapytania(con, katalog / "wyniki")
    finally:
        con.close()
    (katalog / "sklep_internetowy.sql").write_text(skrypt_sql(), encoding="utf-8")
    erd = rysuj_erd(katalog / "erd_sklep_internetowy.png")
    return {"tabele": wiersze, "bledy_kluczy_obcych": bledy_fk, "plik_sql": "sklep_internetowy.sql", "erd": erd.name,
            "zapytania": [{**w, "wiersze": w["wiersze"][:12]} for w in wyniki]}
