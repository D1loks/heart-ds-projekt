-- Projekt: Analiza czynników związanych z występowaniem chorób serca (baza heart.db, SQLite)
-- Autor: Danylo Chubatiuk, nr albumu 24132

-- === STRUKTURA BAZY ===
CREATE TABLE plec (kod INTEGER PRIMARY KEY, opis TEXT NOT NULL);
CREATE TABLE typy_bolu (kod INTEGER PRIMARY KEY, opis TEXT NOT NULL);
CREATE TABLE grupy_wiekowe (id_grupy INTEGER PRIMARY KEY, nazwa TEXT NOT NULL, wiek_od INTEGER NOT NULL, wiek_do INTEGER NOT NULL);
CREATE TABLE pacjenci (
    id_pacjenta INTEGER PRIMARY KEY,
    wiek        INTEGER NOT NULL,
    plec_kod    INTEGER NOT NULL REFERENCES plec(kod),
    id_grupy    INTEGER NOT NULL REFERENCES grupy_wiekowe(id_grupy));
CREATE TABLE badania (
    id_pacjenta     INTEGER PRIMARY KEY REFERENCES pacjenci(id_pacjenta),
    cisnienie_spocz INTEGER, cholesterol INTEGER, cukier_na_czczo INTEGER, ekg_spocz INTEGER);
CREATE TABLE test_wysilkowy (
    id_pacjenta INTEGER PRIMARY KEY REFERENCES pacjenci(id_pacjenta),
    tetno_max INTEGER, dlawica_wysilkowa INTEGER, oldpeak REAL, nachylenie_st INTEGER, liczba_naczyn INTEGER, thal INTEGER);
CREATE TABLE rozpoznanie (
    id_pacjenta  INTEGER PRIMARY KEY REFERENCES pacjenci(id_pacjenta),
    typ_bolu_kod INTEGER NOT NULL REFERENCES typy_bolu(kod),
    num INTEGER NOT NULL, choroba INTEGER NOT NULL CHECK (choroba IN (0, 1)));

-- Zapytanie 1: Podstawowe statystyki wieku (COUNT, MIN, MAX, AVG)
SELECT COUNT(*) AS liczba_pacjentow, MIN(wiek) AS wiek_min, MAX(wiek) AS wiek_max, ROUND(AVG(wiek), 1) AS wiek_sredni
FROM pacjenci;

-- Zapytanie 2: Liczba i odsetek chorych wg płci (JOIN, GROUP BY, SUM, AVG, ORDER BY)
SELECT pl.opis AS plec, COUNT(*) AS liczba, SUM(r.choroba) AS chorzy,
       ROUND(100.0 * AVG(r.choroba), 1) AS odsetek_chorych
FROM pacjenci p
JOIN plec pl ON pl.kod = p.plec_kod
JOIN rozpoznanie r ON r.id_pacjenta = p.id_pacjenta
GROUP BY pl.opis
ORDER BY odsetek_chorych DESC;

-- Zapytanie 3: Mężczyźni 55+ z cholesterolem > 250 (WHERE, ORDER BY, LIMIT)
SELECT p.id_pacjenta, p.wiek, b.cholesterol, b.cisnienie_spocz, r.choroba
FROM pacjenci p
JOIN badania b ON b.id_pacjenta = p.id_pacjenta
JOIN rozpoznanie r ON r.id_pacjenta = p.id_pacjenta
WHERE p.plec_kod = 1 AND p.wiek >= 55 AND b.cholesterol > 250
ORDER BY b.cholesterol DESC
LIMIT 10;

-- Zapytanie 4: Płeć × grupa wiekowa: liczba, chorzy, odsetek, średni cholesterol i ciśnienie (JOIN 4 tabel, GROUP BY)
SELECT pl.opis AS plec, g.nazwa AS grupa_wiekowa, COUNT(*) AS liczba, SUM(r.choroba) AS chorzy,
       ROUND(100.0 * AVG(r.choroba), 1) AS odsetek_chorych,
       ROUND(AVG(b.cholesterol), 1) AS sr_cholesterol, ROUND(AVG(b.cisnienie_spocz), 1) AS sr_cisnienie
FROM pacjenci p
JOIN plec pl ON pl.kod = p.plec_kod
JOIN grupy_wiekowe g ON g.id_grupy = p.id_grupy
JOIN rozpoznanie r ON r.id_pacjenta = p.id_pacjenta
JOIN badania b ON b.id_pacjenta = p.id_pacjenta
GROUP BY pl.opis, g.id_grupy
ORDER BY pl.opis, g.id_grupy;

-- Zapytanie 5: Grupy z co najmniej 20 pacjentami i odsetkiem chorych powyżej 50% (HAVING)
SELECT pl.opis AS plec, g.nazwa AS grupa_wiekowa, COUNT(*) AS liczba,
       ROUND(100.0 * AVG(r.choroba), 1) AS odsetek_chorych
FROM pacjenci p
JOIN plec pl ON pl.kod = p.plec_kod
JOIN grupy_wiekowe g ON g.id_grupy = p.id_grupy
JOIN rozpoznanie r ON r.id_pacjenta = p.id_pacjenta
GROUP BY pl.opis, g.id_grupy
HAVING COUNT(*) >= 20 AND AVG(r.choroba) > 0.5
ORDER BY odsetek_chorych DESC;

