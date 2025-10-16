# Wirtualny kantor złota

Aplikacja to niewielka usługa, która daje Klientowi 
możliwość pobrania aktualnej ceny złota z Narodowego Banku Polskiego.

![img_1.png](md_pics/app.png)

# Konfiguracja projektu

Aby skonfigurować projekt, wykonaj następujące czynności:

Pobierz i zainstaluj Node.js. Pamiętaj, że npm jest również zainstalowany, 
więc jeśli chcesz go używać, masz już za sobą kroki wstępne.

1. mkdir kantor_zlota
2. cd kantor_zlota
3. git clone https://github.com/Pawel-git-collab/bureaux-de-change_bonus.git
4. npm install
5. npm start 



# Dokumentacja projektu

## Specyfikacja funkcjonalna

- pobiera kurs złota z API NBP (spot),
- wylicza ceny:
- kupna = spot + 1%,
- sprzedaży = spot - 1%,
- umożliwia podanie ilości złota (input),
- ma dwa przyciski: Kup i Sprzedaj,
- zapisuje operacje do lokalnej bazy danych (SQLite),
- wyświetla historię operacji  (ID, data, typ, ilość, cena, wartość),


![img_1.png](md_pics/historia_transakcji.png)

- aplikacja ma możliwość filtrowania kupno/sprzedaz
- jest możliwość eksportowania danych do pliku .csv
- pokazuje wynik kantoru (suma sprzedaży – suma kupna).
- aplikacja jest odseparowana od logiki biznesowej, od elementów funkcyjnych od GUI,
przez 3 foldery  model-view-controller 
- aplikacja również działa w sytuacji gdy nie ma dostępu do API, pobiera wtedy ostatnią 
 ściagnięta cenę kiedy był dostęp do API.  


  
# Informacje kontaktowe

👨Paweł Dorużyński

☎ +48 530 483 006

📫 pawel.doruzynski@gmail.com





