# Jakub Dymek — cztery archiwa wydawców

Stan sprawdzenia na 1 grudnia 2026 r. W [indeksie](index.jsonl) jeden rekord odpowiada jednemu adresowi publikacji. Pliki TXT zawierają tekst w UTF-8. Pole `file` podaje ścieżkę względem katalogu `korpus/`.

| Źródło | Daty publikacji artykułów i fragmentów | Pełny tekst | Publiczny fragment | Wyłączenia | Adresy |
|---|---|---:|---:|---:|---:|
| Krytyka Polityczna | 2012-11-09 – 2017-10-28 | 336 | 4 | 70 | 410 |
| Przegląd | 2019-06-10 – 2026-06-15 | 1 | 201 | 6 | 208 |
| Tygodnik Powszechny | 2017-01-05 – 2026-08-18 | 0 | 28 | 2 | 30 |
| Substack — Jakub Dymek | 2020-07-11 – 2025-05-18 | 99 | 79 | 34 | 212 |
| **Łącznie** | | **436** | **312** | **112** | **860** |

## Zasięg

- **Krytyka Polityczna.** Profil biograficzny wskazywany przez wydawcę zwracał HTTP 404. Publiczny katalog WordPressa zidentyfikował konto 392. Wszystkie cztery strony wpisów tego konta i wszystkie cztery strony przypisane do taksonomii współautorów 968 dały te same 305 adresów. Wyszukiwanie pełnotekstowe nazwiska zwróciło dalsze 298 kandydatur poza tą listą (429 trafień łącznie). Podpisy w pytaniach, stopkach i odrębnych sekcjach pozwoliły dodać wywiady, polskie i angielskie wersje publikacji oraz podpisane minirecenzje. W 63 dodatkowych tekstach Dymek figuruje jako tłumacz i otrzymały one status `excluded`. Wzmianki, podpisy pod petycjami i zapowiedzi spotkań nie stanowią dowodu autorstwa. [Konto autora](https://krytykapolityczna.pl/wp-json/wp/v2/users/392) · [Wpisy przypisane do konta](https://krytykapolityczna.pl/wp-json/wp/v2/posts?author=392&_fields=id,link&per_page=100) · [Wyszukiwanie](https://krytykapolityczna.pl/wp-json/wp/v2/posts?search=Jakub%20Dymek&_fields=id,link&per_page=100)
- **Przegląd.** Wszystkie 21 stron profilu dały 202 artykuły. Dwa noszą także podpis Roberta Walenciaka. Na 201 stronach widniał komunikat o dostępie z prenumeratą. Zachowano publiczny fragment poprzedzający komunikat. W całości dostępny był „Zwrot egoistyczny”. Z siedmiu wpisów oznaczonych tagiem autora cztery miały inny podpis i znalazły się w wyłączeniach. Przeszukano również 39 stron wyników dla nazwiska. Po pominięciu adresów już znanych i zapowiedzi zawartości numeru pozostało 561 dodatkowych stron do sprawdzenia. Spośród nich 24 zwróciło błąd HTTP również po próbie odczytu strony wskazanej bezpośrednio przez wyszukiwarkę. Dwa nagrania z udziałem Dymka oznaczono jako podcasty. [Profil](https://www.tygodnikprzeglad.pl/author/jakub-dymek/) · [Ostatnia strona](https://www.tygodnikprzeglad.pl/author/jakub-dymek/page/21/) · [Tag](https://www.tygodnikprzeglad.pl/tag/jakub-dymek/) · [Wyszukiwanie](https://www.tygodnikprzeglad.pl/?s=Jakub+Dymek)
- **Substack.** Wyczerpano wszystkie strony archiwum pobierane przez publiczny serwis, porównano wynik z mapą witryny i sprawdzono 212 stron publikacji. Obie listy dały ten sam zbiór adresów. Metadane wydawcy oznaczają 131 publikacji jako otwarte i 81 jako subskrypcyjne. W pozostałych po oddzieleniu podcastów, ogłoszeń i zestawień zachowano pełną treść albo publiczny podgląd dostępny w widoku niezalogowanym. [Archiwum](https://dymek.substack.com/archive) · [Mapa witryny](https://dymek.substack.com/sitemap.xml)
- **Tygodnik Powszechny.** Profil zwraca 30 materiałów, następne strony nie zwróciły dalszych wpisów. Wydawca oznaczył treść główną badanych publikacji jako płatną. Zapisano publiczne leady 28 artykułów. Dwa odcinki „Tematów Tygodnika” z udziałem Dymka figurują jako wyłączenia. [Profil autora](https://www.tygodnikpowszechny.pl/autor/jakub-dymek-13152)

## Czytanie indeksu

Pole `author` wskazuje osobę badaną. Przy odczycie `excluded` należy sprawdzić `byline`, `role` i `note`, aby ustalić rolę Dymka i podpis pozostałych autorów. Wywiady prowadzone przez Dymka mogą zawierać obszerne wypowiedzi rozmówców. Przypisanie konkretnego zdania wymaga sprawdzenia mówiącego. W zbiorowych rubrykach z recenzjami i przeglądami prasy plik obejmuje wyłącznie części podpisane przez Dymka, odnotowane w polu `role`. Daty podano według dnia publikacji w Polsce.

W czasie sprawdzenia porównano przypisanie do źródła, podpis, obecność płatnej blokady, liczbę słów w zapisanym pliku, integralność ścieżek i unikalność adresów. Dla otwartych publikacji Substacku porównano objętość z licznikiem słów wydawcy. Krótka minirecenzja może stanowić cały podpisany wkład. Wiersz `partial` może obejmować zaledwie jednozdaniowy lead. Wyszukiwanie nie gwarantuje odnalezienia materiałów usuniętych, niepodpisanych albo niedostępnych w obecnych archiwach.

Pole `overlaps_with` wskazuje 31 pary publikacji z dużym wspólnym fragmentem tekstu. Warunek dopasowania obejmuje co najmniej 65 wspólnych ośmiowyrazowych sekwencji i 52% sekwencji krótszego tekstu. Odmienny przekład, streszczenie lub nowa redakcja mogą nie spełnić tego warunku. Osobne adresy wydawców zachowano, aby można było odtworzyć daty i sprawdzić źródła.