-- Zapytanie 6: Typ bólu w klatce: liczba, wiek (MIN/AVG/MAX) i odsetek chorych (JOIN, GROUP BY)
SELECT tb.opis AS typ_bolu, COUNT(*) AS liczba, MIN(p.wiek) AS wiek_min, ROUND(AVG(p.wiek), 1) AS wiek_sr, MAX(p.wiek) AS wiek_max,
       ROUND(100.0 * AVG(r.choroba), 1) AS odsetek_chorych
FROM rozpoznanie r
JOIN typy_bolu tb ON tb.kod = r.typ_bolu_kod
JOIN pacjenci p ON p.id_pacjenta = r.id_pacjenta
GROUP BY tb.opis
ORDER BY odsetek_chorych DESC;

-- Zapytanie 7: Średnie wartości pomiarów u chorych i zdrowych (JOIN 3 tabel, AVG)
SELECT CASE r.choroba WHEN 1 THEN 'Choroba serca' ELSE 'Brak choroby' END AS status, COUNT(*) AS liczba,
       ROUND(AVG(b.cisnienie_spocz), 1) AS sr_cisnienie, ROUND(AVG(b.cholesterol), 1) AS sr_cholesterol,
       ROUND(AVG(t.tetno_max), 1) AS sr_tetno_max, ROUND(AVG(t.oldpeak), 2) AS sr_oldpeak
FROM rozpoznanie r
JOIN badania b ON b.id_pacjenta = r.id_pacjenta
JOIN test_wysilkowy t ON t.id_pacjenta = r.id_pacjenta
GROUP BY r.choroba;

-- Zapytanie 8: Dławica wysiłkowa wg płci i statusu (SUM, COUNT, GROUP BY)
SELECT pl.opis AS plec, r.choroba, COUNT(*) AS liczba, SUM(t.dlawica_wysilkowa) AS z_dlawica_wysilkowa
FROM pacjenci p
JOIN plec pl ON pl.kod = p.plec_kod
JOIN rozpoznanie r ON r.id_pacjenta = p.id_pacjenta
JOIN test_wysilkowy t ON t.id_pacjenta = p.id_pacjenta
GROUP BY pl.opis, r.choroba
ORDER BY pl.opis, r.choroba;

-- Zapytanie 9: 10 pacjentów z największym obniżeniem odcinka ST – oldpeak (ORDER BY, LIMIT)
SELECT p.id_pacjenta, p.wiek, pl.opis AS plec, t.oldpeak, t.tetno_max, r.num
FROM pacjenci p
JOIN plec pl ON pl.kod = p.plec_kod
JOIN test_wysilkowy t ON t.id_pacjenta = p.id_pacjenta
JOIN rozpoznanie r ON r.id_pacjenta = p.id_pacjenta
ORDER BY t.oldpeak DESC, p.wiek
LIMIT 10;

-- Zapytanie 10: Pacjenci z cholesterolem powyżej średniej – podzapytanie (WHERE, COUNT, GROUP BY)
SELECT pl.opis AS plec, COUNT(*) AS powyzej_sredniej_chol, ROUND(100.0 * AVG(r.choroba), 1) AS odsetek_chorych
FROM badania b
JOIN pacjenci p ON p.id_pacjenta = b.id_pacjenta
JOIN plec pl ON pl.kod = p.plec_kod
JOIN rozpoznanie r ON r.id_pacjenta = b.id_pacjenta
WHERE b.cholesterol > (SELECT AVG(cholesterol) FROM badania)
GROUP BY pl.opis;

-- Zapytanie 11: Kategorie ciśnienia spoczynkowego a choroba (CASE, GROUP BY, HAVING)
SELECT CASE WHEN b.cisnienie_spocz < 120 THEN '1. prawidłowe (<120)'
            WHEN b.cisnienie_spocz < 140 THEN '2. podwyższone (120–139)'
            ELSE '3. nadciśnienie (>=140)' END AS kategoria_cisnienia,
       COUNT(*) AS liczba, ROUND(100.0 * AVG(r.choroba), 1) AS odsetek_chorych
FROM badania b
JOIN rozpoznanie r ON r.id_pacjenta = b.id_pacjenta
GROUP BY kategoria_cisnienia
HAVING COUNT(*) >= 10
ORDER BY kategoria_cisnienia;

-- Zapytanie 12: Najmłodszy i najstarszy chory oraz średni wiek chorych wg płci (MIN, MAX, AVG, WHERE)
SELECT pl.opis AS plec, COUNT(*) AS chorzy, MIN(p.wiek) AS najmlodszy, MAX(p.wiek) AS najstarszy, ROUND(AVG(p.wiek), 1) AS wiek_sredni
FROM pacjenci p
JOIN plec pl ON pl.kod = p.plec_kod
JOIN rozpoznanie r ON r.id_pacjenta = p.id_pacjenta
WHERE r.choroba = 1
GROUP BY pl.opis;

-- Zapytanie 13: Odsetek chorych wg liczby zwężonych naczyń (GROUP BY, HAVING, COUNT, AVG)
SELECT t.liczba_naczyn, COUNT(*) AS liczba, SUM(r.choroba) AS chorzy, ROUND(100.0 * AVG(r.choroba), 1) AS odsetek_chorych
FROM test_wysilkowy t
JOIN rozpoznanie r ON r.id_pacjenta = t.id_pacjenta
GROUP BY t.liczba_naczyn
HAVING COUNT(*) >= 5
ORDER BY t.liczba_naczyn;
