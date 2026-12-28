# Satuy i Wolf FGB-28

Profil dla cr3pt/satel_tuya_bridge (sprawdzony z parserem c98743d).
Nie wymaga dodatkowego serwera. Korzysta z istniejących wiadomości JSON
ebusd. Historia jest włączona. Publikacja MQTT i urządzenia Tuya są wyłączone
dla nowych pozycji. Nie ma poleceń sterujących.

1. Zrób kopię używanego przez Satuy pliku sensors.yaml.
2. W panelu Satuy dodaj wybrane czujniki według sensors.example.yaml albo
   scal wpisy pod istniejącym kluczem sensors. Nie zastępuj całego pliku.
   Satuy wybiera jeden czujnik na temat. Jeśli temat już istnieje, zachowaj
   jego nazwę i dotychczasowe cele. Nie dodawaj duplikatu. Dla mieszacza
   wybierz MixerStatus albo TempFloor, jeśli używasz już temperatury podłogi.
3. Po przeładowaniu czujników sprawdź historię. Pole JSON jest czułe na
   wielkość liter. Nazwy pól liczbowych muszą pozostać tekstem.
   Profil nie wymaga restartu ebusd.

Modulacja pochodzi z PM025 (CC6F01), a nie z pola modulation w 0503.
Kod 14 (Kaskada) nie określa stanu płomienia. Stan mieszacza w MQTT
pozostaje bez zmian. Standby oznacza czuwanie, Pump on pracę pompy,
Mdwn zamykanie, Mup otwieranie, a P+ dodatkowo pracę pompy.

## Cykle z logu Satuy

Dla rozpakowanego mqtt.log ze skryptu tools/ebusd_collect.sh uruchom
z katalogu repozytorium konfiguracji ebusd (Python 3.9 lub nowszy).

    python3 satuy/cykle.py /ścieżka/do/mqtt.log > cykle.csv

Skrypt czyta tylko lokalny plik. Rozpoznaje pełne okresy płomienia
na podstawie FHA_status_a.flame. Tryb bierze z Demand_f1_10.status
podczas pracy, z ważnością 100 s. Przy sprzecznych lub brakujących
żądaniach oznacza tryb jako niepewny. Pomija cykle przecięte przerwą
w próbkach płomienia powyżej 90 s i niepełne cykle na granicach pliku.
Czas w CSV jest lokalny dla Polski. Granice zależą od częstości próbkowania.

## Postój CO

Domyślna blokada w analizie wynosi 20 minut zgodnie z nastawą tej instalacji.
Opcja `--blokada-min 20` służy wyłącznie do porównania w CSV.
Ostatnia kolumna to czas od zaniku płomienia do zapłonu pomniejszony
o blokadę, tylko między kolejnymi pełnymi cyklami CO. Po luce w danych
lub przy zmianie trybu pole pozostaje puste. Znaczniki MQTT są przybliżone.

## Przygotowanie kopii konfiguracji Satuy

Zamiast ręcznego dodawania wpisów można uruchomić skrypt z PyYAML.

    python3 satuy/scal.py /ścieżka/do/sensors.yaml sensors.propozycja.yaml

Skrypt wymaga niepustej listy blokowej sensors. Zachowuje treść istniejących
wpisów, pomija zajęte nazwy i tematy, odmawia nadpisania pliku wynikowego.
Nie przeładowuje Satuy i nie łączy się z urządzeniami.
