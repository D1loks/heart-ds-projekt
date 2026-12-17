-- Projekt bazy danych: sklep_internetowy (SQLite)
-- Autor: Danylo Chubatiuk, nr albumu 24132, WSPA Lublin, Informatyka (SI)
-- Uruchomienie: sqlite3 sklep_internetowy.db < sklep_internetowy.sql  albo Execute SQL w DB Browser for SQLite
PRAGMA foreign_keys = ON;

-- ===== CZĘŚĆ I: STRUKTURA BAZY =====
DROP TABLE IF EXISTS Platnosci;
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

-- ===== CZĘŚĆ I: DANE PRZYKŁADOWE =====
INSERT INTO Klienci (id_klienta, imie, nazwisko, miasto, email) VALUES
    (1, 'Anna', 'Kowalska', 'Lublin', 'anna.kowalska@example.com'),
    (2, 'Piotr', 'Nowak', 'Warszawa', 'piotr.nowak@example.com'),
    (3, 'Katarzyna', 'Wiśniewska', 'Kraków', 'katarzyna.wisniewska@example.com'),
    (4, 'Michał', 'Wójcik', 'Lublin', 'michal.wojcik@example.com'),
    (5, 'Agnieszka', 'Kamińska', 'Gdańsk', 'agnieszka.kaminska@example.com'),
    (6, 'Tomasz', 'Lewandowski', 'Wrocław', 'tomasz.lewandowski@example.com'),
    (7, 'Magdalena', 'Zielińska', 'Poznań', 'magdalena.zielinska@example.com'),
    (8, 'Paweł', 'Szymański', 'Lublin', 'pawel.szymanski@example.com'),
    (9, 'Joanna', 'Woźniak', 'Łódź', 'joanna.wozniak@example.com'),
    (10, 'Krzysztof', 'Dąbrowski', 'Warszawa', 'krzysztof.dabrowski@example.com'),
    (11, 'Ewa', 'Kozłowska', 'Kraków', 'ewa.kozlowska@example.com'),
    (12, 'Marcin', 'Jankowski', 'Gdańsk', 'marcin.jankowski@example.com');

INSERT INTO Produkty (id_produktu, nazwa, kategoria, cena) VALUES
    (1, 'Smartfon Nova 200', 'Elektronika', 1899.00),
    (2, 'Laptop ProBook 15', 'Elektronika', 3499.00),
    (3, 'Słuchawki bezprzewodowe', 'Elektronika', 249.00),
    (4, 'Smartwatch Fit', 'Elektronika', 499.00),
    (5, 'Powerbank 20000 mAh', 'Elektronika', 129.00),
    (6, 'Klawiatura mechaniczna', 'Akcesoria', 229.00),
    (7, 'Mysz bezprzewodowa', 'Akcesoria', 79.00),
    (8, 'Podkładka pod mysz XL', 'Akcesoria', 39.00),
    (9, 'Kabel USB-C 2 m', 'Akcesoria', 29.00),
    (10, 'Plecak na laptopa', 'Akcesoria', 149.00),
    (11, 'Ekspres do kawy', 'AGD', 899.00),
    (12, 'Czajnik elektryczny', 'AGD', 119.00),
    (13, 'Blender ręczny', 'AGD', 159.00),
    (14, 'Python dla analityków danych', 'Książki', 59.00),
    (15, 'Bazy danych i język SQL', 'Książki', 69.00),
    (16, 'Gra planszowa Podróże', 'Gry', 129.00);

INSERT INTO Zamowienia (id_zamowienia, id_klienta, data_zamowienia, status) VALUES
    (1, 1, '2026-09-03', 'Zrealizowane'),
    (2, 2, '2026-09-05', 'Zrealizowane'),
    (3, 3, '2026-09-09', 'Zrealizowane'),
    (4, 4, '2026-09-14', 'Zrealizowane'),
    (5, 1, '2026-09-18', 'Zrealizowane'),
    (6, 5, '2026-09-22', 'Zrealizowane'),
    (7, 6, '2026-09-27', 'Zrealizowane'),
    (8, 2, '2026-10-02', 'Zrealizowane'),
    (9, 7, '2026-10-06', 'Zrealizowane'),
    (10, 1, '2026-10-11', 'Zrealizowane'),
    (11, 8, '2026-10-15', 'Zrealizowane'),
    (12, 4, '2026-10-19', 'Zrealizowane'),
    (13, 9, '2026-10-24', 'Zrealizowane'),
    (14, 6, '2026-10-28', 'Zrealizowane'),
    (15, 10, '2026-11-03', 'Zrealizowane'),
    (16, 2, '2026-11-08', 'Wysłane'),
    (17, 3, '2026-11-12', 'Wysłane'),
    (18, 1, '2026-11-17', 'Opłacone'),
    (19, 11, '2026-11-21', 'Opłacone'),
    (20, 4, '2026-11-25', 'Opłacone'),
    (21, 6, '2026-12-01', 'Opłacone'),
    (22, 5, '2026-12-05', 'Nowe'),
    (23, 7, '2026-12-09', 'Nowe'),
    (24, 9, '2026-12-12', 'Nowe');

