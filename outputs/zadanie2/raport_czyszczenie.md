# Raport z czyszczenia danych (Zadanie 2)

## A. Charakterystyka danych
- rekordów przed czyszczeniem: **20**, kolumn: **8**
- kolumny: id, data, kategoria, produkt, cena, ilosc, miasto, ocena
- typy danych (po wczytaniu): id: int64, data: str, kategoria: str, produkt: str, cena: float64, ilosc: float64, miasto: str, ocena: float64

## B. Problemy wykryte w danych
- **braki danych:** cena – 1 (5,0%), ilosc – 1 (5,0%), ocena – 1 (5,0%)
- **duplikaty:** pełnych wierszy 0; powtórzone zakupy (ten sam produkt, cena, ilość, miasto i ocena w kolejnych dniach): 3 – id 12 (Monitor), id 16 (Rower), id 20 (Telefon)
- **błędne wartości:** ilość ujemna Lampa (-2); ocena poza skalą 1–5: Stół (6)
- **niejednolity zapis tekstu:** kategorie ['Dom', 'Elektronika', 'Odzież', 'Sport', 'dom', 'elektronika', 'odziez'] oraz miasta ['Gdansk', 'Gdańsk', 'Krakow', 'Kraków', 'Lodz', 'Poznan', 'Poznań', 'Warszawa', 'Wrocław', 'warszawa', 'wroclaw', 'Łódź']
- **nieprawidłowe typy:** `data` wczytana jako tekst (str/object), `ilosc` i `ocena` jako liczby rzeczywiste (float)
- **potencjalne wartości odstające (IQR, cena):** Laptop (3499,99 zł), Rower (4500,0 zł), Telefon (2499,99 zł)

## C. Wykonane operacje
- braki: `cena` – mediana w kategorii (grupowa), `ilosc` – mediana 2,0, `ocena` – mediana 5,0
- duplikaty: `drop_duplicates(subset=[kategoria, produkt, cena, ilosc, miasto, ocena])`, zostawiony pierwszy wpis
- tekst: ujednolicenie wielkości liter i polskich znaków (Dom, Elektronika, Odzież, Sport; Gdańsk, Kraków, Poznań, Warszawa, Wrocław, Łódź)
- błędne wartości: zamiana na NaN, a następnie uzupełnienie medianą (nie zgadujemy "poprawnej" wartości)
- wartości odstające: **pozostawione** (rower 4500 zł jest realną ceną, a nie błędem)

## D. Wynik
- rekordów po czyszczeniu: **17**
- braków po czyszczeniu: **0**
- duplikatów po czyszczeniu: **0**
- średnia cena: **894,7 zł**
- całkowita wartość sprzedaży: **24459,66 zł**
