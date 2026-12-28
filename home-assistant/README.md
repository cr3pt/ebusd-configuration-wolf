# Diagnostyka FGB-28 w Home Assistant

Pakiet korzysta z istniejących komunikatów MQTT JSON z prefiksem ebusd.
Nie wysyła poleceń, nie uruchamia odpytywania i nie zmienia nastaw.
Do użycia pakietu wystarczą tematy zarejestrowane 27–28 grudnia.
Nie wymaga aktualizacji CSV ani restartu ebusd.

1. Sprawdź, czy w Home Assistant działa integracja MQTT i Recorder.
2. Skopiuj tylko fgb28.yaml do katalogu packages w konfiguracji HA.
   Jeżeli masz już obsługę pakietów, zachowaj istniejący sposób ich ładowania.
   W przeciwnym razie dodaj do sekcji homeassistant w configuration.yaml
   poniższy wpis (nie powielaj sekcji).

    ```yaml
    homeassistant:
      packages: !include_dir_named packages
    ```

3. Sprawdź konfigurację HA i po pomyślnej kontroli zrestartuj HA.
   Jeśli identyfikatory binary_sensor.fgb_plomien lub sensor.fgb_zadanie
   są zajęte, dostosuj odwołania w pakiecie do rzeczywistych ID.
4. Sprawdź stan płomienia, żądanie regulatora i pracę palnika. Przy innym
   prefiksie MQTT dostosuj state_topic. Dane wygasają po 90–240 sekundach.
   Po zmianie częstotliwości publikacji dostosuj też expire_after.

## Interpretacja

- O pracy palnika decyduje flaga płomienia 0503. Kod 14 określa tryb
  sterowania i występuje także na postoju. Sam nie określa liczby kotłów.
- Żądanie F1 → 10 rozróżnia CO i CWU. Po zapłonie opis może pojawić się
  dopiero z następnym telegramem. Brak danych o płomieniu oznacza
  niedostępność. Pracujący palnik bez znanego żądania ma osobny stan.
- Modulacja pochodzi z PM025 (CC6F01). Przy transmisji asynchronicznej
  ostatnia próbka może pochodzić sprzed zgaszenia płomienia. Pole
  modulation z FHA_status_a pozostaje dla zgodności ze starszymi odbiorcami.
- Stan pompy pochodzi z flagi 0503, a wysterowanie z PM052.
  Tłumaczenia mieszacza dotyczą tylko widoku HA.
- Historia z ostatnich 24 h zlicza okresy płomienia i czas w godzinach.
  Okres rozpoczęty przed początkiem okna może zostać wliczony. Przerwy
  w odbiorze mogą rozdzielić jeden okres. Do kontroli liczby zapłonów
  porównaj przyrost hg91. Pierwsza pełna doba wymaga 24 h historii.

## Dodatkowe ramki w fgb28.csv

Pasywny nasłuch 30 → 08 obejmuje CC4F27 (TN10063, surowe 0–37 w próbce,
bez przypisywania jednostki) oraz CC7027 (TN10096, szybki start CWU,
obserwowano tylko 0). Nie są wymagane przez pakiet HA.
Wartości CC6327 i CC0C00 mają już definicje PM055 oraz PM003 w listener.csv.
Nie dodano drugiej definicji tych samych ramek. Nieznane odpowiedzi 0080
pominięto przy wyborze nowych odczytów.

Testy szablonów wymagają PyYAML oraz Jinja2. Uruchom
`python3 -B home-assistant/test_package.py` z katalogu repozytorium.
