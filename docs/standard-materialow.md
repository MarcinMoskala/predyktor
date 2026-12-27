# Standard materiałów: ile, z jakich lat i jakiego typu

Wyniki analityków da się porównywać tylko wtedy, gdy stoją na podobnym materiale. Ten standard mówi, co oceniamy u każdego. Losowanie i liczenie braków robi `scripts/standard.py`.

## Liczba i okresy

- Liczy się suma: celem jest **około 200 rozliczonych prognoz** na analityka, czyli takich, które mają wynik. Prognozy otwarte i nierozstrzygalne nie zapełniają celu.
- To cel, a nie limit. Gdy w okresie brakuje rozliczonych prognoz, oceniamy wszystkie przeczytane materiały pasujące typem, nawet jeśli razem przekroczą cel. Zasada jest taka sama dla wszystkich.
- To, ile prognoz jest w jednym materiale, nie ma znaczenia. Zwykle wychodzi z tego około 40 materiałów (artykułów, odcinków, raportów, wywiadów). Prognozy z książek dochodzą osobno.
- Cztery okresy: **do 2018**, **2019–2021**, **2022–2023**, **od 2024**. Z każdego bierzemy podobną liczbę prognoz.
- Kto w jakimś okresie jeszcze nie publikował albo nie ma z niego dostępnych materiałów, ma jego część rozłożoną równo na pozostałe okresy.
- Gdy w okresie jest za mało odpowiednich materiałów, bierzemy wszystkie, a brak podajemy w opisie analityka. Nie uzupełniamy go słabszym typem.
- Materiał musi mieć **co najmniej 6 miesięcy**, żeby prognozy miały czas się rozstrzygnąć.

## Prognozy z jednego materiału

- Bierzemy każdy pasujący materiał, w którym jest choć jedna sprawdzalna prognoza.
- Z jednego materiału losujemy najwyżej **10** prognoz, żeby kilka bardzo długich nagrań nie zdominowało wyniku.
- Losujemy spośród prognoz, które da się sprawdzić, i pomijamy scenariusze oraz luźne przypuszczenia. Liczy się tylko treść wypowiedzi. Przy losowaniu nikt nie wie, czy prognoza się sprawdziła.

## Co nie jest prognozą

Nie rozliczamy opisu stanu obecnego, relacji z cudzych słów, cudzych zamiarów bez zapowiedzi skutku ani rad, co należałoby zrobić. „Może”, „obawiam się” i „nie wykluczam” to sama możliwość, więc nie liczy się ani jako trafienie, ani jako pudło. Czy zapisana teza zgadza się z nagraniem, sprawdzają niezależnie dwie osoby, a wycofane wpisy z powodami są w `lib/analiza/predykcje/nie-prognoza.json`.

Jeśli sens zdania zależy od niepewnego słowa albo przecinka w automatycznych napisach (np. „czy w ciągu roku nie da się tego zrobić oczywiście można”), wypowiedzi nie rozliczamy: nie trafia do ocenianych, a jeśli już trafiła, dostaje ocenę „nierozstrzygalna”.

## Typ materiału

Bierzemy:

- własne analizy, komentarze i raporty z głównej dziedziny analityka,
- wywiady, w których odpowiada na poważne pytania i wiadomo, kto mówi.

Pomijamy:

- materiały żartobliwe, satyryczne i luźne rozmowy na żywo,
- debaty i programy kilku osób, w których nie da się pewnie przypisać słów,
- recenzje, teksty o kulturze, zapowiedzi, reklamy i podziękowania,
- tematy spoza głównej dziedziny.