INSERT INTO Szczegoly_Zamowienia (id_szczegolu, id_zamowienia, id_produktu, ilosc, cena_sprzedazy) VALUES
    (1, 1, 1, 1, 1899.00),
    (2, 1, 9, 2, 29.00),
    (3, 2, 3, 1, 249.00),
    (4, 2, 7, 1, 79.00),
    (5, 3, 14, 1, 59.00),
    (6, 3, 15, 1, 69.00),
    (7, 4, 11, 1, 899.00),
    (8, 4, 12, 1, 119.00),
    (9, 5, 6, 1, 229.00),
    (10, 5, 8, 1, 39.00),
    (11, 5, 7, 1, 79.00),
    (12, 6, 16, 2, 129.00),
    (13, 7, 2, 1, 3499.00),
    (14, 7, 5, 1, 129.00),
    (15, 8, 10, 1, 149.00),
    (16, 8, 9, 3, 29.00),
    (17, 9, 4, 1, 499.00),
    (18, 9, 5, 2, 129.00),
    (19, 10, 3, 3, 249.00),
    (20, 10, 13, 1, 159.00),
    (21, 11, 13, 2, 159.00),
    (22, 11, 12, 1, 119.00),
    (23, 12, 14, 2, 59.00),
    (24, 12, 15, 1, 69.00),
    (25, 13, 1, 1, 1799.00),
    (26, 13, 3, 1, 249.00),
    (27, 14, 9, 4, 29.00),
    (28, 14, 8, 2, 39.00),
    (29, 15, 2, 1, 3299.00),
    (30, 16, 7, 3, 79.00),
    (31, 16, 6, 1, 229.00),
    (32, 17, 4, 1, 499.00),
    (33, 17, 9, 2, 29.00),
    (34, 18, 11, 1, 899.00),
    (35, 18, 5, 1, 129.00),
    (36, 19, 16, 1, 129.00),
    (37, 19, 14, 1, 59.00),
    (38, 20, 3, 2, 249.00),
    (39, 20, 5, 1, 129.00),
    (40, 20, 9, 1, 29.00),
    (41, 21, 1, 1, 1799.00),
    (42, 21, 7, 1, 79.00),
    (43, 22, 12, 2, 119.00),
    (44, 23, 15, 2, 69.00),
    (45, 23, 14, 1, 59.00),
    (46, 24, 10, 1, 149.00),
    (47, 24, 8, 1, 39.00);

INSERT INTO Platnosci (id_platnosci, id_zamowienia, metoda, kwota, data_platnosci) VALUES
    (1, 1, 'Pobranie', 1957.00, '2026-09-04'),
    (2, 2, 'Przelew', 328.00, '2026-09-07'),
    (3, 3, 'Karta', 128.00, '2026-09-09'),
    (4, 4, 'BLIK', 1018.00, '2026-09-15'),
    (5, 5, 'Pobranie', 347.00, '2026-09-20'),
    (6, 6, 'Przelew', 258.00, '2026-09-22'),
    (7, 7, 'Karta', 3628.00, '2026-09-28'),
    (8, 8, 'BLIK', 236.00, '2026-10-04'),
    (9, 9, 'Pobranie', 757.00, '2026-10-06'),
    (10, 10, 'Przelew', 906.00, '2026-10-12'),
    (11, 11, 'Karta', 437.00, '2026-10-17'),
    (12, 12, 'BLIK', 187.00, '2026-10-19'),
    (13, 13, 'Pobranie', 2048.00, '2026-10-25'),
    (14, 14, 'Przelew', 194.00, '2026-10-30'),
    (15, 15, 'Karta', 3299.00, '2026-11-03'),
    (16, 16, 'BLIK', 466.00, '2026-11-09'),
    (17, 17, 'Pobranie', 557.00, '2026-11-14'),
    (18, 18, 'Przelew', 1028.00, '2026-11-17'),
    (19, 19, 'Karta', 188.00, '2026-11-22'),
    (20, 20, 'BLIK', 656.00, '2026-11-27'),
    (21, 21, 'Pobranie', 1878.00, '2026-12-01');

