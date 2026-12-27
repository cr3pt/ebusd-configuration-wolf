# FGB-28 — eksperymentalna diagnostyka

Źródłem adresów i interpretacji są [definicje realResi](https://github.com/realResi/ebusd-wolf-cgg2/blob/HEAD/15.csv)
oraz [opis CGG-2 z BM](https://github.com/realResi/ebusd-wolf-cgg2).
Zgodność z FGB-28 wymaga pomiarów. BM-2, RM-2 i MM zachowują dotychczasowe definicje.

## Konfiguracja główna

Przy scanconfig: true główny fgb28.csv udostępnia 19 odczytów bez
automatycznego odpytywania oraz 6 pasywnych definicji. Przy aktualizacji
uwzględnij też wolf/15.csv i wolf/listener.csv.

### Odczyty sprawdzone na ramkach z 18 grudnia

Interpretacja według szablonu FGB z [wolf-registers](https://github.com/vgropp/wolf-registers)
oraz [metadanych ISM7](https://github.com/zivillian/ism7mqtt/tree/master/src/ism7mqtt/Resources).
Zachowano prefiks CC występujący na tej magistrali.

| Obwód i pole | TN | Przykład |
|---|---|---|
| feuerung pressure | 10010 | 2,60 bar |
| feuerung performance_pump | 10071 | 90% |
| feuerung uflags4 | 10068 | 5 – palnik włączony |
| feuerung uflags5 | 10067 | 7 – grzanie CWU |
| fgb28 powrot | 22 | 53,6°C |
| fgb28 spaliny | 10013 | 55,5°C |

uflags4 i uflags5 pozostają liczbami. tryb_kotla podaje polski opis
trybu z ramek 30 → 08. spaliny_30, spaliny_70 i spaliny_f1 pochodzą
od różnych nadawców. wyjscia_70 i wyjscia_f1 rozbijają TN371 na bity.
Brak danych do czasu odebrania danej ramki jest normalny.
Dla 30 → 08 pozostaje surowy odczyt fha PM026 w listener.csv.
Aby przeliczyć maskę i stan palnika lokalnie, wykonaj w tym katalogu

    echo '{"tn371":190,"uflags4":5}' | python3 decode.py

Nie zmieniono adresów regulatorów. W skanie ID 0x37 różni się od
0x38 w szablonie RM-2. Dla MM pozostaje pasywny telegram 70 → 51
o kodzie 5014. Nie utożsamiaj go z odczytem 5022 tego samego modułu.

### Pozostałe odczyty

Aktualizuj oba pliki razem. temp_burner wcześniej miał priorytet 2.
performance_burner ma teraz typ UIN zgodny z długością odpowiedzi.

| Obwód | Nazwy | Odczyty z FGB-28 |
|---|---|---|
| feuerung | hg91, hg9x, hg90 | 39691 startów, 45718 h zasilania, 6774 h pracy palnika |
| feuerung | vorlauf_ist, vorlauf_soll, warmwasser_ist | 26,3°C, 75,0°C, 46,0°C |
| feuerung | hg75 | 0 l/min |
| betrd_bm | temp_burner, performance_burner | 26,4°C, 0% |
| fgb28 | tn370, tn371, tn551, tn553 | same zera |

To interpretacja jednej serii pomiarów. Zera nie potwierdzają skali ani
znaczenia rejestru. Dekoder przyjmuje hg91 i hg9x jako aliasy tn550 i tn552.

TN374, TN914 i TN555–574 zwracały 0x8000. W głównym fgb28.csv pominięto
te odczyty. Nie wynika z tego, że kocioł nie ma zapisanych błędów.
Stare opisy HG80–89 w wolf/15.csv nie są potwierdzone dla FGB-28.
Dekoder pomija pary historii zawierające 0x8000. Nie filtruje liczników.

## Osobny profil testowy

Plik diagnostics.csv.example nie jest automatycznie ładowany.
W osobnym pustym katalogu konfiguracji umieść jego kopię pod nazwą
08.csv. Ustaw ten katalog jako --configpath bez --scanconfig.
Nie łącz profilu z wolf/15.csv ani wolf/08.csv. Te same identyfikatory
mają tam inne nazwy lub znaczenia, m.in. 3A2902 jako HG80.
Nie uruchamiaj drugiego procesu na tym samym adapterze.

Przed podłączeniem sprawdź profil offline, podstawiając właściwą ścieżkę.

    ebusd --checkconfig --configpath=/sciezka/do/profilu

Po potwierdzeniu adresu kotła 08 w swojej instalacji wykonuj pojedyncze
odczyty na żądanie. Odczyt wysyła zapytanie na magistralę.

    ebusctl read -f -c fgb28 tn374
    ebusctl read -f -c fgb28 tn370
    ebusctl read -f -c fgb28 tn371
    ebusctl read -f -c fgb28 tn914

Porównaj TN374 z BM-2 podczas postoju, CO i CWU. Na CGG-2 obserwowano
0 postój, 2 grzanie CO, 3 zapotrzebowanie, 5 blokadę ponownego startu,
6 wybieg CO, 15 ładowanie CWU i 17 wybieg CWU. TN370 i TN371 pozostają
surowymi maskami wejść i wyjść. TN914 porównaj z obrotami wentylatora.
Przy braku odpowiedzi nie traktuj wyniku jako zera.

## Liczniki i historia offline

W tym katalogu podaj dziesiętne wartości z odczytów bez jednostek.

    echo '{"tn550":2,"tn551":1,"tn552":40,"tn553":0,"tn555":513,"tn556":39}' | python3 decode.py

Przykład daje 65538 startów, 40 godzin i kod 1 z dodatkowym bajtem 2.
Dekoder pomija niepełne pary. Dla liczników odczytaj starsze słowo
przed i po młodszym. Jeśli się zmieniło, powtórz pomiar.
TN550/551 to starty, TN552/553 to godziny zasilania (młodsze/starsze).
TN555–574 to dziesięć par. Na CGG-2 slot 1 jest najstarszy, slot 10
najnowszy. Czas to młodsze słowo licznika godzin, bez daty kalendarzowej.
Zestaw wyniki z historią BM-2 przed zmianą HG80–89.
Powrót do poprzedniego profilu wymaga przywrócenia poprzednich opcji
--configpath i --scanconfig.