| Analityk | Bierzemy | Pomijamy |
|---|---|---|
| Krzysztof Wojczal | analizy geopolityczne z bloga, poważne komentarze i wywiady | sprawy krajowe, podatki, debaty wielu osób |
| Jacek Bartosiak | artykuły, analizy i wywiady o geopolityce i wojskowości | zapowiedzi, relacje z wydarzeń, panele wielu osób |
| Jakub Dymek | teksty i rozmowy o polityce międzynarodowej | bieżąca polityka krajowa, kultura, media, recenzje |
| Paweł Jeżowski | poważne analizy gospodarki i polityki Rosji | odcinki żartobliwe, przeglądy na luzie, debaty |
| Jarosław Wolski | samodzielne raporty z wojny i komentarze wojskowe | program dwóch prowadzących, relacje z targów, historia sprzętu |
| Wojciech Szewko | odcinki codziennego programu o sprawach międzynarodowych | luźne spotkania i pytania widzów |
| Marek Budzisz | wywiady i komentarze o Rosji, Ukrainie i bezpieczeństwie Polski | rozmowy w kilka osób, wykłady historyczne |
| Leszek Sykulski | komentarze o bieżącej polityce międzynarodowej i wywiady z jego udziałem | teoria geopolityki, recenzje, pytania widzów, wywiady z gośćmi |
| Witold Jurasz | teksty i wywiady o Rosji, Ukrainie, Białorusi i polityce międzynarodowej | polska polityka krajowa, wywiady, w których sam pyta |
| Stanisław Koziej | artykuły i wywiady o wojnie, NATO i bezpieczeństwie międzynarodowym | zakupy uzbrojenia, sprawy krajowe |
| Bartłomiej Radziejewski | teksty i wywiady o polityce międzynarodowej | polska polityka krajowa, teksty programowe |
| Bogdan Góralczyk | teksty i wywiady o Chinach, Azji i układzie światowym | polska polityka krajowa, historia, kultura |
| Radosław Pyffel | teksty i wywiady o Chinach, Azji i handlu światowym | poradniki, relacje z podróży, polska polityka krajowa |
| Andrzej Kohut | teksty i wywiady o polityce USA, w tym o wyborach | historia, recenzje, rozmowy, w których sam pyta |
| Roman Polko | wywiady i komentarze o wojnie, NATO i bezpieczeństwie | sprawy krajowe, zakupy uzbrojenia, wspomnienia ze służby |
| Konrad Muzyka | analizy i wywiady o wojnie i wojskach Rosji i Białorusi | noty techniczne o sprzęcie, płatne raporty |
| Michał Lubina | teksty i wywiady o Rosji, Chinach i Azji | historia, recenzje, relacje z podróży |

## Jak wybieramy

1. Typ materiału ocenia się po tytule i tematach prognoz, **bez** wiedzy o tym, czy się sprawdziły.
2. W okresie, w którym brakuje rozliczonych prognoz, bierzemy wszystkie pasujące materiały, a nie wybrane. Losowanie prognoz z jednego materiału jest stałe: wynika z identyfikatora, więc każdy może je odtworzyć.
3. Prognozy ocenione wcześniej liczą się do sumy, jeśli materiał pasuje typem. Nie oceniamy ich drugi raz.
4. Wcześniejszych ocen ponad cel nie usuwamy.

## Co próbka zmienia w liczeniu

- **Trafność** liczymy z ocenionych prognoz.
- **Śmiałe prognozy** to odsetek tez śmiałych (szansa najwyżej 35%) wśród sprawdzalnych. Losowanie go nie zmienia, bo losujemy, nie znając szansy.
- **Tempo** (punkty śmiałości na 100 tys. słów), podawane obok: gdy oceniamy część sprawdzalnych prognoz materiału, bierzemy taką samą część jego słów, we wszystkich cyklach doboru. Inaczej losowanie sztucznie obniżałoby tempo.
- **Jakość wyjaśnień** oceniamy na całych materiałach, więc losowanie prognoz jej nie zmienia.
- Liczbę wszystkich zapowiedzi liczymy ze wszystkich prognoz materiału, także niewylosowanych, bo losujemy tylko spośród sprawdzalnych.
- **Udział niesprawdzalnych** liczymy tylko z materiałów ocenionych w całości, wśród wszystkich ocenionych tez (także otwartych), jedną funkcją dla analityka i dla dziedzin (`udzial_niesprawdzalnych` w `scripts/zbuduj.py`).