-- ===== CZĘŚĆ II i III: ZAPYTANIA =====
-- Zapytanie 1 (część II): SELECT – Wyświetl wszystkich klientów.
SELECT *
FROM Klienci;

-- Zapytanie 2 (część II): WHERE – Wyświetl produkty, których cena przekracza 100 zł.
SELECT id_produktu, nazwa, kategoria, cena
FROM Produkty
WHERE cena > 100;

-- Zapytanie 3 (część II): ORDER BY – Wyświetl produkty od najdroższego do najtańszego.
SELECT nazwa, kategoria, cena
FROM Produkty
ORDER BY cena DESC;

-- Zapytanie 4 (część II): GROUP BY – Oblicz liczbę produktów w każdej kategorii.
SELECT kategoria, COUNT(*) AS liczba_produktow
FROM Produkty
GROUP BY kategoria
ORDER BY liczba_produktow DESC, kategoria;

-- Zapytanie 5 (część II): HAVING – Wyświetl kategorie, w których znajduje się więcej niż 3 produkty.
SELECT kategoria, COUNT(*) AS liczba_produktow
FROM Produkty
GROUP BY kategoria
HAVING COUNT(*) > 3;

-- Zapytanie 6 (część II): COUNT – Oblicz liczbę wszystkich zamówień.
SELECT COUNT(*) AS liczba_zamowien
FROM Zamowienia;

-- Zapytanie 7 (część II): AVG – Oblicz średnią wartość cen produktów.
SELECT ROUND(AVG(cena), 2) AS srednia_cena
FROM Produkty;

-- Zapytanie 8 (część II): SUM – Oblicz całkowitą wartość sprzedaży.
SELECT ROUND(SUM(ilosc * cena_sprzedazy), 2) AS wartosc_sprzedazy
FROM Szczegoly_Zamowienia;

-- Zapytanie 9 (część II): MIN / MAX – Znajdź najtańszy i najdroższy produkt.
SELECT 'najtańszy' AS rodzaj, nazwa, cena
FROM Produkty
WHERE cena = (SELECT MIN(cena) FROM Produkty)
UNION ALL
SELECT 'najdroższy', nazwa, cena
FROM Produkty
WHERE cena = (SELECT MAX(cena) FROM Produkty);

-- Zapytanie 10 (część II): JOIN – Wyświetl imię i nazwisko klienta oraz numer i datę jego zamówienia.
SELECT k.imie, k.nazwisko, z.id_zamowienia, z.data_zamowienia
FROM Klienci AS k
JOIN Zamowienia AS z ON z.id_klienta = k.id_klienta
ORDER BY z.data_zamowienia, z.id_zamowienia;

-- Zapytanie 11 (część III – dodatkowe): GROUP BY + HAVING + JOIN – Wyświetl klientów, którzy złożyli więcej niż 2 zamówienia.
SELECT k.id_klienta, k.imie, k.nazwisko, COUNT(*) AS liczba_zamowien
FROM Klienci AS k
JOIN Zamowienia AS z ON z.id_klienta = k.id_klienta
GROUP BY k.id_klienta, k.imie, k.nazwisko
HAVING COUNT(*) > 2
ORDER BY liczba_zamowien DESC, k.nazwisko;

-- Zapytanie 12 (część III – dodatkowe): SUM + GROUP BY + LIMIT – Wyświetl trzy najczęściej kupowane produkty.
SELECT p.id_produktu, p.nazwa, SUM(s.ilosc) AS sprzedane_sztuki
FROM Produkty AS p
JOIN Szczegoly_Zamowienia AS s ON s.id_produktu = p.id_produktu
GROUP BY p.id_produktu, p.nazwa
ORDER BY sprzedane_sztuki DESC, p.nazwa
LIMIT 3;

-- Zapytanie 13 (część III – dodatkowe): JOIN 3 tabel + SUM – Wyświetl całkowitą wartość zamówień dla każdego klienta, posortowaną malejąco.
SELECT k.imie, k.nazwisko, ROUND(SUM(s.ilosc * s.cena_sprzedazy), 2) AS wartosc_zamowien
FROM Klienci AS k
JOIN Zamowienia AS z ON z.id_klienta = k.id_klienta
JOIN Szczegoly_Zamowienia AS s ON s.id_zamowienia = z.id_zamowienia
GROUP BY k.id_klienta, k.imie, k.nazwisko
ORDER BY wartosc_zamowien DESC;
