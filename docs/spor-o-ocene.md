# Spór o każdą ocenę

Każde rozstrzygnięcie, także „otwarta” i „nierozstrzygalna”, ma spisany spór: argumenty za oceną, najmocniejszy zarzut i odpowiedź na niego. Nowa ocena bez sporu nie jest skończona.

## Kolejność pracy

1. Osoba, która nie zna autora prognozy, pisze zarzut, obronę i odpowiedź, a potem decyduje: ocena utrzymana albo do zmiany.
2. Gdy proponuje zmianę albo znajduje błąd w uzasadnieniu, sprawę rozstrzyga druga osoba, też bez wiedzy o autorze. Dopiero jej zgoda zmienia ocenę.
3. Zmiana trafia do `lib/analiza/predykcje/korekty.json`, a spór do `lib/analiza/predykcje/spory/<osoba>.json` (tezy z książek: `ksiazka-<id>.json`).
4. Teza, która dopiero teraz wchodzi do trafności, potrzebuje nowego oszacowania szansy (bez znajomości wyniku).

## Co napisać

- „atak”: najmocniejszy uczciwy zarzut wobec oceny, tak jak postawiłby go rozsądny, dobrze poinformowany przeciwnik. Szukaj prawdziwej słabości: fakt nie dotyczy tej tezy, skala lub skutek inne niż zapowiedziane, zdarzenie sprzed wypowiedzi, pominięte zdarzenie, dane z opinii zamiast z pomiaru, źle odczytany termin albo warunek, przeoczone „może”, teza zbyt ogólna, by ją liczyć (albo przeciwnie: dało się ją rozliczyć, a tego nie zrobiono). Powiedz też, jaka ocena byłaby według ataku właściwa. Nie wymyślaj faktów i nie buduj słomianej kukły.
- „obrona”: dlaczego obecna ocena jest dobra: co dokładnie zapowiedziano, jaki fakt i jaka data o tym rozstrzyga, jaka zasada działa.
- „odpowiedz”: Twoje własne stanowisko wobec ataku. Odnieś się wprost do jego najmocniejszego punktu: albo pokaż, czemu nie zmienia wyniku, albo przyznaj mu rację. Jeśli zarzut jest częściowo słuszny, powiedz w czym.
- „decyzja”: „utrzymana” albo „zmiana”. Zmień, gdy atak jest trafny i według zasad niżej daje inną ocenę. Nie broń oceny z przyzwyczajenia i nie zmieniaj jej dla samej zmiany. Przy prawdziwej równowadze zostaje.

Każdy tekst ma 3–5 zdań. Każdy fakt pochodzi z uzasadnienia albo z otwartej strony, którą podajesz w źródłach.

## Zasady oceny

- sprawdzona: zapowiedziane zdarzenie nastąpiło (w terminie, jeśli był). chybiona: termin minął bez zdarzenia albo zaszło coś, co je ostatecznie wyklucza.
- kierunek-zgodny / kierunek-niezgodny: brak ostatecznego rozstrzygnięcia (trend, brak terminu), ale dane lub zdarzenia WYRAŹNIE poszły w przewidywaną / przeciwną stronę.
- otwarta: bez terminu albo termin trwa, zdarzenie nie zaszło, nadal może zajść i kierunek nie jest wyraźny. Teza bez terminu nie jest chybiona, dopóki zdarzenie może zajść.
- nierozstrzygalna: warunek się nie spełnił, teza mówi tylko o możliwości („może”, „nie jest wykluczone”), jest oceną lub postulatem, nie da się jej sprawdzić albo brakuje twardych danych.
- Teza o trwaniu, niezmianie albo niewystąpieniu czegoś bez żadnego terminu (także pośredniego) nie jest „sprawdzona”, dopóki przyszłość może ją odwrócić: przy wyraźnych faktach ma ocenę „kierunek-zgodny”. Tak samo zdarzenie bez terminu, które nadal może zajść, nie jest „chybiona”, tylko „kierunek-niezgodny” albo „otwarta”. Pośredni termin („na razie”, „szybko”, konkretna kadencja, zakończona faza wojny, „przez lata”) pozwala rozstrzygnąć.
- Granica między „otwarta” a „kierunek-zgodny” przy tezie, że coś nie nastąpi: samo to, że zdarzenia dotąd nie było, daje „otwarta”. „Kierunek-zgodny” wymaga datowanych faktów po wypowiedzi, które wystawiły tezę na próbę i wypadły po jej myśli (odrzucona propozycja lub żądanie, kryzys albo okazja, po których zdarzenie mimo wszystko nie zaszło, dane wyraźnie oddalające je).
- „Prawdopodobnie”, „raczej”, „pewnie”, „spodziewam się” to prognoza, którą się rozlicza. Kto zapowiada próbę, tego rozlicza próba; kto zapowiada skutek, tego rozlicza skutek.
- Nieostre terminy: „lada moment” to tygodnie; „wkrótce”, „w najbliższych miesiącach” do około roku; „w najbliższych latach” do około pięciu lat. Przekroczenie terminu do jednej dziesiątej horyzontu traktuj jak zmieszczenie się w nim, w obie strony.
- Zdarzenie sprzed dnia wypowiedzi nie rozlicza prognozy. Pojedynczy marginalny przypadek nie rozstrzyga tezy o zjawisku.
- „typ: książka” to książka o najbliższej dekadzie: termin „do końca 2030 r.” wynika z jej założenia, więc nie jest dopisany.
- Czytaj jak zwykły rozsądny czytelnik: bez szukania furtek i bez czepiania się słów. Trafień i pudeł szukaj tak samo surowo.

## Zapis

```json
{"<id predykcji>": {"teza": "…", "ocena": "sprawdzona", "przedtem": "chybiona", "obrona": "…", "atak": "…", "odpowiedz": "…", "data": "RRRR-MM-DD", "zrodla": [{"title": "…", "url": "…"}]}}
```

`przedtem` tylko wtedy, gdy spór zmienił ocenę. Strona pokazuje spór, dopóki `teza` i `ocena` zgadzają się z obecnymi. Po ich zmianie trzeba go napisać od nowa.

## Weryfikacja w niezależnych źródłach

Osobny krok po sporze, zaczynany od ocen opartych na jednym źródle i od prognoz nierozstrzygalnych z braku danych.

1. Osoba, która nie zna autora ani sporu, otwiera wszystkie podane źródła i sprawdza, czy podają ten fakt, tę liczbę i tę datę.
2. Szuka co najmniej jednego źródła z innej domeny, najlepiej danych pierwotnych. Przedruk tej samej depeszy nie jest niezależny.
3. Szuka faktu przeciwnego, tak samo przy trafieniach i pudłach.
4. Gdy fakty dają inną ocenę albo w uzasadnieniu jest błąd, sprawę rozstrzyga druga osoba, a zmiana trafia do `korekty.json` razem z nowym sporem.
5. Potwierdzone oceny dostają wpis w `lib/analiza/predykcje/weryfikacje/<osoba>.json`: `{"<id>": {"teza", "ocena", "data", "fakty": [{"fakt", "data", "title", "url"}]}}`. Obowiązuje, dopóki teza i ocena się nie zmienią.

Do paczek dokładamy kilka celowo zepsutych ocen, żeby zmierzyć czujność sprawdzających.
