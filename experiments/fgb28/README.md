# FGB-28 — eksperymentalna diagnostyka

Źródłem adresów i interpretacji są [definicje realResi](https://github.com/realResi/ebusd-wolf-cgg2/blob/HEAD/15.csv)
oraz [opis CGG-2 z BM](https://github.com/realResi/ebusd-wolf-cgg2).
Zgodność z FGB-28 wymaga pomiarów. BM-2, RM-2 i MM zachowują dotychczasowe definicje.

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
